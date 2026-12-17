#!/usr/bin/env python3
"""Supervise complete private reference processes and preserve their original streams."""
import argparse
import fcntl
import hashlib
import importlib.util
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
SUPERVISOR_SHA = "36e3432deac48085ba0586c85547cee8432d1533c5915238db2439b43dbca523"
FAMILIES = {"all": "rankn_i64_reduce", "dim": "rankn_i64_dim_reduce", "multi": "rankn_i64_multi_reduce"}


def fact(path):
    path = Path(path)
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for part in iter(lambda: stream.read(1 << 20), b""):
            digest.update(part)
    return dict(bytes=path.stat().st_size, sha256=digest.hexdigest())


def module(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    value = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(value)
    return value


def need(ok, why):
    if not ok:
        raise AssertionError(why)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--family", choices=("int32", "all", "dim", "multi"), default="int32")
    for name in ("python", "output", "lock"):
        parser.add_argument("--" + name, type=Path, required=True)
    args = parser.parse_args()
    python = args.python.resolve(strict=True)
    output = args.output.resolve()
    need(not output.exists(), "fresh actual reference output")
    lock = args.lock.resolve()
    capture = output.with_name(output.name + "-capture")
    capture.mkdir(parents=True, exist_ok=False)
    path = ROOT / "tests/current_runtime_process.py"
    need(fact(path)["sha256"] == SUPERVISOR_SHA, "whole original process-tree supervisor")
    supervisor = module(path, "actual_reduction_oracle_supervision")
    held = None
    original = HERE / "reference.py" if args.family == "int32" else ROOT / "tests" / FAMILIES[args.family] / "collect_reference.py"
    before = fact(original)
    if args.family == "int32":
        command = [str(python), "-I", "-B", str(original), "--output", str(output), "--lock", str(lock)]
    else:
        command = [sys.executable, "-I", "-S", "-B", str(original), "--python", str(python), "--output", str(output)]
        if args.family == "multi":
            command += ["--lock", str(lock)]
        else:
            held = lock.open("a")
            fcntl.flock(held.fileno(), fcntl.LOCK_EX | fcntl.LOCK_NB)
    receipt = supervisor.execute(command, capture, 1800, cwd=ROOT)
    stdout = (capture / "runner.stdout").read_bytes()
    stderr = (capture / "runner.stderr").read_bytes()
    need(receipt["started"] and receipt["exit_code"] == 0 and receipt["stdout_EOF"]
         and receipt["stderr_EOF"] and not receipt["forced_cleanup"]
         and not receipt.get("cleanup_errors") and not receipt.get("execution_error")
         and not receipt.get("timed_out") and not receipt.get("running_descendants_after_cleanup")
         and receipt["stdout_bytes"] == len(stdout) and receipt["stderr_bytes"] == len(stderr) == 0
         and receipt["stdout_sha256"] == hashlib.sha256(stdout).hexdigest()
         and receipt["stderr_sha256"] == hashlib.sha256(stderr).hexdigest(),
         "successful complete real private reference process and clean descendants")
    need(before == fact(original), "whole active original producer unchanged")
    report = json.loads((output / "report.json").read_text())
    if args.family == "int32":
        need(report["process_id"] == receipt["pid"] and json.loads(stdout.splitlines()[-1]) == report,
             "actual private reference PID and complete report agree")
        need(report["argv"] == command[3:] and report["executable"] == str(python)
             and report["lock_held"] and report["lock"] == str(lock),
             "actual private argv, interpreter and held oracle lock")
        (output / "process.json").write_bytes((capture / "runner.json").read_bytes())
        (output / "process.stdout").write_bytes(stdout)
        (output / "process.stderr").write_bytes(stderr)
    else:
        original_process = json.loads((output / "process.json").read_text())
        expected_command = [str(python), "-I", "-B", str(original.with_name("reference.py")), "--output", str(output)]
        need(original_process["command"] == expected_command and original_process["exit_code"] == 0
             and report["executable"] == str(python)
             and report["process_id"] in [p["pid"] for p in receipt["tracked_processes"]],
             "complete original collector really invoked the private reference child")
        record = dict(status="PASS_COMPLETE_ORIGINAL_I64_REFERENCE_PROCESS_ON_SCOPED_COMPLETE2487",
            family=args.family, original_collector_path=str(original.relative_to(ROOT)),
            original_collector=before, original_reference=fact(original.with_name("reference.py")),
            original_report=fact(output / "report.json"), original_process=fact(output / "process.json"),
            actual_private_pid=report["process_id"], private_python=str(python), private_identity=fact(python),
            outer_capture=str(capture), outer_process=fact(capture / "runner.json"), lock=str(lock),
            complete_original_report=report, original_collector_unchanged=True, native_executed=False)
        (output / "i64-reference-admission.json").write_text(json.dumps(record, indent=2, sort_keys=True) + "\n")
    print(json.dumps(dict(status="PASS_COMPLETE_REDUCTION_REFERENCE_CAPTURE", family=args.family,
                          reference=report, capture=str(capture)), sort_keys=True))


if __name__ == "__main__":
    main()
