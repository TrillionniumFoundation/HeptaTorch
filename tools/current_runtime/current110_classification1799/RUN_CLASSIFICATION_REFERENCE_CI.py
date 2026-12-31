#!/usr/bin/env python3
"""Run each complete original classification Torch capture in an independent CI service."""
import argparse
import codecs
import importlib.util
import zlib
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

MEMORY_MAX = 4294967296
WALL_SECONDS = 610
BINDING_FACTORY_PIN = (48003, 'aeda95f8abc5aa67d85e87a4f999e4f5b810a14f2b4851536fdff0fe500d600c')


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
    need(re.fullmatch(r"heptatorch-reference-(?:original731|additional1068)-[0-9]+-[0-9]+", unit),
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


def child(argv, root, output, cgroup_name, stdin_path, stdin_pin):
    stdout_path, stderr_path = output / "child.stdout", output / "child.stderr"
    environment = {"PATH": "/usr/bin:/bin", "LC_ALL": "C", "PYTHONDONTWRITEBYTECODE": "1"}
    stdin_raw, stdin_before = read(stdin_path, stdin_pin)
    need(len(stdin_raw) <= 262144, "bounded complete environment request stdin")
    start = time.monotonic()
    with stdin_path.open("rb") as source_input, stdout_path.open("xb") as stdout, stderr_path.open("xb") as stderr:
        process = subprocess.Popen(argv, stdin=source_input, stdout=stdout, stderr=stderr,
                                   cwd=root, env=environment)
        code = process.wait()
        stdin_complete = source_input.tell() == len(stdin_raw) and source_input.read(1) == b""
        stdout.flush()
        stderr.flush()
        os.fsync(stdout.fileno())
        os.fsync(stderr.fileno())
    stdin_after_raw, stdin_after = read(stdin_path, stdin_pin)
    stdin_unchanged = stdin_after_raw == stdin_raw and stdin_after == stdin_before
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
    record = {"stdin": stdin_before, "stdin_after": stdin_after,
              "stdin_consumed_complete": stdin_complete,
              "stdin_complete_bytes_unchanged": stdin_unchanged, "argv": argv, "cwd": str(root), "environment": environment, "pid": process.pid,
              "exit_code": code, "elapsed_seconds": time.monotonic() - start, "child_reaped": True,
              "stdout": out_row, "stderr": err_row, "stdout_EOF": True, "stderr_EOF": True,
              "cgroup_members_after_child_exit": members, "child_cgroups": child_cgroups,
              "all_child_processes_terminated": descendants_gone,
              "outer_timeout_enforcer": "observed systemd RuntimeMaxUSec; whole cgroup KillMode"}
    save(output / "CHILD.json", record)
    return code, read(stdout_path)[0], read(stderr_path)[0], record



def load_pinned_module(raw, path, name):
    spec = importlib.util.spec_from_loader(name, loader=None)
    value = importlib.util.module_from_spec(spec)
    value.__file__ = str(path)
    exec(compile(raw, str(path), "exec"), value.__dict__)
    return value


def replay_reference_binding(factory_path, binding_path, bind):
    factory_raw = bind(factory_path, BINDING_FACTORY_PIN)
    factory = load_pinned_module(factory_raw, factory_path, "_independent_complete_reference_factory")
    report_raw = bind(binding_path)
    report = parse(report_raw)
    need(report["schema"] == "r54.classification1799.independent-reference-binding.actual.v1"
         and report["status"] == "PASS_INDEPENDENT_REFERENCE_BINDING_ONLY"
         and report["output_files"] == 102 and report["source_files"] == 92
         and report["Python_AST_files"] == 73 and report["source_identity_changes"] == 0
         and report["other_complete_source_files_unchanged"] == 92
         and report["request_identity_changes"] == 16
         and report["focused_metadata_negatives"] == 24 and report["marker_state_negative"] == 1
         and report["all_complete_forward_inverse_relations"] is True
         and report["all_complete_input_identities_unchanged"] is True
         and report["Torch_executed"] is False and report["native_executed"] is False
         and report["reference_qualification"] is None and report["native_qualification"] is None,
         "complete genuine independent preparation before reference execution")
    argv = report["actual_argv"]
    need(argv[1:4] == ["-I", "-S", "-B"] and argv[4] == str(factory_path),
         "actual preparation invocation uses the entire pinned pure binder")
    parser = argparse.ArgumentParser(allow_abbrev=False)
    parser.add_argument("--pipeline-report", type=Path, required=True)
    parser.add_argument("--pipeline-bytes", type=int, required=True)
    parser.add_argument("--pipeline-sha256", required=True)
    parser.add_argument("--original-binder", type=Path, required=True)
    parser.add_argument("--environment-factory", type=Path, required=True)
    parser.add_argument("--classification-bank", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    arguments = parser.parse_args(argv[5:])
    need(arguments.output == binding_path.parent, "exact actual binding output root")
    expected, state = factory.derive(arguments, arguments.output)
    need(set(expected) == set(report["files"]) and len(expected) == 102,
         "complete current original102-product replay")
    product_rows = report["files"]
    for name, raw in expected.items():
        row = product_rows[name]
        need(row["path"] == str(arguments.output / name)
             and identity(raw) == {k: row[k] for k in ("bytes", "sha256")}
             and bind(Path(row["path"]), (row["bytes"], row["sha256"])) == raw,
             "all current actual source and binding products are byte identical: " + name)
    initial = list(factory.WATCH.values())
    for row in initial:
        factory.whole(row)
        need(factory.WATCH[row["path"]] == row, "entire actual environment inputs survive replay")
    evidence = parse(bind(Path(report["complete_inputs"]["path"]),
                          (report["complete_inputs"]["bytes"], report["complete_inputs"]["sha256"])))
    need(evidence["first"] == evidence["last"]
         and evidence["all_nine_physical_fields_and_entire_bytes_equal"] is True,
         "entire original binding input custody")
    for row in evidence["first"]:
        factory.whole(row)
        need(factory.WATCH[row["path"]] == row, "all earlier binding input identities remain exact")
    ready = parse(expected["READY.json"])
    plan = parse(expected["SOURCE_PLAN.json"])
    return factory, ready, plan, expected, product_rows, {
        "complete_factory_replay_equal": True,
        "actual_binding_report": {"path": str(binding_path), **identity(report_raw)},
        "all102_outputs": product_rows, "all_complete_environment_inputs": initial,
        "all_complete_source_inverses_replayed": True,
        "fixed_original_cases": 731, "fixed_additional_cases": 1068,
        "source_identity_changes": 0, "historical_H_qualification_inherited": False}

def validate_reference_arguments(role, ready, rows, raw, destination):
    index, count, folder = (0, 731, "rankn_typed_classify_v1") if role == "original731" else (1, 1068, "r54_smallint_classify_v1")
    request, launch = ready["roles"][index], parse(raw)
    entry_name = "reference-inputs/repository/tests/" + folder + "/supervise_reference.py"
    entry = rows[entry_name]
    command = [request["python"]["path"], "-I", "-S", "-B", entry["path"],
               "--python", request["python"]["path"], "--wheel", request["wheel"]["path"],
               "--pip-install", request["pip_install"]["path"], "--output", request["output"],
               "--process-output", request["process_output"], "--timeout", "600"]
    need(request["ready"] is True and request["role"] == role and request["cases"] == count and request["calls"] == 3 * count
         and request["entry"] == entry
         and launch["schema"] == "heptatorch.classification1799.independent-reference-execution.v1"
         and launch["role"] == role and [launch["command"], *launch["args"]] == command
         and launch["stdin"] == "" and launch["cwd"] == str(destination)
         and launch["output"] == request["output"] and launch["process_output"] == request["process_output"]
         and launch["environment"] == {k: request[k] for k in ("python", "wheel", "pip_install")}
         and launch["entry"] == entry and launch["cases"] == count and launch["calls"] == 3 * count
         and launch["systemd"] == {"runtime_max_seconds": 610, "memory_max_bytes": 4294967296,
             "nice": 19, "CPUQuota": None, "kill_mode": "control-group"}
         and launch["original_inner_timeout_seconds"] == request["original_inner_timeout_seconds"] == 600
         and launch["original_supervisor_timeout_seconds"] == request["original_supervisor_timeout_seconds"] == 610
         and launch["original_output_cap_bytes"] == request["original_output_cap_bytes"] == 12582912
         and launch["original_free_floor_bytes"] == request["original_free_floor_bytes"] == 402653184
         and launch["original_MemAvailable_floor_bytes"] == request["original_MemAvailable_floor_bytes"] == 2147483648
         and launch["actual_reference_qualification"] is None and launch["native_qualification"] is None
         and launch["historical_H_execution_inherited"] is False,
         "exact original numerical argv, complete population and unchanged budgets")
    for name in ("output", "process_output"):
        path = plain_path(launch[name])
        need(path.parent == destination and not path.exists(), "fresh declared reference output")
    return launch, count

def pure_readback_guard(active):
    def audit(event, args):
        if not active[0]:
            return
        if event == "import" and (args[0] == "torch" or str(args[0]).startswith("torch.")):
            raise ValueError("complete reference readback cannot import Torch")
        if (event in ("subprocess.Popen", "os.system", "os.posix_spawn", "os.posix_spawnp")
                or event.startswith("os.exec") or event.startswith("socket.connect")):
            raise ValueError("complete reference readback cannot start a process or network")
        if event == "open":
            name, mode, flags = args
            if ((isinstance(flags, int) and flags & (os.O_WRONLY | os.O_RDWR | os.O_CREAT | os.O_TRUNC | os.O_APPEND))
                    or isinstance(mode, str) and any(c in mode for c in "wax+")):
                raise ValueError("complete reference readback is readonly")
        if event in ("os.mkdir", "os.remove", "os.rmdir", "os.rename", "os.link", "os.symlink",
                     "os.chmod", "os.utime", "os.truncate"):
            raise ValueError("complete reference readback cannot mutate physical inputs")
    sys.addaudithook(audit)


def complete_tree(root, maximum_bytes=12582912):
    need(root.resolve(strict=True) == root and root.is_dir(), "physical complete actual capture directory")
    records, size, allocated = {}, 0, 0
    for path in sorted(root.rglob("*")):
        before = path.lstat()
        need(not path.is_symlink() and (stat.S_ISREG(before.st_mode) or stat.S_ISDIR(before.st_mode)),
             "complete actual capture contains only ordinary files and directories")
        if path.is_dir():
            continue
        need(before.st_nlink == 1, "single physical capture file")
        size += before.st_size
        allocated += before.st_blocks * 512
        need(size <= maximum_bytes and allocated <= maximum_bytes and len(records) < 12000,
             "entire capture remains within the original12MiB cap")
        _, row = read(path)
        records[path.relative_to(root).as_posix()] = row
    return {"path": str(root), "files": records, "bytes": size, "allocated_bytes": allocated}


def reference_readback(role, launch, plan, output):
    directory, process_root = plain_path(launch["output"]), plain_path(launch["process_output"])
    source_rows = plan["files"]
    repository = Path(source_rows["repository/tests/rankn_typed_classify_v1/run.py"]["path"]).parents[2]
    folder = "rankn_typed_classify_v1" if role == "original731" else "r54_smallint_classify_v1"
    count = 731 if role == "original731" else 1068
    report_raw, report_row = read(directory / "report.json")
    report = parse(report_raw)
    process_raw, process_row = read(process_root / "process.json")
    process = parse(process_raw)
    preflight_raw, preflight_row = read(process_root / "preflight.json")
    preflight = parse(preflight_raw)
    need(process["status"] == "PASS_BOUNDED_ACTUAL_REFERENCE"
         and process["exit_code"] == 0 and process["violations"] == []
         and process["complete_sources_unchanged"] is True
         and process["stdout_EOF"] is True and process["stderr_EOF"] is True
         and process["cases"] == count and process["calls"] == 3 * count
         and process["cap_bytes"] == 12582912 and process["free_floor_bytes"] == 402653184
         and process["memory_floor_bytes"] == 2147483648 and process["native_executed"] is False
         and preflight["reference_cases"] == count and preflight["reference_calls"] == 3 * count
         and preflight["sampling"] is False and preflight["cap_bytes"] == 12582912
         and preflight["free_floor_bytes"] == 402653184 and preflight["memory_floor_bytes"] == 2147483648,
         "whole original numerical supervisor, both complete populations and every resource guard")
    producer = repository / "tests" / folder
    expected_argv = [launch["command"], "-I", "-S", "-B", str(producer / "collect_reference.py"),
                     "--python", launch["command"], "--wheel", launch["environment"]["wheel"]["path"],
                     "--pip-install", launch["environment"]["pip_install"]["path"],
                     "--output", str(directory), "--timeout", "600"]
    need(process["argv"] == expected_argv and report["interpreter"] == launch["command"],
         "actual original supervisor invokes the same complete current collector and interpreter")
    for name in ("stdout", "stderr"):
        raw, row = read(process_root / name)
        need(identity(raw) == process[name], "complete original supervisor stream bytes")
        if name == "stderr":
            need(not raw, "original reference supervisor has empty stderr")
    for path, expected in preflight["source_inputs"].items():
        read(Path(path), (expected["bytes"], expected["sha256"]))
    samples_name = "ORIGINAL731_FIXED_INPUT.json" if role == "original731" else "ADDITIONAL1068_FIXED_INPUT.json"
    samples_row = plan["case_files"][samples_name]
    fixed_raw, _ = read(Path(samples_row["path"]), (samples_row["bytes"], samples_row["sha256"]))
    fixed = parse(fixed_raw)
    need(len(fixed) == count, "complete immutable case array")
    ordinary_source = producer / ("run.py" if role == "original731" else "reference_readback.py")
    active = [True]
    pure_readback_guard(active)
    try:
        reader = load_pinned_module(read(ordinary_source)[0], ordinary_source, "_complete_original_" + role + "_reader")
        samples, refs, actual_report = reader.read_reference(directory)
        need(samples == fixed and len(refs) == count and actual_report == report
             and actual_report["cases"] == count and actual_report["calls"] == actual_report["success_calls"] == 3 * count
             and actual_report["error_calls"] == 0, "every original actual Torch reference and fixed input")
        canonical = (json.dumps(samples, sort_keys=True, indent=2, allow_nan=False) + "\n").encode()
        need(canonical == fixed_raw, "all full integer words and original serialized cases remain exact")
        installation_path = producer / "installation_readback.py"
        installation_reader = load_pinned_module(read(installation_path)[0], installation_path,
                                                 "_complete_installation_" + role)
        installation = installation_reader.read(directory, report)
        need(installation["status"] == "PASS_COMPLETE_IMMUTABLE_INSTALLATION_READBACK"
             and installation["immutable_files"] == 12567 and installation["before_after_equal"] is True,
             "all12567 immutable installation members and complete original mapping reader")
        installation_module = load_pinned_module(read(producer / "installation.py")[0],
            producer / "installation.py", "_original_installation_physical_" + role)
        physical = {}
        for key in ("python", "wheel", "pip_install"):
            expected = launch["environment"][key]
            record, unused = installation_module.stable(Path(expected["path"]))
            need({k: record[k] for k in ("path", "bytes", "sha256")} == expected,
                 "complete real current interpreter, wheel and pip report remain exact")
            physical[key] = record
        need(report["interpreter"] == launch["environment"]["python"]["path"]
             and installation["actual_arguments"] == [
                 "--wheel", launch["environment"]["wheel"]["path"],
                 "--pip-install", launch["environment"]["pip_install"]["path"]],
             "actual original collector arguments bind this complete current environment")
        proof = {"status": "PASS_CURRENT_ENVIRONMENT_PHYSICAL_READBACK",
                 "inputs": launch["environment"], "physical": physical,
                 "collector_full_immutable_installation": report["complete_immutable_installation"],
                 "entire_current_environment_verified_by_stage_factory": True,
                 "historical_H_qualification_inherited": False}
        repeated = reader.read_reference(directory)
        need(repeated == (samples, refs, actual_report),
             "complete original reference reader returns the same entire result on a second read")
        result_identity = identity((json.dumps(
            {"samples": samples, "references": refs, "report": actual_report},
            sort_keys=True, indent=2, allow_nan=False) + "\n").encode())
    finally:
        active[0] = False
    captures = complete_tree(directory)
    supervisor = complete_tree(process_root)
    need(captures["allocated_bytes"] + supervisor["allocated_bytes"] <= 12582912,
         "combined original reference and process outputs satisfy the unchanged12MiB cap")
    need(complete_tree(directory) == captures and complete_tree(process_root) == supervisor,
         "every complete capture and process file remains physically and byte identical")
    evidence = {
        "schema": "heptatorch.classification1799.complete-independent-reference-readback.v1",
        "role": role, "actual_reference_report": report_row,
        "actual_supervisor_report": process_row, "preflight": preflight_row,
        "original_cases": count, "original_calls": 3 * count, "original_error_calls": 0,
        "complete_original_reader_replayed_twice": True,
        "lossless_complete_python_result": result_identity,
        "full_immutable_installation": installation,
        "genuine_environment_inputs": proof,
        "actual_captures": captures, "actual_supervisor_files": supervisor,
        "all_actual_streams_and_files_fully_read": True,
        "native_executed": False, "historical_H_qualification_inherited": False,
    }
    save(output / "COMPLETE_REFERENCE_READBACK.json", evidence)
    return evidence, report_row, captures, supervisor
def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument("--repo", type=Path, required=True)
    parser.add_argument("--head", required=True)
    parser.add_argument("--unit", required=True)
    parser.add_argument("--factory", type=Path, required=True)
    parser.add_argument("--binding-report", type=Path, required=True)
    parser.add_argument("--binding-report-bytes", type=int, required=True)
    parser.add_argument("--binding-report-sha256", required=True)
    parser.add_argument("--role", choices=("original731", "additional1068"), required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args(argv)
    need(sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode
         and not sys.flags.optimize, "isolated assertion-enabled independent reference stage")
    root, output = plain_path(args.repo), plain_path(args.output)
    factory_path, binding_path = plain_path(args.factory), plain_path(args.binding_report)
    need(re.fullmatch("[0-9a-f]{40}", args.head)
         and re.fullmatch("heptatorch-reference-" + args.role + "-[1-9][0-9]*-[1-9][0-9]*", args.unit),
         "explicit immutable checkout and unique independent reference service")
    need(root.resolve(strict=True) == root and root.is_dir()
         and output.parent.resolve(strict=True) == output.parent and not output.exists()
         and root not in output.parents and output not in root.parents
         and binding_path.parent not in output.parents and output not in binding_path.parents,
         "fresh stage evidence separate from all sources and actual reference outputs")
    output.mkdir(mode=0o700, exist_ok=False)
    report = {"schema": "heptatorch.classification1799.independent-reference-stage.v1",
              "status": "FAIL", "role": args.role, "head": args.head,
              "actual_argv": list(sys.orig_argv), "input_files": [],
              "reference_qualification": None, "native_qualification": None,
              "H_original_job_completed": False, "native_executed": False}
    save(output / "START.json", dict(report))
    watched = []
    def bind(path, expected=None):
        raw, row = read(path, expected)
        try:
            relative = plain_path(path).relative_to(root).as_posix()
        except ValueError:
            relative = None
        if relative is not None:
            command = ["/usr/bin/git", "--no-replace-objects", "-C", str(root),
                       "cat-file", "blob", args.head + ":" + relative]
            committed = subprocess.check_output(command, timeout=10, env={"PATH": "/usr/bin:/bin", "LC_ALL": "C"})
            need(committed == raw, "complete committed reference controller source")
            row.update(commit_path=relative, whole_commit_blob_equal=True,
                       git_blob_sha1=hashlib.sha1(b"blob " + str(len(raw)).encode() + b"\0" + raw).hexdigest())
        watched.append((plain_path(path), raw, row))
        report["input_files"].append(row)
        return raw
    failure, started = None, time.monotonic()
    try:
        bind(Path(__file__).resolve(strict=True))
        actual_head = subprocess.check_output(
            ["/usr/bin/git", "-C", str(root), "rev-parse", "HEAD"],
            timeout=10, env={"PATH": "/usr/bin:/bin", "LC_ALL": "C"}).decode().strip()
        need(actual_head == args.head, "actual current independent checkout")
        report["limits"] = observe_limits(args.unit, 19)
        save(output / "OBSERVED_LIMITS.json", report["limits"])
        binding_raw = bind(binding_path, (args.binding_report_bytes, args.binding_report_sha256))
        factory, ready, plan, products, rows, relation = replay_reference_binding(factory_path, binding_path, bind)
        report["preparation"] = relation
        save(output / "COMPLETE_PREPARATION_REPLAY.json", relation)
        name = args.role.upper() + "_EXECUTION_ARGS.json"
        launch, count = validate_reference_arguments(
            args.role, ready, rows, products[name], binding_path.parent)
        for key in ("python", "wheel", "pip_install"):
            row = launch["environment"][key]
            bind(Path(row["path"]), (row["bytes"], row["sha256"]))
        report["actual_execution_args"] = launch
        save(output / "EXECUTION_ARGS.json", launch)
        empty = output / "EMPTY_STDIN"
        with empty.open("xb") as stream:
            stream.flush()
            os.fsync(stream.fileno())
        code, stdout, stderr, process = child(
            [launch["command"], *launch["args"]], plain_path(launch["cwd"]),
            output, report["limits"]["cgroup"], empty, (0, hashlib.sha256(b"").hexdigest()))
        report["process"] = process
        need(code == 0 and not stderr and process["stdin_consumed_complete"]
             and process["stdin_complete_bytes_unchanged"],
             "actual original complete reference supervisor succeeded")
        need(len(stdout) <= 12582912, "whole actual supervisor terminal within original output cap")
        readback, reference_row, captures, supervisor = reference_readback(args.role, launch, plan, output)
        terminal = parse(stdout)
        need(terminal == parse(read(Path(supervisor["files"]["process.json"]["path"]))[0]),
             "whole original supervisor stdout equals its original actual process report")
        for path, before, row in watched:
            after, current = read(path, (row["bytes"], row["sha256"]))
            need(after == before and current["version"] == row["version"],
                 "all actual preparation inputs and source files unchanged after real Torch")
        for row in list(factory.WATCH.values()):
            factory.whole(row)
        need("torch" not in sys.modules, "the supervising reader never imports Torch")
        report.update(
            status="PASS_COMPLETE_" + args.role.upper() + "_INDEPENDENT_TORCH_REFERENCE",
            cases=count, calls=3 * count, error_calls=0, reference_report=reference_row,
            complete_reference_readback={"path": str(output / "COMPLETE_REFERENCE_READBACK.json"),
                                         **identity(read(output / "COMPLETE_REFERENCE_READBACK.json")[0])},
            complete_original_reader_replayed_twice=True,
            all_complete_input_bytes_and_versions_unchanged=True,
            original_output_cap_bytes=12582912, original_inner_timeout_seconds=600,
            original_supervisor_timeout_seconds=610,
            original_free_floor_bytes=402653184, original_MemAvailable_floor_bytes=2147483648,
            genuine_new_Torch_execution=True,
            historical_H_qualification_inherited=False)
    except BaseException:
        failure = traceback.format_exc()
        report["error"] = failure
    report["elapsed_seconds"] = time.monotonic() - started
    row = save(output / "REPORT.json", report)
    print(json.dumps({"status": report["status"], "role": args.role,
                      "report": {"path": str(output / "REPORT.json"), **row},
                      "native_qualification": None}, sort_keys=True), flush=True)
    if failure:
        print(failure, file=sys.stderr)
    return 1 if failure else 0

if __name__ == "__main__":
    raise SystemExit(main())
