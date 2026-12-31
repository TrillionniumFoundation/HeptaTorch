#!/usr/bin/env python3
"""Run the complete original731/additional1068 classifier native gate against this job's genuine references."""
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
WALL_SECONDS = 1200
BINDING_FACTORY_PIN = (48106, "2d099b82d3cd52d3ae76f5d3dea91194358bae675b9012a5348cc081c057cfa1")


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
    need(re.fullmatch(r"heptatorch-classification1799-[0-9]+-[0-9]+", unit),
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
    need(report["schema"] == "r54.logical-not.independent-reference-binding.actual.v1"
         and report["status"] == "PASS_INDEPENDENT_REFERENCE_BINDING_ONLY"
         and report["output_files"] == 100 and report["source_files"] == 92
         and report["Python_AST_files"] == 71 and report["source_identity_changes"] == 6
         and report["other_complete_source_files_unchanged"] == 86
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
    parser.add_argument("--output", type=Path, required=True)
    arguments = parser.parse_args(argv[5:])
    need(arguments.output == binding_path.parent, "exact actual binding output root")
    expected, state = factory.derive(arguments, arguments.output)
    need(set(expected) == set(report["files"]) and len(expected) == 100,
         "complete current original100-product replay")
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
        "all100_outputs": product_rows, "all_complete_environment_inputs": initial,
        "all_complete_source_inverses_replayed": True,
        "fixed_original_cases": 731, "fixed_additional_cases": 244,
        "source_identity_changes": 6, "historical_H_qualification_inherited": False}


def validate_reference_arguments(role, ready, rows, raw, destination):
    index, count, folder = (0, 731, "rankn_logical_not_v2") if role == "original731" else (1, 244, "r54_logical_not_smallint_v1")
    request, launch = ready["roles"][index], parse(raw)
    entry_name = "reference-inputs/repository/tests/" + folder + "/supervise_reference.py"
    entry = rows[entry_name]
    command = [request["python"]["path"], "-I", "-S", "-B", entry["path"],
               "--python", request["python"]["path"], "--wheel", request["wheel"]["path"],
               "--pip-install", request["pip_install"]["path"], "--output", request["output"],
               "--process-output", request["process_output"], "--timeout", "600"]
    need(request["ready"] is True and request["role"] == role and request["cases"] == request["calls"] == count
         and request["entry"] == entry
         and launch["schema"] == "heptatorch.logical-not.independent-reference-execution.v1"
         and launch["role"] == role and [launch["command"], *launch["args"]] == command
         and launch["stdin"] == "" and launch["cwd"] == str(destination)
         and launch["output"] == request["output"] and launch["process_output"] == request["process_output"]
         and launch["environment"] == {k: request[k] for k in ("python", "wheel", "pip_install")}
         and launch["entry"] == entry and launch["cases"] == launch["calls"] == count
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
    repository = Path(source_rows["repository/tests/rankn_logical_not_v2/run.py"]["path"]).parents[2]
    folder = "rankn_logical_not_v2" if role == "original731" else "r54_logical_not_smallint_v1"
    count = 731 if role == "original731" else 244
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
         and process["cases"] == process["calls"] == count
         and process["cap_bytes"] == 12582912 and process["free_floor_bytes"] == 402653184
         and process["memory_floor_bytes"] == 2147483648 and process["native_executed"] is False
         and preflight["reference_cases"] == preflight["reference_calls"] == count
         and preflight["sampling"] is False and preflight["cap_bytes"] == 12582912
         and preflight["free_floor_bytes"] == 402653184 and preflight["memory_floor_bytes"] == 2147483648,
         "whole original numerical supervisor, both complete populations and every resource guard")
    producer = repository / "tests" / folder
    expected_argv = [launch["command"], "-I", "-S", "-B", str(producer / "collect_reference.py"),
                     "--python", launch["command"], "--output", str(directory), "--timeout", "600"]
    need(process["argv"] == expected_argv and report["interpreter"] == launch["command"],
         "actual original supervisor invokes the same complete current collector and interpreter")
    for name in ("stdout", "stderr"):
        raw, row = read(process_root / name)
        need(identity(raw) == process[name], "complete original supervisor stream bytes")
        if name == "stderr":
            need(not raw, "original reference supervisor has empty stderr")
    for path, expected in preflight["source_inputs"].items():
        read(Path(path), (expected["bytes"], expected["sha256"]))
    samples_name = "ORIGINAL731_FIXED_INPUT.json" if role == "original731" else "ADDITIONAL244_PROJECTED_INPUT.json"
    samples_row = source_rows[samples_name]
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
             and actual_report["cases"] == actual_report["calls"] == actual_report["success_calls"] == count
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
        environment_path = producer / "environment.py"
        environment = load_pinned_module(read(environment_path)[0], environment_path, "_complete_environment_" + role)
        declared_raw, _ = read(producer / "REFERENCE_ENVIRONMENT.json")
        need(identity(declared_raw) == environment.EXPECTED_FILE
             and parse(declared_raw) == environment.EXPECTED, "exact derived environment declaration")
        proof = report["genuine_environment_inputs"]
        need(proof["status"] == "PASS_FIXED_ENVIRONMENT_INPUTS_BEFORE_AFTER"
             and proof["inputs"] == environment.EXPECTED
             and proof["complete_full_before_after_equal"] is True
             and proof["previous_numerical_qualification_inherited"] is False,
             "real collector independently checked the entire new environment before and after")
        installation_module = load_pinned_module(read(producer / "installation.py")[0],
            producer / "installation.py", "_original_installation_physical_" + role)
        for key in ("python", "wheel", "pip_install"):
            row, unused = installation_module.stable(Path(environment.EXPECTED[key]["path"]))
            need(row == proof["physical"][key], "all actual physical environment identities remain unchanged")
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
        "schema": "heptatorch.logical-not.complete-independent-reference-readback.v1",
        "role": role, "actual_reference_report": report_row,
        "actual_supervisor_report": process_row, "preflight": preflight_row,
        "original_cases": count, "original_calls": count, "original_error_calls": 0,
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



NATIVE_FACTORY_PIN = (23795, '9afaf3938ecefbd20c8f608c21cc34216e9ff1c4ea096ed1d2d4bc02f4e7d2e2')
NATIVE_CONTROLS = {'CI_CLASSIFICATION1799_AUTHORITY.py': (23327, '2a3c7908d5acb39eeb8cdd0e98e9e3ee625ca111bb3f76c7d0fde2e4f207ecd8'), 'CI_CLASSIFICATION1799_PROVENANCE.py': (17120, '52b7d0687a4f2b770d7ebaab57b5a8f54aefd12f3bfe09139543a68e69acc80d'), 'CI_ADMISSION.py': (34307, '350e251a7856b08263b61aac5f04041e13a06dae4ee6ee518976f3ce448c76f0'), 'CURRENT_NATIVE_AUTHORITY.py': (15940, '193e934146d775727adead00866503d836ff595768c609a56dd79811f035e168'), 'CLASSIFICATION_COMPLETE22_BODIES.json': (31608, '6fa3b835426f7b576e10d499b090329dde7a81bfcacd3e5cfe351bf1e8673ca3'), 'CLASSIFICATION_CHECKPOINT_WHOLE_RELATIONS.json': (62730, 'd23b61204171b92b6d9f8684c0616cb85a8089942a9f9c734202ebffe53f1cde'), 'BOUNDED_CLASSIFICATION_INVENTORIES.py': (13793, 'cc3ece535f95df61c245cc14f851ad0261681c322f7c9bd339b4224b5d1139da')}


def complete_numerical_outputs(directory, request, bind):
    need(directory.is_absolute() and directory.resolve(strict=True) == directory,
         "complete fresh numerical output tree")
    raw = bind(directory / "REPORT.json")
    report = parse(raw)
    need(report["schema"] == "heptatorch.r54.smallint-classify.complete-native.v1"
         and report["status"] == "PASS_ORIGINAL731_AND_ADDITIONAL1068_NATIVE_ACTUAL_TORCH"
         and report["cases"] == 1799 and report["calls"] == 5397
         and report["actual_torch_comparison"] is True and report["native_executed"] is True
         and report["source_changed_during_run"] is False
         and report["full_pytorch_rewrite_complete"] is False,
         "all1799 genuine native cases and5397 calls and actual Torch comparisons")
    need(report["reference_endpoints"] == {k: request[k] for k in ("legacy_reference", "added_reference")}
         and report["cold"]["native"] == {k: request["cold"]["native"][k] for k in ("bytes", "sha256")}
         and report["cold"]["actual_supervised_original65"] == request["cold"]["supervised_report"]
         and report["cold"]["complete_cold_build_bound"] is True
         and report["original_invocation"]["main_code_object_identical"] is True
         and report["original_invocation"]["all_other_globals_identical"] is True,
         "this complete CI source/build/image and the unchanged full original731 main")
    reports = {}
    for key, name, count in (("legacy", "original731", 731), ("additional", "additional1068", 1068)):
        row = report[key]
        need(row["path"] == str(directory / name / "report.json"), "whole individual numerical report path")
        result = parse(bind(Path(row["path"]), (row["bytes"], row["sha256"])))
        need(result["cases"] == count and result["calls"] == 3 * count and result["error_calls"] == 0,
             "entire actual original numerical role population")
        reports[key] = result
    legacy, added = reports["legacy"], reports["additional"]
    need(legacy["status"] == "PASS_NATIVE_ACTUAL_TORCH_TYPED_CLASSIFY"
         and legacy["success_calls"] == 2193 and legacy["gradient_input_cases"] == 93
         and legacy["inline_gradient_leaves"] == 36 and legacy["output_first_unary_calls"] == 9
         and legacy["protocol_refusals"] == 36 and legacy["inherited_gradient_domain_refusals"] == 30
         and legacy["allocation_refusals"] == 21,
         "all original numerical, gradient, protocol and24MiB allocation controls")
    need(added["status"] == "PASS_COMPLETE_ADDITIVE_NATIVE_ACTUAL_TORCH_COMPARISON"
         and added["success_calls"] == 3204 and added["protocol_refusals"] == 144
         and [row["dtype"] for row in added["protocol"]] == [9, 10, 11, 12]
         and all(row["protocol_refusals"] == 36 and row["request_local_successes"] == 1
                 and row["inherited_gradient_domain_refusals"] == 0
                 and row["inherited_60018_and_60022_executed"] is False for row in added["protocol"])
         and len(added["allocation"]["failures"]) == 12
         and len(added["allocation"]["recoveries"]) == 4
         and added["allocation"]["smaller_recovery_calls"] == 12
         and added["native_executed"] is True and added["actual_torch_comparison"] is True,
         "all1068 integer cases/3204 calls,144 refusals and12 allocation refusals/four recoveries")
    need(set(report["complete_additive_control_relations"]) ==
         {"additive_integer_protocol", "additive_allocation_failures"}
         and all(row["complete_inverse"] is True for row in report["complete_additive_control_relations"].values()),
         "both complete original additive control inverses retained")
    rows, byte_count, allocated = {}, 0, 0
    for path in sorted(directory.rglob("*")):
        st = path.lstat()
        need(not path.is_symlink() and (stat.S_ISDIR(st.st_mode) or stat.S_ISREG(st.st_mode)),
             "entire actual numerical output has only ordinary paths")
        if not path.is_file():
            continue
        need(st.st_nlink == 1 and len(rows) < 50000, "bounded complete single-link numerical outputs")
        byte_count += st.st_size
        allocated += st.st_blocks * 512
        need(byte_count <= 200 << 20 and allocated <= 200 << 20,
             "unchanged original200MiB numerical output cap")
        raw_file = bind(path)
        rows[path.relative_to(directory).as_posix()] = {"path": str(path), **identity(raw_file),
                                                       "version": list(version(path.lstat()))}
    need(rows and "REPORT.json" in rows, "complete current numerical output inventory")
    return report, {
        "schema": "heptatorch.classification1799.ci-classification1799.complete-output-readback.v1",
        "root": str(directory), "files": rows, "bytes": byte_count, "allocated_bytes": allocated,
        "all1799_cases_and5397_calls": True, "all_original_gradient_and_negative_populations": True,
        "entire_original24MiB_allocation_control_retained": True,
        "complete_outputs_fully_read": True, "full_pytorch_rewrite_complete": False,
    }


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    for name in ("repo", "controls", "reference-report", "native-report", "machine-report", "output"):
        parser.add_argument("--" + name, type=Path, required=True)
    for name in ("head", "run-id", "attempt", "unit", "reference-sha256"):
        parser.add_argument("--" + name, required=True)
    parser.add_argument("--reference-bytes", type=int, required=True)
    args = parser.parse_args(argv)
    need(sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode
         and not sys.flags.optimize, "isolated assertion-enabled actual classification1799 driver")
    need(re.fullmatch("[0-9a-f]{40}", args.head)
         and re.fullmatch("[1-9][0-9]*", args.run_id) and re.fullmatch("[1-9][0-9]*", args.attempt)
         and args.unit == "heptatorch-classification1799-" + args.run_id + "-" + args.attempt,
         "explicit current checkout/run/attempt and unique native service")
    repo, controls, output = map(plain_path, (args.repo, args.controls, args.output))
    native_report, machine_report = map(plain_path, (args.native_report, args.machine_report))
    need(repo.resolve(strict=True) == repo and controls.resolve(strict=True) == controls
         and repo in controls.parents and output.parent.resolve(strict=True) == output.parent
         and not output.exists() and repo not in output.parents and output not in repo.parents,
         "one fresh native stage outside every immutable source")
    need(output.name == "classification1799" and output.parent == native_report.parent.parent.parent
         == machine_report.parent.parent.parent, "same live original65/machine stage family")
    output.mkdir(mode=0o700, exist_ok=False)
    report = {
        "schema": "heptatorch.classification1799.independent-classification1799-stage.v1", "status": "FAIL",
        "head": args.head, "run_id": args.run_id, "attempt": args.attempt,
        "actual_argv": list(sys.orig_argv), "input_files": [], "actual_native_execution": False,
        "historical_H_qualification_inherited": False, "full_SOURCE_admission": None,
        "full_3043_qualification": None, "full_pytorch_rewrite_complete": False,
    }
    save(output / "START.json", dict(report))
    watched = {}
    def bind(path, expected=None):
        raw, row = read(path, expected)
        prior = watched.get(row["path"])
        need(prior is None or prior == row, "all complete current stage input versions are stable")
        watched[row["path"]] = row
        try:
            relative = plain_path(path).relative_to(repo).as_posix()
        except ValueError:
            relative = None
        if relative is not None:
            committed = subprocess.check_output(
                ["/usr/bin/git", "--no-replace-objects", "-C", str(repo),
                 "cat-file", "blob", args.head + ":" + relative],
                timeout=10, env={"PATH": "/usr/bin:/bin", "LC_ALL": "C"})
            need(committed == raw, "entire native controller equals the exact checkout blob")
        return raw
    started, failure = time.monotonic(), None
    inventory_tools = None
    try:
        bind(Path(__file__).resolve(strict=True))
        actual_head = subprocess.check_output(
            ["/usr/bin/git", "-C", str(repo), "rev-parse", "HEAD"],
            timeout=10, env={"PATH": "/usr/bin:/bin", "LC_ALL": "C"}).decode().strip()
        need(actual_head == args.head, "same actual classification1799 checkout")
        limits = observe_limits(args.unit, 19)
        report["limits"] = limits
        save(output / "OBSERVED_LIMITS.json", limits)
        factory_path = controls / "BIND_CI_CLASSIFICATION1799.py"
        factory_raw = bind(factory_path, NATIVE_FACTORY_PIN)
        for name, wanted in NATIVE_CONTROLS.items():
            bind(controls / name, wanted)
        inventory_path = controls / "BOUNDED_CLASSIFICATION_INVENTORIES.py"
        inventory_tools = load_pinned_module(bind(inventory_path, NATIVE_CONTROLS[inventory_path.name]),
            inventory_path, "_classification1799_complete_inventory_shards")
        factory = load_pinned_module(factory_raw, factory_path, "_classification1799_exact_current_factory")
        bind(args.reference_report, (args.reference_bytes, args.reference_sha256))
        fact = factory.materialize(args, output / "ready")
        for row in fact["all_inputs"]:
            raw = bind(Path(row["path"]), (row["bytes"], row["sha256"]))
            need(list(factory.identity(Path(row["path"]).lstat())) == fact["all_input_versions"][row["path"]],
                 "all complete factory input versions survive materialization")
        for row in fact["files"].values():
            bind(Path(row["path"]), (row["bytes"], row["sha256"]))
        report["preparation"] = {
            "path": str(output / "COMPLETE_PREPARATION.json"),
            **save(output / "COMPLETE_PREPARATION.json", fact)}
        compare = output / "ready/comparison"
        runtime = load_pinned_module(bind(compare / "runtime_support.py"),
                                     compare / "runtime_support.py", "_classification1799_preflight_runtime")
        repository, strict, cases, scopes, original_manifest = runtime.load()
        runtime.producer_inputs(strict)
        cold = load_pinned_module(bind(compare / "current_build.py"),
                                  compare / "current_build.py", "_classification1799_preflight_cold")
        request_raw = bind(output / "ready/NATIVE_REQUEST.json")
        request = parse(request_raw)
        binder = cold.prepare(repository, compare, request["cold"], strict)
        bound = binder.bind(Path(request["cold"]["build_report"]["path"]),
                            Path(request["cold"]["native"]["path"]), binder.SOURCE_SHA256,
                            Path(request["cold"]["candidate"]) / "source82/tools/current_runtime/source/runtime.hepta")
        need(len(cases.legacy) == 731 and len(cases.added) == 1068
             and sum(len(r["actions"]) for r in cases.legacy) == 2193
             and sum(len(r["actions"]) for r in cases.added) == 3204
             and cases.ACTIONS == {1: "isnan", 2: "isinf", 3: "isfinite"}
             and (json.dumps(cases.plan, sort_keys=True, indent=2, allow_nan=False) + "\n").encode()
             == bind(compare / "FIXED_PLAN.json")
             and bound["complete_cold_build_bound"] is True,
             "entire new physical source and original1799 source-only preflight")
        report["complete_original_generic_preflight"] = {
            "path": str(output / "COMPLETE_ORIGINAL_GENERIC_PREFLIGHT.json"),
            **save(output / "COMPLETE_ORIGINAL_GENERIC_PREFLIGHT.json", bound)}
        producer = parse(bind(compare / "PRODUCER_BINDING.json"))
        producer_report = producer["report"]
        prepared = parse(bind(Path(producer_report["path"]),
                              (producer_report["bytes"], producer_report["sha256"])))
        ready_row = prepared["files"]["READY.json"]
        ready = parse(bind(Path(ready_row["path"]), (ready_row["bytes"], ready_row["sha256"])))
        need(ready["schema"] == "heptatorch.r54.smallint-classify.reference-requests.v1"
             and len(ready["roles"]) == 2
             and [(r["role"], r["cases"], r["calls"], r["ready"]) for r in ready["roles"]]
                 == [("original731", 731, 2193, True), ("additional1068", 1068, 3204, True)]
             and ready["roles"][0]["python"] == ready["roles"][1]["python"],
             "same genuine live reference interpreter and all original role populations")
        python = ready["roles"][0]["python"]
        bind(Path(python["path"]), (python["bytes"], python["sha256"]))
        command = [python["path"], "-I", "-S", "-B", str(compare / "native_compare.py"),
                   "--request", str(output / "ready/NATIVE_REQUEST.json")]
        execution = {
            "schema": "heptatorch.classification1799.ci-classification1799.actual-execution.v1",
            "command": command[0], "args": command[1:], "cwd": str(compare), "stdin": "",
            "python": python, "original_aggregate_runtime_seconds": 1200,
            "original_aggregate_memory_bytes": 4294967296, "nice": 19, "CPUQuota": None,
            "original_per_frame_seconds": 120, "original_allocation_test_bytes": 25165824,
            "original_cases": 731, "additional_cases": 1068, "total_cases": 1799,
            "original_calls": 2193, "additional_calls": 3204, "total_calls": 5397,
            "native_request": {"path": str(output / "ready/NATIVE_REQUEST.json"), **identity(request_raw)},
            "native_qualification": None,
        }
        save(output / "EXECUTION_ARGS.json", execution)
        report["execution"] = execution
        with (output / "EMPTY_STDIN").open("xb") as f:
            f.flush()
            os.fsync(f.fileno())
        del runtime, cold, binder, scopes, cases
        import gc
        gc.collect()
        code, stdout, stderr, process = child(command, compare, output, limits["cgroup"],
            output / "EMPTY_STDIN", (0, hashlib.sha256(b"").hexdigest()))
        report["process"] = process
        report["actual_native_execution"] = True
        need(code == 0 and not stderr and process["stdin_consumed_complete"]
             and process["stdin_complete_bytes_unchanged"],
             "complete original1799 native aggregate succeeded with both EOFs")
        native_result, inventory = complete_numerical_outputs(Path(request["output"]), request, bind)
        summary = parse(stdout.splitlines()[-1])
        need(summary == {k: native_result[k] for k in ("status", "cases", "calls")},
             "whole terminal original1799 stdout agrees with its entire actual result")
        report["native_result"] = {
            "path": str(Path(request["output"]) / "REPORT.json"),
            **identity(bind(Path(request["output"]) / "REPORT.json"))}
        inventory = dict(inventory,
            schema="heptatorch.classification1799.ci-classification1799.complete-output-readback.v2",
            files=inventory_tools.write_collection(output, "complete-numerical-files", inventory["files"]))
        report["complete_output_readback"] = {
            "path": str(output / "COMPLETE_NUMERICAL_OUTPUTS.json"),
            **save(output / "COMPLETE_NUMERICAL_OUTPUTS.json", inventory)}
        for path, row in list(watched.items()):
            bind(Path(path), (row["bytes"], row["sha256"]))
        for row in fact["all_inputs"]:
            factory.read(Path(row["path"]), row)
            need(list(factory.identity(Path(row["path"]).lstat())) == fact["all_input_versions"][row["path"]],
                 "all source, actual reference, environment and machine inputs remain physically unchanged")
        need("torch" not in sys.modules, "the native supervising driver never imports Torch")
        report.update(
            status="PASS_ORIGINAL731_ADDITIONAL1068_GENUINE_CI_NATIVE_TORCH_COMPARISON",
            cases=1799, calls=5397, error_calls=0, all_complete_inputs_unchanged=True,
            all_original_numerical_and_negative_populations=True,
            original24MiB_resource_test_preserved=True, original120second_frame_timeout_preserved=True,
            original1200second_aggregate_and4GiB_preserved=True,
            complete_original_numerical_functions_unchanged=True,
            complete_original_source_interface_relations_replayed=True)
    except BaseException:
        failure = traceback.format_exc()
        report["error"] = failure
    try:
        if inventory_tools is None:
            report["input_files"] = list(watched.values())
        else:
            report["input_files"] = inventory_tools.write_collection(
                output, "complete-input-files", list(watched.values()))
            report["inventory_format"] = "complete-bounded-shards-v1"
            if report["status"] == "PASS_ORIGINAL731_ADDITIONAL1068_GENUINE_CI_NATIVE_TORCH_COMPARISON":
                report["complete_inventory_readback"] = inventory_tools.verify_stage(output, report, inventory)
    except BaseException:
        failure = (failure or "") + traceback.format_exc()
        report.update(status="FAIL", error=failure, input_files=None,
                      incomplete_inventory_directory=str(output / "complete-input-files"),
                      original_input_record_count=len(watched))
    report["elapsed_seconds"] = time.monotonic() - started
    row = save(output / "REPORT.json", report)
    print(json.dumps({"status": report["status"], "report": {"path": str(output / "REPORT.json"), **row},
                      "cases": report.get("cases", 0), "calls": report.get("calls", 0),
                      "actual_native_execution": report["actual_native_execution"]}, sort_keys=True), flush=True)
    if failure:
        print(failure, file=sys.stderr)
    return 1 if failure else 0


if __name__ == "__main__":
    raise SystemExit(main())
