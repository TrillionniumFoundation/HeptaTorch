#!/usr/bin/env python3
"""Execute one complete original application group on a private capacity endpoint."""
import argparse
from decimal import Decimal
import hashlib
import json
import os
from pathlib import Path, PurePosixPath
import platform
import pwd
import re
import resource
import stat
import subprocess
import sys
import time
import traceback
import types
import zlib

MEMORY_MAX = 4294967296
WALL_SECONDS = 600
ASSETS = "tests/current110_capacity_apps/APPLICATION_ASSETS.json"
ASSETS_PIN = {'bytes': 19130, 'sha256': 'fbbde1d82821a837c870c0c762896b809e52ccc60b77f6615a8d6a2bb07e6399'}
BASE_DRIVER = "tools/current_runtime/current110_capacity_ci.py"
BASE_DRIVER_PIN = (94549, "a2f5975440cd3aee0353f402c3135cd8ecdd9dd0ec616d8a4b551e5e3645cf51")
SCHEMA = "heptatorch.current110.capacity-applications-ci-stage.v2"
POLICIES = {
    "api112": {"cases": 112, "memory_max_bytes": 536870912, "timeout_seconds": 130, "nice": 19},
    "copy112": {"cases": 112, "memory_max_bytes": 4294967296, "timeout_seconds": 420, "nice": 19},
    "fixed208": {"cases": 208, "memory_max_bytes": 4294967296, "timeout_seconds": 420, "nice": 19},
    "sgd-lifecycle": {"cases": 164, "memory_max_bytes": 4294967296, "timeout_seconds": 900, "nice": 19},
}


def need(value, message):
    if not value:
        raise ValueError(message)



def identity(raw):
    return {"bytes": len(raw), "sha256": hashlib.sha256(raw).hexdigest()}



def plain_path(path):
    path = Path(os.path.abspath(path))
    need(not any(p.is_symlink() for p in (path, *path.parents)), "symlink path refused: " + str(path))
    return path



def version(s):
    return (s.st_dev, s.st_ino, s.st_mode, s.st_nlink, s.st_size, s.st_mtime_ns, s.st_ctime_ns)



def read(path, expected=None):
    path = plain_path(path)
    fd = os.open(path, os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK | os.O_CLOEXEC)
    try:
        before = os.fstat(fd)
        need(stat.S_ISREG(before.st_mode), "ordinary file required: " + str(path))
        if expected is not None:
            need(before.st_size == expected[0], "wrong input length: " + str(path))
        blocks = []
        while True:
            block = os.read(fd, 65536)
            if not block:
                break
            blocks.append(block)
        raw = b"".join(blocks)
        after = os.fstat(fd)
        need(version(before) == version(after) == version(path.lstat()), "input changed: " + str(path))
        need(len(raw) == before.st_size, "whole input EOF required: " + str(path))
        if expected is not None:
            need((len(raw), identity(raw)["sha256"]) == expected, "whole input digest differs: " + str(path))
        return raw, {"path": str(path), **identity(raw), "version": list(version(after))}
    finally:
        os.close(fd)



def parse(raw):
    def pairs(items):
        result = {}
        for key, value in items:
            need(key not in result, "duplicate JSON key")
            result[key] = value
        return result
    def constant(value):
        raise ValueError("nonfinite JSON constant: " + value)
    return json.loads(raw, object_pairs_hook=pairs, parse_constant=constant)



def save(path, value):
    raw = (json.dumps(value, sort_keys=True, indent=2, allow_nan=False) + "\n").encode()
    with path.open("xb") as stream:
        stream.write(raw)
        stream.flush()
        os.fsync(stream.fileno())
    need(path.read_bytes() == raw, "complete output readback required")
    return identity(raw)



def duration_seconds(value):
    units = {"us": Decimal("0.000001"), "ms": Decimal("0.001"), "s": Decimal(1),
             "min": Decimal(60), "h": Decimal(3600), "d": Decimal(86400)}
    position, total = 0, Decimal(0)
    for match in re.finditer(r"([0-9]+(?:\.[0-9]+)?)(us|ms|min|s|h|d)", value):
        need(not value[position:match.start()].strip(), "unsupported systemd duration")
        total += Decimal(match[1]) * units[match[2]]
        position = match.end()
    need(position and not value[position:].strip(), "incomplete systemd duration")
    return total



def child(argv, root, output, cgroup_name):
    stdout_path, stderr_path = output / "child.stdout", output / "child.stderr"
    environment = {"PATH": "/usr/bin:/bin", "LC_ALL": "C", "PYTHONDONTWRITEBYTECODE": "1"}
    start = time.monotonic()
    with stdout_path.open("xb") as stdout, stderr_path.open("xb") as stderr:
        process = subprocess.Popen(argv, stdin=subprocess.DEVNULL, stdout=stdout, stderr=stderr,
                                   cwd=root, env=environment)
        code = process.wait()
        stdout.flush()
        stderr.flush()
        os.fsync(stdout.fileno())
        os.fsync(stderr.fileno())
    cgroup = Path("/sys/fs/cgroup").joinpath(*PurePosixPath(cgroup_name).parts[1:])
    members = (cgroup / "cgroup.procs").read_text()
    pids = {int(value) for value in members.split()}
    child_cgroups = sorted(str(path) for path in cgroup.iterdir() if path.is_dir())
    descendants_gone = pids == {os.getpid()} and not child_cgroups
    if not descendants_gone:
        save(output / "CHILD.json", {"argv": argv, "pid": process.pid, "exit_code": code,
             "cgroup_members_after_child_exit": members, "child_cgroups": child_cgroups,
             "stdout_EOF": False, "stderr_EOF": False,
             "status": "FAIL_LIVE_CGROUP_DESCENDANTS_AFTER_CHILD_EXIT"})
        raise ValueError("complete stream EOF unavailable: cgroup descendants remain")
    _, out_row = read(stdout_path)
    _, err_row = read(stderr_path)
    record = {"argv": argv, "cwd": str(root), "environment": environment, "pid": process.pid,
              "exit_code": code, "elapsed_seconds": time.monotonic() - start, "child_reaped": True,
              "stdout": out_row, "stderr": err_row, "stdout_EOF": True, "stderr_EOF": True,
              "cgroup_members_after_child_exit": members, "child_cgroups": child_cgroups,
              "all_child_processes_terminated": descendants_gone,
              "outer_timeout_enforcer": "observed systemd RuntimeMaxUSec; whole cgroup KillMode"}
    save(output / "CHILD.json", record)
    return code, read(stdout_path)[0], read(stderr_path)[0], record


def observe_application_limits(unit, expected_nice, memory_max=MEMORY_MAX, wall_seconds=WALL_SECONDS):
    need(re.fullmatch(r"heptatorch-current110-capacity-(?:api112|copy112|fixed208|sgd-lifecycle)-[0-9]+-[0-9]+", unit),
         "explicit CI stage service name required")
    cgroup_text = Path("/proc/self/cgroup").read_text()
    rows = [line[3:] for line in cgroup_text.splitlines() if line.startswith("0::")]
    need(len(rows) == 1, "one unified cgroup required")
    relative = PurePosixPath(rows[0])
    need(relative.is_absolute() and ".." not in relative.parts and str(relative) == rows[0],
         "canonical cgroup required")
    cgroup = Path("/sys/fs/cgroup").joinpath(*relative.parts[1:])
    memory = (cgroup / "memory.max").read_text().strip()
    need(memory == str(memory_max), "observed aggregate memory.max must equal the exact stage budget")
    nice = os.getpriority(os.PRIO_PROCESS, 0)
    need(nice == expected_nice, "observed process nice differs from the stage policy")
    names = ("MemoryMax", "RuntimeMaxUSec", "Nice", "KillMode", "User", "ControlGroup",
             "ExecMainPID", "CPUQuotaPerSecUSec")
    command = ["/usr/bin/systemctl", "show", unit] + ["--property=" + name for name in names]
    result = subprocess.run(command, capture_output=True, timeout=10, env={"PATH": "/usr/bin:/bin", "LC_ALL": "C"})
    need(result.returncode == 0 and not result.stderr, "actual service property read failed")
    properties = {}
    for line in result.stdout.decode("utf-8", "strict").splitlines():
        key, value = line.split("=", 1)
        need(key in names and key not in properties, "unique requested service properties required")
        properties[key] = value
    need(set(properties) == set(names), "complete service property response required")
    need(properties["MemoryMax"] == memory and properties["Nice"] == str(expected_nice)
         and duration_seconds(properties["RuntimeMaxUSec"]) == wall_seconds
         and properties["KillMode"] == "control-group"
         and properties["ControlGroup"] == rows[0]
         and properties["ExecMainPID"] == str(os.getpid())
         and properties["User"] in (str(os.geteuid()), pwd.getpwuid(os.geteuid()).pw_name)
         and properties["CPUQuotaPerSecUSec"] == "infinity",
         "actual service limits, owner, or process identity differ")
    need(resource.getrlimit(resource.RLIMIT_CPU) == (resource.RLIM_INFINITY, resource.RLIM_INFINITY),
         "no additional per-process CPU quota")
    cpu_limits = []
    for parent in (cgroup, *cgroup.parents):
        if parent != Path("/sys/fs/cgroup") and Path("/sys/fs/cgroup") not in parent.parents:
            break
        maximum = parent / "cpu.max"
        if maximum.exists():
            raw = maximum.read_text().strip()
            quota, period = raw.split()
            need((quota == "max" or quota.isdecimal()) and period.isdecimal() and int(period) > 0,
                 "valid actual CPU controller record required")
            cpu_limits.append({"cgroup": str(parent), "cpu_max": raw, "quota": quota, "period": int(period)})
    need(cpu_limits and cpu_limits[0]["cgroup"] == str(cgroup) and cpu_limits[0]["quota"] == "max",
         "the stage must not impose a CPU quota")
    return {"aggregate_memory_max_bytes": memory_max, "runtime_max_seconds": wall_seconds,
            "nice": nice, "service_CPU_quota": None, "ancestor_CPU_limits": cpu_limits,
            "service": unit, "properties": properties,
            "systemctl_argv": command, "systemctl_stdout": result.stdout.decode(),
            "systemctl_stderr": result.stderr.decode(), "cgroup": rows[0],
            "cgroup_membership": cgroup_text,
            "memory_events_before": (cgroup / "memory.events").read_text()}


def validate_application(args,output,native_result,machine_result,native_report,machine_report,bind):
    report={}
    if True:
        if args.stage is None:raise ValueError("explicit original application family")
        elif args.stage == "api112":
            result = parse(bind(output / "result/REPORT.json"))
            need(result["schema"] == "heptatorch.current110.api112.ci-result.v1"
                 and result["status"] == "PASS_CURRENT110_ORIGINAL112_DEFAULT_OUTPUT_API_CASES"
                 and result["execution_origin"] == "new-independent-CI-execution"
                 and result["head"] == args.head and result["all_inputs_unchanged"] is True
                 and result["historical_H_job_completion_claimed"] is False
                 and result["native"] == native_result["native"]
                 and result["source_index"] == machine_result["source_index"],
                 "this same actual current CI65/machine API execution")
            need(result["planned_cases"] == result["passed"] == result["actual_native_children"] == 112
                 and result["original18_complex_cases_passed"] == 18 and result["native_execution"] is True
                 and result["runtime_qualified"] is False and result["full_SOURCE_admission"] is None
                 and result["resources"] == {"cpu_seconds": 90, "alarm_seconds": 120,
                     "timeout_seconds": 130, "memory_max_bytes": 536870912, "nice": 19},
                 "all original112 cases,18 complex cases and original API resources")
            api = result["api_result"]
            need(api["status"] == "PASS_112_DEFAULT_OUTPUT_API_CASES"
                 and len(api["cases"]) == len(api["actual_children"]) == api["passed"] == 112
                 and api["fatal"] is None and api["native"] == result["native"]
                 and all(case["status"] == "PASS_DEFAULT_OUTPUT_CASE" for case in api["cases"]),
                 "complete original numerical/API result retained")
            for key in ("report", "handoff"):
                row = result["complete_actual_validation"][key]
                bind(Path(row["path"]), (row["bytes"], row["sha256"]))
            row = result["worker_process"]
            worker = parse(bind(Path(row["path"]), (row["bytes"], row["sha256"])))
            need(worker["exit_code"] == 0 and worker["child_reaped"] is True
                 and worker["env"] == {} and worker["stderr"]["bytes"] == 0,
                 "complete original worker process")
            for key in ("stdout", "stderr"):
                row = worker[key]
                bind(Path(row["path"]), (row["bytes"], row["sha256"]))
            report["api112_result"] = result
            report["status"] = "PASS_INDEPENDENT_ORIGINAL112_DEFAULT_OUTPUT_API_ONLY"
        elif args.stage == "sgd-lifecycle":
            result_root = output / "result"
            result = parse(bind(result_root / "REPORT.json"))
            need(result["schema"] == "heptatorch.current110.sgd112-lifecycle52.ci-result.v1"
                 and result["status"] == "PASS_CURRENT110_SGD112_AND_LIFECYCLE52"
                 and result["execution_origin"] == "new-independent-CI-execution"
                 and result["head"] == args.head and result["all_inputs_unchanged"] is True
                 and result["error"] is None and result["native_execution"] is True
                 and result["native"] == native_result["native"]
                 and result["source_index"] == machine_result["source_index"],
                 "this actual current CI image complete original SGD and lifecycle results")
            need(result["planned_named_cases"] == result["named_passed"] == 112
                 and result["planned_lifecycle_cases"] == result["lifecycle_passed"] == 52
                 and result["planned_native_processes"] == result["actual_native_processes"] == 164,
                 "all112 named-SGD and all52 lifetime cases and native captures")
            need(result["original_resources"] == dict(qualifier_seconds=900, group_seconds=600,
                 native_session_seconds=120, child_cleanup_seconds=10, new_cpu_limit=None,
                 new_memory_limit=None, new_outer_timeout=None)
                 and result["ci_outer_policy"] == dict(timeout_seconds=900,
                 memory_max_bytes=4294967296, nice=19, cpu_quota=None),
                 "original group and native limits with explicit bounded CI envelope")
            need(result["historical_H_job_completion_claimed"] is False
                 and result["historical_baseline112_not_rerun"] is True
                 and result["original276_qualification"] is False
                 and result["full_SOURCE_admission"] is result["original32_qualification"] is None
                 and result["full_optimizer_contract_qualified"] is False
                 and result["full_pytorch_rewrite_complete"] is False,
                 "finite new164 results cannot transfer old276 or full SOURCE/32")
            expected_groups = [(kind, role, count) for kind, count in (("named", 56), ("lifecycle", 26))
                               for role in ("client14", "canonical-client14")]
            need([(g["kind"], g["role"], g["total"]) for g in result["groups"]] == expected_groups,
                 "all four current groups executed in original order")
            for g, (kind, role, count) in zip(result["groups"], expected_groups):
                need(g["status"] == "PASS" and g["passed"] == g["native_processes"] == count
                     and len(g["whole_original_transports"]) == count and not g["failures"],
                     "complete original numerical and ownership comparison")
                p = g["process"]
                need(p["status"] == "PASS" and p["exit_code"] == 0 and p["started"] is True
                     and p["stdout_EOF"] is True and p["stderr_EOF"] is True
                     and p["timed_out"] is False and p["timeout_seconds"] == 600
                     and p["stderr"]["bytes"] == 0, "original600 group termination and both EOFs")
                for key in ("stdout", "stderr", "process_original"):
                    row = g[key]
                    need(set(row) == {"path", "bytes", "sha256"}
                         and Path(row["path"]).parent == result_root, "complete group receipt locator")
                    bind(Path(row["path"]), (row["bytes"], row["sha256"]))
                name = kind + "-" + role
                raw = bind(result_root / name / ("REPORT.json" if kind == "named" else "report.json"),
                           (g["report"]["bytes"], g["report"]["sha256"]))
                complete = parse(raw)
                need(len(complete["cases"]) == complete["passed"] == complete["total"] == count
                     and all(case["status"] == "PASS" for case in complete["cases"]),
                     "entire original per-case result population")
            row = result["complete_admission"]
            admission = parse(bind(Path(row["path"]), (row["bytes"], row["sha256"])))
            need(admission["native"] == native_result["native"]
                 and admission["source_index"] == machine_result["source_index"]
                 and admission["units_decoded"] == 64 and admission["processes"] == 65
                 and admission["all64_views_and_whole_stack_recomputed"] is True
                 and admission["whole_link_request_equal"] is True,
                 "complete fresh shared current65/object/stack/link gate")
            row = result["complete_output_inventory"]
            need(row["path"] == str(result_root / "COMPLETE_OUTPUT_INVENTORY.json"),
                 "exact complete output inventory locator")
            inventory = parse(bind(Path(row["path"]), (row["bytes"], row["sha256"])))
            actual_names = set()
            for path in result_root.rglob("*"):
                need(not path.is_symlink(), "ordinary complete application result tree")
                if path.is_file():
                    actual_names.add(path.relative_to(result_root).as_posix())
            need(actual_names == set(inventory) | {"COMPLETE_OUTPUT_INVENTORY.json", "REPORT.json"},
                 "complete source, control, case and raw trace output inventory")
            for name, row in inventory.items():
                part = PurePosixPath(name)
                need(not part.is_absolute() and ".." not in part.parts
                     and row["path"] == str(result_root.joinpath(*part.parts)), "fixed whole output path")
                bind(Path(row["path"]), (row["bytes"], row["sha256"]))
            report["sgd_lifecycle_result"] = result
            report["status"] = "PASS_INDEPENDENT_ORIGINAL_SGD112_AND_LIFECYCLE52_ONLY"
        elif args.stage in ("copy112", "fixed208"):
            result_root = output / "result"
            result = parse(bind(result_root / "REPORT.json"))
            count = 112 if args.stage == "copy112" else 208
            need(result["schema"] == "heptatorch.current110.copy-fixed-ci.actual.v1"
                 and result["status"] == "PASS_COMPLETE_ORIGINAL_NATIVE_COMPARISON"
                 and result["family"] == args.stage and result["head"] == args.head
                 and result["execution_origin"] == "new-independent-CI-execution"
                 and result["historical_H_job_completion_claimed"] is False
                 and result["native"] == native_result["native"]
                 and result["case_count"] == result["comparison_passed"] == count
                 and result["error"] is None and result["all_inputs_unchanged"] is True
                 and result["native_execution"] is True and result["Torch_execution"] is False
                 and result["qualification"] is None and result["full_SOURCE_admission"] is None
                 and result["full_pytorch_rewrite_complete"] is False,
                 "whole actual original comparison, never observation-only success")
            need(result["resources"] == {"worker_timeout_seconds": 330, "comparator_timeout_seconds": 30,
                 "native_and_replay_timeout_seconds": 10, "outer_timeout_seconds": 420,
                 "memory_max_bytes": 4294967296, "nice": 19, "cpu_quota": None},
                 "all original native and comparison resource bounds")
            def whole_probe(row, name):
                need(set(row) == {"path", "bytes", "sha256"}
                     and row["path"] == str(result_root / name), "exact complete family output row")
                return bind(result_root / name, (row["bytes"], row["sha256"]))
            comparison = parse(whole_probe(result["comparison"], "COMPARISON.json"))
            actual = parse(whole_probe(result["actual"], "actual/REPORT.json"))
            plan = parse(whole_probe(result["plan"], "EXECUTED_PLAN.json"))
            whole_probe(result["plan_relation"], "COMPLETE_PLAN_WHOLE_INVERSE.json")
            admission = parse(whole_probe(result["complete_admission"], "COMPLETE_ADMISSION.json"))
            source_lock = parse(whole_probe(result["source_lock"], "SOURCE_LOCK.json"))
            actual_lock = parse(whole_probe(result["actual_lock"], "ACTUAL_LOCK.json"))
            need(admission["units_decoded"] == 64 and admission["processes"] == 65
                 and admission["all64_views_and_whole_stack_recomputed"] is True
                 and admission["whole_link_request_equal"] is True
                 and admission["native"] == native_result["native"]
                 and source_lock["source_index"] == machine_result["source_index"]
                 and actual_lock["cold_report"]["path"] == str(native_report)
                 and actual_lock["machine_report"]["path"] == str(machine_report),
                 "full same-run source/object/stack/link admission before original worker")
            need(comparison["status"] == "PASS"
                 and comparison["count"] == comparison["passed"] == count
                 and comparison["actual"] == result["actual"] and comparison["plan"] == result["plan"]
                 and len(plan["cases"]) == len(actual["cases"]) == len(comparison["cases"]) == count
                 and actual["observed"] == actual["native_sessions"] == count
                 and actual["backend"] == "native" and actual["native_imported_oracle_modules"] == []
                 and actual["immutable_installation"] is None
                 and [r["id"] for r in plan["cases"]] == [r["id"] for r in actual["cases"]]
                     == [r["id"] for r in comparison["cases"]]
                 and all(r["pass"] is True and r["differences"] == [] for r in comparison["cases"]),
                 "every original case and every compared field actually passes")
            for key in ("exact_all_integer_words_including_NaN_signed_zero_and_infinity",
                        "exact_metadata_identity_error_type_message_warnings", "original_cpu_profile_unchanged"):
                need(comparison[key] is True, "whole original comparison predicate: " + key)
            need(all(r["status"] == "PASS_OBSERVATION"
                     and r["ownership"]["only_descriptor_pages_remain"] is True
                     and r["ownership"]["all_eight_tables_checked"] is True
                     and r["replay"]["all_wire_bytes_equal"] is True for r in actual["cases"]),
                 "all original Owner cleanups and fresh complete wire replays")
            if args.stage == "copy112":
                need(actual["entry_policy"] == "current" and actual["raw_refusals"] == 448
                     and all(len(r["raw_version_refusals"]) == 4
                             and r["public_copy_wire"]["actual_copy_call_verified"] is True
                             for r in actual["cases"]), "all112 public copies and448 original raw refusals")
            need(len(result["processes"]) == 2 and result["worker"] == result["processes"][0],
                 "one original worker and one unchanged comparator")
            for row, stem, timeout in zip(result["processes"],
                    ("WORKER", "COMPARISON_PROCESS"), (330, 30)):
                p = parse(whole_probe(row, stem + ".json"))
                need(p["exit_code"] == 0 and p["timed_out"] is False
                     and p["timeout_seconds"] == timeout and p["child_reaped"] is True
                     and p["stdout_EOF"] is True and p["stderr_EOF"] is True
                     and p["stderr"]["bytes"] == 0
                     and p["execution_origin"] == "new-independent-CI-execution"
                     and p["original_H_job_completion_claimed"] is False,
                     "actual original worker/comparator terminal and EOF")
                whole_probe(p["stdout"], stem + ".stdout.bin")
                whole_probe(p["stderr"], stem + ".stderr.bin")
            for key, name in (("request", "REQUEST.json"),
                              ("historical_reference", "COMPLETE_HISTORICAL_REFERENCE_BINDING.json"),
                              ("complete_inputs", "COMPLETE_INPUT_READBACK.json"),
                              ("output_inventory", "COMPLETE_OUTPUT_INVENTORY.json")):
                whole_probe(result[key], name)
            handoff = parse(bind(result_root / "HANDOFF.json"))
            whole_probe(handoff["report"], "REPORT.json")
            need(handoff["status"] == result["status"] and handoff["comparison"] == result["comparison"]
                 and handoff["actual"] == result["actual"] and handoff["case_count"] == count
                 and handoff["execution_origin"] == "new-independent-CI-execution"
                 and handoff["historical_H_job_completion_claimed"] is False
                 and handoff["full_runtime_qualification"] is None, "whole original family handoff")
            report["copy_fixed_result"] = result
            report["status"] = "PASS_INDEPENDENT_ORIGINAL_" + args.stage.upper() + "_NATIVE_ONLY"
        else:raise ValueError("unsupported original application family")
    return result,report

def application_command(family, manifest, root, run_root, output, head):
    need(family in POLICIES and set(manifest["families"]) == set(POLICIES),
         "all four original application groups retained")
    spec = manifest["families"][family]
    need({k: spec[k] for k in POLICIES[family]} == POLICIES[family],
         "exact original application population and resource policy")
    expected = {"api112": "current110_capacity_api112.py",
                "copy112": "current110_capacity_copy_fixed.py",
                "fixed208": "current110_capacity_copy_fixed.py",
                "sgd-lifecycle": "current110_capacity_sgd_lifecycle.py"}[family]
    need(spec["entry"] == "tools/current_runtime/" + expected,
         "one explicit candidate application entry")
    command = [sys.executable, "-I", "-S", "-B", str(root / spec["entry"])]
    if family in ("copy112", "fixed208"):
        command += ["--repository", str(root), "--family", family]
    command += ["--package", str(run_root / "capacity-prepare/result/package"),
                "--native-report", str(run_root / "capacity-native/result/REPORT.json"),
                "--machine-report", str(run_root / "capacity-machine/result/REPORT.json"),
                "--head", head, "--output", str(output / "result")]
    return command, spec


def application_layout(args):
    need(args.stage.startswith("capacity-") and args.stage[9:] in POLICIES,
         "one explicit complete application family")
    family = args.stage[9:]
    root, output = plain_path(args.repo), plain_path(args.output)
    run_root = output.parent
    need(re.fullmatch("[0-9a-f]{40}", args.head)
         and re.fullmatch("[1-9][0-9]*", args.run_id)
         and re.fullmatch("[1-9][0-9]*", args.run_attempt) and args.job == "capacity",
         "actual workflow head and independent run identifiers")
    need(output.name == args.stage
         and run_root.name == "heptatorch-current110-capacity-" + args.run_id + "-" + args.run_attempt
         and args.unit == "heptatorch-current110-" + args.stage + "-" + args.run_id + "-" + args.run_attempt,
         "same-run private application service and output")
    need(not output.exists() and root != output and root not in output.parents and output not in root.parents,
         "fresh application output outside the active checkout")
    return family, root, run_root, output


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument("stage", choices=tuple("capacity-" + name for name in POLICIES))
    for name in ("unit", "head", "run-id", "run-attempt", "job"):
        parser.add_argument("--" + name, required=True)
    for name in ("repo", "output"):
        parser.add_argument("--" + name, type=Path, required=True)
    args = parser.parse_args(argv)
    need(sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode and not sys.flags.optimize,
         "isolated assertion-enabled application supervision")
    family, root, run_root, output = application_layout(args)
    output.mkdir(parents=True, exist_ok=False)
    start = time.monotonic()
    report = {"schema": SCHEMA, "status": "FAIL", "stage": args.stage, "family": family,
              "head": args.head, "run_id": args.run_id, "run_attempt": args.run_attempt,
              "job": args.job, "ci_root": str(run_root), "input_files": [],
              "execution_origin": "new-independent-CI-capacity-application-execution",
              "H_original_job_completed": False, "historical_native_result_inherited": False,
              "active_PROFILE_modified": False, "runtime_qualified": False,
              "full_SOURCE_admission": None, "original32_qualification": None,
              "full_pytorch_rewrite_complete": False, "qualification": None}
    save(output / "START.json", dict(report))
    watched = []
    failure = None

    def bind(path, expected=None):
        path = plain_path(path)
        need(root in path.parents or run_root in path.parents,
             "application reads restricted to this checkout and the same actual run")
        raw, row = read(path, expected)
        if root in path.parents:
            relative = path.relative_to(root).as_posix()
            command = ["/usr/bin/git", "--no-replace-objects", "-C", str(root),
                       "cat-file", "blob", args.head + ":" + relative]
            committed = subprocess.check_output(command, timeout=10,
                env={"PATH": "/usr/bin:/bin", "LC_ALL": "C"})
            need(committed == raw, "complete application input differs from committed bytes: " + relative)
            row.update(commit_path=relative, whole_commit_blob_equal=True,
                git_blob_sha1=hashlib.sha1(b"blob " + str(len(raw)).encode() + b"\0" + raw).hexdigest())
        watched.append((path, raw, row))
        report["input_files"].append(row)
        return raw

    try:
        bind(Path(__file__))
        actual_head = subprocess.check_output(["/usr/bin/git", "-C", str(root), "rev-parse", "HEAD"],
            timeout=10, env={"PATH": "/usr/bin:/bin", "LC_ALL": "C"}).decode().strip()
        need(actual_head == args.head, "real checkout equals requested workflow commit")
        policy = POLICIES[family]
        report["limits"] = observe_application_limits(args.unit, policy["nice"],
            policy["memory_max_bytes"], policy["timeout_seconds"])
        save(output / "OBSERVED_LIMITS.json", report["limits"])
        report["python"] = {"executable": sys.executable, "version": sys.version,
            "platform": platform.platform(), "machine": platform.machine(),
            "image": read(Path(sys.executable).resolve())[1]}
        manifest = parse(bind(root / ASSETS, (ASSETS_PIN["bytes"], ASSETS_PIN["sha256"])))
        need(manifest["schema"] == "heptatorch.capacity-applications.fixed-assets.v2"
             and manifest["base_driver"] == {"path": BASE_DRIVER,
                 "bytes": BASE_DRIVER_PIN[0], "sha256": BASE_DRIVER_PIN[1]}
             and manifest["active_PROFILE_modified"] is False
             and manifest["candidate_application_results"] is None
             and manifest["numerical_qualification"] is None,
             "complete fixed application manifest without inherited results")
        source = bind(root / BASE_DRIVER, BASE_DRIVER_PIN)
        driver = types.ModuleType("capacity_application_original_driver")
        driver.__file__ = str(root / BASE_DRIVER)
        exec(compile(source, driver.__file__, "exec", dont_inherit=True, optimize=0), driver.__dict__)
        for relative, row in sorted(manifest["runtime"].items()):
            path = PurePosixPath(relative)
            need(not path.is_absolute() and ".." not in path.parts and path.as_posix() == relative,
                 "explicit committed runtime asset")
            raw = bind(root.joinpath(*path.parts), (row["bytes"], row["sha256"]))
            need(hashlib.sha1(b"blob " + str(len(raw)).encode() + b"\0" + raw).hexdigest() == row["git_blob"],
                 "whole runtime asset Git object")
        for relative, row in sorted(manifest["original"][family].items()):
            path = PurePosixPath(relative)
            need(not path.is_absolute() and ".." not in path.parts and path.as_posix() == relative,
                 "explicit complete original application input")
            bind(root.joinpath(*path.parts), (row["bytes"], row["sha256"]))
        baseline = driver.cap_baseline(run_root, args.head, args.run_id, args.run_attempt, bind)
        prerequisites = {stage: driver.cap_previous(run_root, stage, args.head, args.run_id,
            args.run_attempt, bind) for stage in driver.CAP_STAGES}
        report["baseline_machine_proof"] = baseline["proof"]
        report["prerequisites"] = {stage: {"path": str(run_root / stage / "REPORT.json"),
            **identity(bind(run_root / stage / "REPORT.json"))} for stage in prerequisites}
        native_report = run_root / "capacity-native/result/REPORT.json"
        machine_report = run_root / "capacity-machine/result/REPORT.json"
        native_result, machine_result = parse(bind(native_report)), parse(bind(machine_report))
        need(prerequisites["capacity-native"]["stage_result"] == native_result
             and prerequisites["capacity-machine"]["stage_result"] == machine_result,
             "entire actual candidate result objects in the same invocation")
        report["machine_prerequisite"] = driver.complete_machine_result(
            machine_result, native_result, run_root / "capacity-machine", bind)
        command, spec = application_command(family, manifest, root, run_root, output, args.head)
        report["command"] = command
        report["resource_policy"] = dict(policy, cpu_quota=None)
        save(output / "REQUEST.json", {"schema": "heptatorch.capacity-applications.request.v2",
            "stage": args.stage, "family": family, "argv": command, "head": args.head,
            "run_id": args.run_id, "run_attempt": args.run_attempt, "job": args.job,
            "service": args.unit, "resource_policy": report["resource_policy"],
            "native_report": {"path": str(native_report), **identity(bind(native_report))},
            "machine_report": {"path": str(machine_report), **identity(bind(machine_report))},
            "candidate_native_prebound": False, "historical_H_execution_claimed": False,
            "qualification": None})
        code, stdout, stderr, process = child(command, root, output, report["limits"]["cgroup"])
        report["process"] = process
        if (output / "result/REPORT.json").is_file():
            result_raw = bind(output / "result/REPORT.json")
            report["complete_stage_result"] = {"path": str(output / "result/REPORT.json"),
                **identity(result_raw)}
            report["stage_result"] = parse(result_raw)
        need(code == 0 and not stderr, "application child failed; all original raw results and streams retained")
        result, original = validate_application(types.SimpleNamespace(stage=family, head=args.head),
            output, native_result, machine_result, native_report, machine_report, bind)
        need(report["stage_result"] == result, "full original application result equals the recorded raw report")
        report["original_validation"] = original
        for path, before, row in watched:
            after, current = read(path, (row["bytes"], row["sha256"]))
            need(after == before and current["version"] == row["version"],
                 "all full application input versions and bytes unchanged")
        report["all_watched_inputs_unchanged"] = True
        cgroup = Path("/sys/fs/cgroup").joinpath(*PurePosixPath(report["limits"]["cgroup"]).parts[1:])
        report["memory_events_after"] = (cgroup / "memory.events").read_text()
        report["status"] = "PASS_COMPLETE_CAPACITY_" + family.upper().replace("-", "_") + "_ONLY"
    except BaseException:
        failure = traceback.format_exc()
        report["status"] = "FAIL"
        report["error"] = failure
    report["elapsed_seconds"] = time.monotonic() - start
    result_pin = save(output / "REPORT.json", report)
    print(json.dumps({"status": report["status"], "stage": args.stage, "report": result_pin,
        "runtime_qualified": False, "qualification": None}, sort_keys=True))
    if failure:
        print(failure, file=sys.stderr)
    return 1 if failure else 0


if __name__ == "__main__":
    raise SystemExit(main())
