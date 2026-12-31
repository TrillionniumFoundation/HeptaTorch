#!/usr/bin/env python3
"""Run the genuine fixed11-wheel environment under independent CI supervision."""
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
BINDING_FACTORY_PIN = (37210, "30e4e6e7b97f2a39932e06d5a51e8f98ccf8543e517254fd0c31ff65b260b2d3")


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
    need(re.fullmatch(r"heptatorch-reference-(?:environment|python)-[0-9]+-[0-9]+", unit),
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


def replay_binding(factory_path, binding_path, bind):
    raw = bind(factory_path, BINDING_FACTORY_PIN)
    module_name = "_pinned_independent_environment_factory"
    spec = importlib.util.spec_from_file_location(module_name, factory_path)
    need(spec is not None and spec.loader is not None, "fixed factory module loader")
    module = importlib.util.module_from_spec(spec)
    sys.modules[module_name] = module
    exec(compile(raw, str(factory_path), "exec", dont_inherit=True), module.__dict__)
    actual = parse(bind(binding_path))
    need(actual["schema"] == "r54.logical-not.independent-linux-environment-binding.actual.v1"
         and actual["status"] == "PASS_PURE_INDEPENDENT_LINUX_ENVIRONMENT_BINDING_ONLY"
         and actual["output_files"] == 8 and actual["metadata_negatives"] == 15
         and actual["all_whole_forward_inverse_relations"] is True
         and actual["installer_execution_requires_this_actual_PASS"] is True
         and actual["new_environment_run"] is None
         and actual["Torch_executed"] is False and actual["native_executed"] is False
         and actual["H_environment_qualification_inherited"] is False,
         "actual independent pure preparation with all original gates")
    argv = actual["actual_argv"]
    need(type(argv) is list and len(argv) > 5
         and argv[1:5] == ["-I", "-S", "-B", str(factory_path)],
         "complete actual factory invocation")
    parser = argparse.ArgumentParser(allow_abbrev=False)
    for name in module.ORIGINAL:
        parser.add_argument("--" + name.replace("_", "-"), type=Path, required=True)
    for name in ("observation", "source-bank", "namespace"):
        parser.add_argument("--" + name + "-report", type=Path, required=True)
        parser.add_argument("--" + name + "-bytes", type=int, required=True)
        parser.add_argument("--" + name + "-sha256", required=True)
    parser.add_argument("--environment-output", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    options = parser.parse_args(argv[5:])
    prepared = binding_path.parent
    need(options.output == prepared, "actual prepared root and report agree")
    module.WATCH.clear()
    originals = {name: module.take(getattr(options, name), pin)
                 for name, pin in module.ORIGINAL.items()}
    module.take(factory_path)
    derived = module.derive(options, originals, prepared)
    names = {"ENVIRONMENT_CONTROLLER.py", "STDLIB_ONLY_SMOKE.py", "FIXED.json",
             "REQUEST.json", "EXECUTION_ARGS.json", "COMPLETE_CONTROLLER_INVERSE.json",
             "COMPLETE_SMOKE_INVERSE.json", "PREPARATION_RELATION.json"}
    need(set(derived) == set(actual["files"]) == names,
         "all eight complete actual products and fresh derivation")
    rows = {}
    for name in sorted(names):
        row = actual["files"][name]
        path = prepared / name
        need(set(row) == {"path", "bytes", "sha256"} and row["path"] == str(path),
             "closed exact prepared output row")
        current = bind(path, (row["bytes"], row["sha256"]))
        need(current == derived[name], "full independent factory replay: " + name)
        rows[name] = row
    first = {row["path"]: row for row in actual["complete_initial_inputs"]}
    final = {row["path"]: row for row in actual["complete_final_inputs"]}
    need(len(first) == len(actual["complete_initial_inputs"])
         and len(final) == len(actual["complete_final_inputs"])
         and first == final == module.WATCH,
         "all physical initial and final inputs equal the fresh full derivation")
    for path, row in sorted(first.items()):
        current = bind(Path(path), (row["bytes"], row["sha256"]))
        _, physical = module.raw_read(path, (row["bytes"], row["sha256"]))
        need(physical == row["physical"], "nine original physical input fields retained")
    arguments = parse(derived["EXECUTION_ARGS.json"])
    request = parse(derived["REQUEST.json"])
    fixed = parse(derived["FIXED.json"])
    need(set(arguments) == {"schema", "command", "args", "stdin_file", "stdin", "cwd",
         "timeout_seconds", "memory_bytes", "nice", "cpu_quota_policy", "output",
         "actual_run", "reference_qualification", "native_qualification"},
         "closed real environment execution arguments")
    need(arguments["schema"] == "r54.logical-not.independent-linux-environment-execution.v1"
         and arguments["command"] == fixed["source_python"]["path"]
         and arguments["args"] == ["-I", "-S", "-B", "-c", derived["ENVIRONMENT_CONTROLLER.py"].decode("utf-8")]
         and arguments["stdin"] == derived["REQUEST.json"].decode("utf-8")
         and arguments["stdin_file"] == rows["REQUEST.json"]["path"]
         and request["program"].encode("utf-8") == derived["ENVIRONMENT_CONTROLLER.py"]
         and request["controller"] == identity(derived["ENVIRONMENT_CONTROLLER.py"])
         and request["fixed"] == fixed,
         "actual complete controller, request stdin and interpreter are bound together")
    environment = plain_path(arguments["output"])
    need(str(environment) == fixed["output"] and not environment.exists()
         and environment.parent.is_dir() and arguments["cwd"] == str(environment.parent)
         and arguments["timeout_seconds"] == 610
         and arguments["memory_bytes"] == MEMORY_MAX and arguments["nice"] == 19
         and arguments["cpu_quota_policy"] == "omit quota option"
         and all(arguments[name] is None for name in
                 ("actual_run", "reference_qualification", "native_qualification")),
         "fresh independent environment with original execution budget")
    need(fixed["limits"]["alarm_seconds"] == 600
         and fixed["limits"]["outer_seconds"] == 610
         and fixed["limits"]["memory_bytes"] == MEMORY_MAX
         and fixed["limits"]["cpu_seconds"] == 300
         and len(fixed["wheels"]) == 11, "original fixed11 population and resource limits")
    bind(Path(arguments["command"]), (fixed["source_python"]["bytes"], fixed["source_python"]["sha256"]))
    return arguments, fixed, rows, {"complete_factory_replay_equal": True,
        "actual_binding_report": {"path": str(binding_path), **identity(bind(binding_path))},
        "all_original_input_rows": list(first.values()), "prepared_files": rows,
        "original_fixed_wheels": 11, "reference_qualification": None, "native_qualification": None}


def verify_environment_result(arguments, fixed, stdout, bind):
    environment = plain_path(arguments["output"])
    result_raw = bind(environment / "REPORT.json")
    result = parse(result_raw)
    terminal = parse(stdout)
    need(terminal["status"] == result["status"]
         and terminal["report"] == {"path": str(environment / "REPORT.json"), **identity(result_raw)}
         and result["schema"] == "r54.logical-not.independent-linux-reference-environment.actual.v1"
         and result["status"] == "PASS_COMPLETE_FIXED_REFERENCE_ENVIRONMENT_PREPARATION_ONLY",
         "complete actual environment result and terminal agree")
    need(result["original_wheels"] == 11 and result["installed_distributions"] == 12
         and result["complete_immutable_Torch_members"] == 12567
         and result["complete_immutable_Torch_bytes"] == 751277549
         and result["complete_installed_RECORDs_verified"] == 11
         and result["original_stdlib_modules"] == 37
         and result["original_installed_mode_expression"] == "original_zip_mode & ~0o022"
         and result["original_runtime_entirely_copied_and_unchanged"] is True
         and result["full_wheel_CRC_SHA_and_member_census"] is True
         and result["fresh_actual_official_HTTPS_pip_install"] is True
         and result["original_classify_installation_checks_unchanged"] is True
         and result["independent_linux_prefix_observation_verified"] is True
         and result["independent_source_bank_verified"] is True
         and result["H_environment_qualification_inherited"] is False
         and result["resources"] == fixed["limits"]
         and result["observed_python_version"] == fixed["observed_python_version"]
         and result["observed_pip_version"] == fixed["pip_version"],
         "all complete installation populations, immutable modes and original limits retained")
    need(result["source_python"] == fixed["source_python"]
         and result["subsequent_actual_reference_required"] is True
         and result["actual_reference_qualification"] is None
         and result["native_qualification"] is None
         and result["Torch_imported"] is False
         and result["Torch_operations_executed"] == 0
         and result["Hepta_native_executed"] is False,
         "environment preparation is not a reference or native result")
    for name in ("python", "wheel", "pip_report", "stdlib_report"):
        row = result[name]
        need(type(row) is dict and set(row) >= {"path", "bytes", "sha256"}, "complete environment artifact")
        bind(Path(row["path"]), (row["bytes"], row["sha256"]))
        if name in terminal:
            need(terminal[name] == row, "terminal artifact equals full result: " + name)
    need(len(result["actual_child_processes"]) == len(result["declared_children"]) == 2,
         "exactly the actual pip and original37 standard-library children")
    for row in result["actual_child_processes"]:
        record = parse(bind(Path(row["path"]), (row["bytes"], row["sha256"])))
        need(record["exit_code"] == 0 and record["failure"] is None
             and record["child_wait_complete"] is True and record["stderr"]["bytes"] == 0,
             "complete original child success")
        for name in ("stdout", "stderr"):
            stream = record[name]
            bind(Path(stream["path"]), (stream["bytes"], stream["sha256"]))
    proof = result["complete_proof"]
    need(proof["encoding"] == "zlib" and proof["complete_roundtrip"] is True
         and 0 <= proof["bytes"] <= 16777216
         and 0 <= proof["decoded"]["bytes"] <= 268435456,
         "bounded complete environment proof")
    compressed = bind(Path(proof["path"]), (proof["bytes"], proof["sha256"]))
    decoder = zlib.decompressobj()
    utf8 = codecs.getincrementaldecoder("utf-8")("strict")
    digest, count = hashlib.sha256(), 0
    for offset in range(0, len(compressed), 65536):
        pending = compressed[offset:offset + 65536]
        while pending:
            output = decoder.decompress(pending, 1048576)
            count += len(output)
            need(count <= proof["decoded"]["bytes"], "bounded whole proof expansion")
            digest.update(output)
            utf8.decode(output, final=False)
            pending = decoder.unconsumed_tail
            need(not decoder.unused_data, "no trailing compressed proof member")
    tail = decoder.flush()
    count += len(tail)
    digest.update(tail)
    utf8.decode(tail, final=True)
    need(decoder.eof and not decoder.unconsumed_tail and not decoder.unused_data
         and count == proof["decoded"]["bytes"]
         and digest.hexdigest() == proof["decoded"]["sha256"],
         "complete single zlib stream, Adler32, UTF-8, decoded bytes and SHA256")
    return result, {"path": proof["path"], "compressed": identity(compressed),
                    "decoded": dict(proof["decoded"]), "complete_single_stream": True,
                    "complete_UTF8": True, "whole_decoded_SHA256": True,
                    "JSON_numeric_values_reserialized": False}


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument("--unit", required=True)
    parser.add_argument("--repo", type=Path, required=True)
    parser.add_argument("--head", required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--binding-factory", type=Path, required=True)
    parser.add_argument("--binding-report", type=Path, required=True)
    parser.add_argument("--binding-report-bytes", type=int, required=True)
    parser.add_argument("--binding-report-sha256", required=True)
    args = parser.parse_args(argv)
    need(sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode
         and not sys.flags.optimize, "isolated assertion-enabled standard-library execution required")
    root, output = plain_path(args.repo), plain_path(args.output)
    factory, binding = plain_path(args.binding_factory), plain_path(args.binding_report)
    need(re.fullmatch(r"[0-9a-f]{40}", args.head), "fixed checkout commit required")
    need(args.binding_report_bytes > 0 and re.fullmatch(r"[0-9a-f]{64}", args.binding_report_sha256),
         "whole genuine preparation report identity required")
    need(not output.exists() and root != output and root not in output.parents and output not in root.parents
         and output != binding.parent and output not in binding.parents
         and binding.parent not in output.parents and output.parent.is_dir(),
         "fresh CI evidence output separate from repository and prepared environment")
    output.mkdir(mode=0o700, exist_ok=False)
    report = {"schema": "heptatorch.current110.independent-ci-stage.v1", "status": "FAIL",
              "stage": "environment", "head": args.head, "input_files": [],
              "H_original_job_completed": False, "runtime_qualified": False,
              "full_pytorch_rewrite_complete": False,
              "reference_qualification": None, "native_qualification": None}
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
        need(re.fullmatch(r"heptatorch-reference-environment-[0-9]+-[0-9]+", args.unit),
             "environment stage has its explicit service identity")
        report["limits"] = observe_limits(args.unit, 19)
        save(output / "OBSERVED_LIMITS.json", report["limits"])
        report["python"] = {"executable": sys.executable, "version": sys.version,
                            "platform": platform.platform(), "machine": platform.machine(),
                            "image": read(Path(sys.executable).resolve())[1]}
        bind(binding, (args.binding_report_bytes, args.binding_report_sha256))
        arguments, fixed, rows, relation = replay_binding(factory, binding, bind)
        report["preparation"] = relation
        save(output / "COMPLETE_PREPARATION_REPLAY.json", relation)
        environment = plain_path(arguments["output"])
        need(environment != output and environment not in output.parents and output not in environment.parents
             and environment != root and environment not in root.parents and root not in environment.parents,
             "fresh environment and stage evidence are separate from all committed sources")
        request_row = rows["REQUEST.json"]
        command = [arguments["command"], *arguments["args"]]
        code, stdout, stderr, process = child(
            command, plain_path(arguments["cwd"]), output, report["limits"]["cgroup"],
            plain_path(arguments["stdin_file"]), (request_row["bytes"], request_row["sha256"]))
        report["process"] = process
        need(code == 0 and not stderr, "CI environment child failed; complete streams retained")
        need(process["stdin_consumed_complete"] and process["stdin_complete_bytes_unchanged"],
             "genuine complete request consumed with unchanged source bytes and version")
        result, proof = verify_environment_result(arguments, fixed, stdout, bind)
        report["environment_result"] = result
        report["complete_environment_proof_readback"] = proof
        for path, before, row in watched:
            after, current = read(path, (row["bytes"], row["sha256"]))
            need(after == before and current["version"] == row["version"], "CI input changed after execution")
        report["all_watched_inputs_unchanged"] = True
        report["status"] = "PASS_INDEPENDENT_REFERENCE_ENVIRONMENT_ONLY"
        cgroup = Path("/sys/fs/cgroup").joinpath(*PurePosixPath(report["limits"]["cgroup"]).parts[1:])
        report["memory_events_after"] = (cgroup / "memory.events").read_text()
    except BaseException:
        failure = traceback.format_exc()
        report["status"] = "FAIL"
        report["error"] = failure
    report_pin = save(output / "REPORT.json", report)
    print(json.dumps({"status": report["status"], "stage": "environment", "report": report_pin,
                      "runtime_qualified": False, "full_pytorch_rewrite_complete": False,
                      "reference_qualification": None, "native_qualification": None}, sort_keys=True))
    if failure:
        print(failure, file=sys.stderr)
    return 1 if failure else 0


if __name__ == "__main__":
    raise SystemExit(main())
