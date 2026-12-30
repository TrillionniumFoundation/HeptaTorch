#!/usr/bin/env python3
"""Run one independent current110 CI stage with observed cgroup limits."""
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
import zlib

MEMORY_MAX = 4294967296
WALL_SECONDS = 600
CONTROLS = "tools/current_runtime/current110_toolchain"
ENTRY = "tools/current_runtime/current110.py"
ENTRY_PIN = (11424, "8a85e0296fdfbd37f467ce9e61ea79281e7e1a718a61e79ca6f545c9d1493b91")
PROFILE = "runtime/current110/PROFILE.json"
PROFILE_PIN = (21724, "f7066be330237dbb7270c1acfca4f1d15fed6d295e01c46bbba353532d986431")
MACHINE = "tools/current_runtime/current110_machine64.py"
MACHINE_PIN = (42267, "0301168f3872e660b241867c6f79d4e309f122bd44947ebe9a696e10d61bdb97")
SOURCE_PINS = {
    "BUILD.py": (10159, "d19ba230eb0d3975add4b67086cfce5251a9322e1f24ee0c1a4ae3688b32a4f4"),
    "audit.py": (6906, "348d654ea3b728f4e741a75a01d699178264db26eacda6b0de1da4177c5ef694"),
    "bootstrap.py": (3585, "8624652b36f60ebd9bcdcccf490af3a8c6520fcf3c78a39aeba08d0aa9d0dac6"),
    "image16_source.py": (4069, "399657c88437e56e56785134c3a11c0db166d0f153846253e15e5b29d9c67598"),
    "page_stack_source.py": (7824, "d523e6247aabd41b1ff2855df0bcd137abbaee685a979f62f4bbf507bfc38e4c"),
    "entropy.hepta": (307121, "7bba866ece4f33fb6b1973e33475d868376f2b804d5ce81116cf206cfff31c34"),
    "bootstrap.tar.xz": (292156, "9a8b8c92b1745ac5e27272cb711ff08f79595f79d37873e99c79764fd5014641"),
}
TOOLS = {
    "inputs/stack-module-compiler": (729088, "b1c851a0896fa6071f800e1146c3c27d0c6cf85059e9a6281b46d42908a3f59f"),
    "inputs/bootstrap-bridge": (421888, "caf46f20eff1ae036a9a459151954bc1948da1f71e392d6649e00d8d751e7286"),
    "parent-linker": (450560, "63ccc847f9e0ae61f2642922d8023e3e75d71ae5a37d66d7a994ee009947fc68"),
    "candidate-linker": (450560, "9bfa0583f822697d54669542fbf3dd0f31893bee145384947a538114b4534322"),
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

def observe_limits(unit, expected_nice):
    need(re.fullmatch(r"heptatorch-current110-(?:toolchain|native|source|machine)-[0-9]+-[0-9]+", unit),
         "explicit CI stage service name required")
    cgroup_text = Path("/proc/self/cgroup").read_text()
    rows = [line[3:] for line in cgroup_text.splitlines() if line.startswith("0::")]
    need(len(rows) == 1, "one unified cgroup required")
    relative = PurePosixPath(rows[0])
    need(relative.is_absolute() and ".." not in relative.parts and str(relative) == rows[0],
         "canonical cgroup required")
    cgroup = Path("/sys/fs/cgroup").joinpath(*relative.parts[1:])
    memory = (cgroup / "memory.max").read_text().strip()
    need(memory == str(MEMORY_MAX), "observed aggregate memory.max must be 4 GiB")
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
         and duration_seconds(properties["RuntimeMaxUSec"]) == WALL_SECONDS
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
    return {"aggregate_memory_max_bytes": MEMORY_MAX, "runtime_max_seconds": WALL_SECONDS,
            "nice": nice, "service_CPU_quota": None, "ancestor_CPU_limits": cpu_limits,
            "service": unit, "properties": properties,
            "systemctl_argv": command, "systemctl_stdout": result.stdout.decode(),
            "systemctl_stderr": result.stderr.decode(), "cgroup": rows[0],
            "cgroup_membership": cgroup_text,
            "memory_events_before": (cgroup / "memory.events").read_text()}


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


def complete_machine_result(result, native_result, output, bind):
    need(result["schema"] == "heptatorch.current110.ci-machine64.v1"
         and result["status"] == "PASS_ALL64_DIAGNOSTIC_MACHINE_READBACK_ONLY"
         and result["units_decoded"] == 64 and result["error"] is None and result["observed_nice"] == 19
         and result["execution_origin"] == "new-independent-CI-execution"
         and result["historical_H_job_completion_claimed"] is False,
         "complete new CI all64 machine result required")
    for key in ("all_inputs_unchanged", "all110_files_fully_read", "all65_products_fully_read",
                "all64_call_matrices_recomputed", "all64_machine_frames_decoded",
                "whole_stack_longest_path_recomputed", "all14_limits_unchanged",
                "original65_process_records_fully_verified", "original65_child_argv_cwd_env_runtime_observed",
                "all_canonical_input_versions_unchanged", "all_ci_metadata_versions_unchanged"):
        need(result[key] is True, "complete machine predicate: " + key)
    need(result["native"] == native_result["native"] and result["original65"] == native_result["build"]
         and result["runtime_qualified"] is False and result["native_execution"] is False
         and result["full_SOURCE_admission"] is None and result["numerical_qualification"] is None,
         "this same CI65 image remains unqualified for application semantics")
    result_root = output / "result"
    def whole_row(row, name):
        need(set(row) == {"path", "bytes", "sha256"}
             and row["path"] == str(result_root / name)
             and type(row["bytes"]) is int and row["bytes"] >= 0,
             "exact new machine output row")
        return bind(result_root / name, (row["bytes"], row["sha256"]))
    for key, name in (("request", "REQUEST.json"), ("source_index", "CANONICAL_SOURCE_INDEX.json"),
                      ("complete_ci65_binding", "COMPLETE_CI65_ACTUAL_BINDING.json"),
                      ("complete_current_image_startup_stack", "COMPLETE_CURRENT_IMAGE_STARTUP_STACK.json")):
        whole_row(result[key], name)
    handoff = parse(bind(result_root / "HANDOFF.json"))
    whole_row(handoff["report"], "REPORT.json")
    need(handoff["status"] == result["status"] and handoff["native"] == result["native"]
         and handoff["source_index"] == result["source_index"]
         and handoff["complete_machine_proof"] == result["complete_machine_proof"]
         and handoff["full_SOURCE_admission"] is None and handoff["numerical_qualification"] is None,
         "complete actual machine handoff")
    packed = whole_row(result["complete_machine_proof"]["compressed"], "COMPLETE64_MACHINE_STACK_PROOF.json.zlib")
    expected = result["complete_machine_proof"]["decoded"]
    need(set(expected) == {"bytes", "sha256"} and type(expected["bytes"]) is int
         and 0 < expected["bytes"] <= 268435456, "bounded complete machine proof")
    decoder = zlib.decompressobj()
    raw = decoder.decompress(packed, expected["bytes"] + 1)
    need(decoder.eof and not decoder.unused_data and not decoder.unconsumed_tail
         and identity(raw) == expected, "entire single zlib machine proof identity")
    proof = parse(raw)
    need((json.dumps(proof, sort_keys=True, indent=2, allow_nan=False) + "\n").encode() == raw,
         "complete machine proof JSON bytes preserved")
    need(proof["schema"] == "heptatorch.current110.ci-machine64.complete-proof.v1"
         and proof["execution_origin"] == result["execution_origin"]
         and proof["source_index"] == result["source_index"] and proof["native"] == result["native"]
         and proof["original_build"] == result["original65"]
         and proof["original_limits"] == result["original_limits"]
         and proof["complete_ci65_binding"] == result["complete_ci65_binding"]
         and proof["original_processes"] == native_result["preserved_original_process_records"]
         and proof["runtime_observed_children"] == native_result["children"]
         and len(proof["units"]) == 64 and proof["all64_call_matrices_recomputed"] is True
         and proof["all64_machine_frames_decoded"] is True
         and proof["original65_child_argv_cwd_env_runtime_observed"] is True
         and proof["native_executed"] is False and proof["historical_H_job_completion_claimed"] is False
         and proof["full_SOURCE_admission"] is None and proof["numerical_qualification"] is None,
         "complete proof belongs to this entire new CI65")
    paths = proof["complete_stack"]["per_function_path_bytes"]
    expected_paths = {str(i) + ":" + str(j) for i, unit in enumerate(proof["units"])
                      for j, _ in enumerate(unit["decoded"]["records"])}
    need(paths and set(paths) == expected_paths
         and max(paths.values()) == result["stack"]["maximum_path_bytes"]
         and all(type(value) is int and 0 <= value <= result["stack"]["maximum_path_bytes"] for value in paths.values())
         and {k: v for k, v in proof["complete_stack"].items() if k != "per_function_path_bytes"} == result["stack"],
         "every decoded function path retained in the complete proof")
    return {"complete_machine_proof": result["complete_machine_proof"],
            "full_decoded_proof_verified": True, "all_function_paths": len(paths),
            "all_original_processes": len(proof["original_processes"]), "all_units": len(proof["units"])}


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument("stage", choices=("source", "toolchain", "native", "machine"))
    parser.add_argument("--unit", required=True)
    parser.add_argument("--repo", type=Path, required=True)
    parser.add_argument("--head", required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--toolchain", type=Path)
    parser.add_argument("--supervisor", type=Path)
    parser.add_argument("--supervisor-bytes", type=int)
    parser.add_argument("--supervisor-sha256")
    parser.add_argument("--native-report", type=Path)
    args = parser.parse_args(argv)
    need(sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode and not sys.flags.optimize,
         "isolated assertion-enabled standard-library execution required")
    root, output = plain_path(args.repo), plain_path(args.output)
    need(re.fullmatch(r"[0-9a-f]{40}", args.head), "fixed checkout commit required")
    need(not output.exists() and root != output and root not in output.parents and output not in root.parents,
         "fresh CI output outside the repository required")
    output.mkdir(parents=True, exist_ok=False)
    report = {"schema": "heptatorch.current110.independent-ci-stage.v1", "status": "FAIL",
              "stage": args.stage, "head": args.head, "input_files": [],
              "H_original_job_completed": False, "runtime_qualified": False,
              "full_pytorch_rewrite_complete": False}
    save(output / "START.json", dict(report))
    watched = []
    def bind(path, pin=None):
        raw, row = read(path, pin)
        try:
            relative = plain_path(path).relative_to(root).as_posix()
        except ValueError:
            relative = None
        if relative is not None:
            command = ["/usr/bin/git", "--no-replace-objects", "-C", str(root),
                       "cat-file", "blob", args.head + ":" + relative]
            original = subprocess.check_output(command, timeout=10, env={"PATH": "/usr/bin:/bin", "LC_ALL": "C"})
            need(original == raw, "committed input differs from working file: " + relative)
            row["commit_path"] = relative
            row["whole_commit_blob_equal"] = True
            row["git_blob_sha1"] = hashlib.sha1(b"blob " + str(len(raw)).encode() + b"\0" + raw).hexdigest()
        watched.append((path, raw, row))
        report["input_files"].append(row)
        return raw
    failure = None
    try:
        bind(Path(__file__))
        actual_head = subprocess.check_output(["/usr/bin/git", "-C", str(root), "rev-parse", "HEAD"],
                                              timeout=10, env={"PATH": "/usr/bin:/bin", "LC_ALL": "C"}).decode().strip()
        need(actual_head == args.head, "checkout differs from requested commit")
        report["limits"] = observe_limits(args.unit, 19 if args.stage in ("toolchain", "machine") else 0)
        save(output / "OBSERVED_LIMITS.json", report["limits"])
        report["python"] = {"executable": sys.executable, "version": sys.version,
                            "platform": platform.platform(), "machine": platform.machine()}
        report["python"]["image"] = read(Path(sys.executable).resolve())[1]
        if args.stage == "toolchain":
            controls = root / CONTROLS
            for name, pin in SOURCE_PINS.items():
                bind(controls / name, pin)
            command = [sys.executable, "-I", "-S", "-B", str(controls / "BUILD.py"),
                       "--repo", str(controls), "--bootstrap-capsule", str(controls / "bootstrap.tar.xz"),
                       "--output", str(output / "build"), "--expected-native", TOOLS["candidate-linker"][1]]
        else:
            bind(root / PROFILE, PROFILE_PIN)
            bind(root / ENTRY, ENTRY_PIN)
            if args.stage == "source":
                command = [sys.executable, "-I", "-S", "-B", str(root / ENTRY),
                           "--package", str(root / "runtime/current110"), "check"]
            elif args.stage == "machine":
                need(args.native_report is not None, "actual completed CI65 report required")
                native_report = plain_path(args.native_report)
                need(native_report.name == "REPORT.json" and native_report.parent.name == "result",
                     "exact native stage result path")
                native_root = native_report.parent.parent
                need(native_root.name == "native" and native_root.parent == output.parent
                     and output.name == "machine", "same CI run output roots")
                native_outer = parse(bind(native_root / "REPORT.json"))
                native_result = parse(bind(native_report))
                need(native_outer["schema"] == report["schema"] and native_outer["stage"] == "native"
                     and native_outer["head"] == args.head
                     and native_outer["status"] == "PASS_INDEPENDENT_NATIVE_BUILD_ONLY"
                     and native_outer["all_watched_inputs_unchanged"] is True
                     and native_outer["native_result"] == native_result
                     and native_outer["limits"]["aggregate_memory_max_bytes"] == MEMORY_MAX
                     and native_outer["limits"]["runtime_max_seconds"] == WALL_SECONDS
                     and native_outer["limits"]["nice"] == 0
                     and native_outer["limits"]["service_CPU_quota"] is None,
                     "same new completed CI65 with observed original resource limits")
                p = native_outer["process"]
                need(p["exit_code"] == 0 and p["stdout_EOF"] is True and p["stderr_EOF"] is True
                     and p["all_child_processes_terminated"] is True and p["stderr"]["bytes"] == 0,
                     "actual native supervisor complete exit and stream EOF")
                bind(root / MACHINE, MACHINE_PIN)
                command = [sys.executable, "-I", "-S", "-B", str(root / MACHINE),
                           "--package", str(root / "runtime/current110"), "--report", str(native_report),
                           "--output", str(output / "result")]
            else:
                need(args.toolchain is not None and args.supervisor is not None
                     and args.supervisor_bytes is not None and args.supervisor_bytes > 0
                     and args.supervisor_sha256 and re.fullmatch(r"[0-9a-f]{64}", args.supervisor_sha256),
                     "complete fixed native supervisor and newly built toolchain required")
                tools = plain_path(args.toolchain)
                for name, pin in TOOLS.items():
                    bind(tools / name, pin)
                supervisor = plain_path(args.supervisor)
                bind(supervisor, (args.supervisor_bytes, args.supervisor_sha256))
                command = [sys.executable, "-I", "-S", "-B", str(supervisor),
                           "--package", str(root / "runtime/current110"),
                           "--compiler", str(tools / "inputs/stack-module-compiler"),
                           "--linker", str(tools / "candidate-linker"),
                           "--output", str(output / "result")]
        code, stdout, stderr, process = child(command, root, output, report["limits"]["cgroup"])
        report["process"] = process
        need(code == 0 and not stderr, "CI child failed; complete streams are retained")
        if args.stage == "toolchain":
            result = parse(bind(output / "build/build.json"))
            need(result["status"] == "PASS_NEW_NATIVE_PAGE_STACK_BUILD"
                 and result["actual_native_processes"] == 4 and len(result["processes"]) == 4
                 and result["all_complete_inputs_unchanged"] is True
                 and result["candidate_identity_locked"] is True, "complete new four-process build required")
            for name, pin in TOOLS.items():
                bind(output / "build" / name, pin)
            report["products"] = result["products"]
            report["status"] = "PASS_NEW_EXACT_TOOLCHAIN_BUILD"
        elif args.stage == "source":
            result = parse(stdout)
            need(result["status"] == "PASS_COMPLETE110_SOURCE_ONLY"
                 and result["source_files"] == 110 and result["all_inputs_unchanged"] is True
                 and result["native_tools_executed"] is False, "complete source-only result required")
            report["source_result"] = result
            report["status"] = "PASS_COMPLETE110_SOURCE_ONLY"
        elif args.stage == "machine":
            result = parse(bind(output / "result/REPORT.json"))
            report["machine_proof_readback"] = complete_machine_result(result, native_result, output, bind)
            report["machine_result"] = result
            report["status"] = "PASS_INDEPENDENT_COMPLETE64_MACHINE_READBACK_ONLY"
        else:
            result = parse(bind(output / "result/REPORT.json"))
            need(result["status"] == "PASS_CI_FRESH_ORIGINAL65_BUILD"
                 and len(result["children"]) == 65 and result["all65_children_completed"] is True
                 and result["all65_products_fully_read"] is True
                 and result["all_canonical_input_versions_unchanged"] is True
                 and result["runtime_qualified"] is False, "complete independent native supervision required")
            report["native_result"] = result
            report["status"] = "PASS_INDEPENDENT_NATIVE_BUILD_ONLY"
        for path, before, row in watched:
            after, current = read(path, (row["bytes"], row["sha256"]))
            need(after == before and current["version"] == row["version"], "CI input changed after execution")
        report["all_watched_inputs_unchanged"] = True
        cgroup = Path("/sys/fs/cgroup").joinpath(*PurePosixPath(report["limits"]["cgroup"]).parts[1:])
        report["memory_events_after"] = (cgroup / "memory.events").read_text()
    except BaseException:
        failure = traceback.format_exc()
        report["status"] = "FAIL"
        report["error"] = failure
    report_pin = save(output / "REPORT.json", report)
    print(json.dumps({"status": report["status"], "stage": args.stage, "report": report_pin,
                      "runtime_qualified": False, "full_pytorch_rewrite_complete": False}, sort_keys=True))
    if failure:
        print(failure, file=sys.stderr)
    return 1 if failure else 0


if __name__ == "__main__":
    raise SystemExit(main())
