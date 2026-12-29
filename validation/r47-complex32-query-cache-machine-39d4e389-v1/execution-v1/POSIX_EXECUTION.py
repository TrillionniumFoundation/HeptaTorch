"""Run one pinned, read-only machine reader under an observed POSIX AS profile."""
import hashlib
import json
import os
from pathlib import Path
import resource
import signal
import subprocess
import sys
import time


def pin(raw):
    return {"bytes": len(raw), "sha256": hashlib.sha256(raw).hexdigest()}


def encoded(value):
    return (json.dumps(value, indent=2, sort_keys=True, allow_nan=False) + "\n").encode()


root = Path(__file__).absolute().parent
request_raw = (root / "REQUEST.json").read_bytes()
request = json.loads(request_raw)
reader = (root / "READBACK.py").read_bytes()
assert pin(reader) == {key: request["readback_controller"][key] for key in ("bytes", "sha256")}
assert request["readback_controller"]["path"] == str(root / "READBACK.py")
assert request["execution"] == {"cwd": str(root), "environment": {"PATH": "", "LC_ALL": "C"}, "wall_limit_seconds": 600}
watched = {str(path): pin(path.read_bytes()) for path in sorted(root.iterdir()) if path.is_file()}
out = root / "execution-v1"
out.mkdir(exist_ok=False)
command = ["/usr/bin/python3", "-I", "-S", "-B", "-c", reader.decode()]
receipt = {"schema": "r47.posix-as-readonly-machine-execution.v1", "status": "STARTED",
           "command": command, "cwd": str(root), "environment": request["execution"]["environment"],
           "request": pin(request_raw), "reader": pin(reader), "execution_controller": pin(Path(__file__).read_bytes()),
           "address_space_limit_bytes": 4294967296, "wall_limit_seconds": 600,
           "cgroup_qualification": None, "watched_inputs": watched, "timed_out": False,
           "parent_observation": {"pid": os.getpid(), "cwd": os.getcwd(), "environment": dict(os.environ)}}


def limit():
    resource.setrlimit(resource.RLIMIT_AS, (4294967296, 4294967296))


started = time.monotonic()
with (out / "stdin.bin").open("xb") as stream:
    stream.write(request_raw)
    stream.flush()
    os.fsync(stream.fileno())
with (out / "stdin.bin").open("rb") as inp, (out / "stdout.bin").open("xb") as stdout, (out / "stderr.bin").open("xb") as stderr:
    process = subprocess.Popen(command, stdin=inp, stdout=stdout, stderr=stderr,
                               cwd=root, env=receipt["environment"], preexec_fn=limit, start_new_session=True)
    receipt["pid"] = process.pid
    try:
        process.wait(timeout=600)
    except subprocess.TimeoutExpired:
        receipt["timed_out"] = True
        os.killpg(process.pid, signal.SIGKILL)
        process.wait()
    receipt["exit_code"] = process.returncode
    for stream in (stdout, stderr):
        stream.flush()
        os.fsync(stream.fileno())
receipt["elapsed_seconds"] = time.monotonic() - started
receipt["stdout"] = pin((out / "stdout.bin").read_bytes())
receipt["stderr"] = pin((out / "stderr.bin").read_bytes())
receipt["all_controller_inputs_unchanged"] = all(pin(Path(path).read_bytes()) == row for path, row in watched.items())
report_path = Path(request["output"]) / "REPORT.json"
if report_path.exists():
    report_raw = report_path.read_bytes()
    report = json.loads(report_raw)
    receipt["report"] = {"path": str(report_path), **pin(report_raw)}
    receipt["report_status"] = report["status"]
    receipt["observed_execution"] = report.get("observed_execution")
    receipt["full_SOURCE_admission"] = report["full_SOURCE_admission"]
    receipt["numerical_qualification"] = report["numerical_qualification"]
passed = (receipt["exit_code"] == 0 and not receipt["timed_out"] and receipt["elapsed_seconds"] <= 600
          and receipt["all_controller_inputs_unchanged"]
          and receipt.get("report_status") == "PASS_ALL64_DIAGNOSTIC_MACHINE_READBACK_ONLY"
          and receipt.get("observed_execution", {}).get("address_space_limit_bytes") == [4294967296, 4294967296])
receipt["status"] = "PASS_READONLY_MACHINE_EXECUTION_POSIX_AS" if passed else "FAIL_READONLY_MACHINE_EXECUTION"
with (out / "RECEIPT.json").open("xb") as stream:
    stream.write(encoded(receipt))
    stream.flush()
    os.fsync(stream.fileno())
print(json.dumps({key: receipt.get(key) for key in ("status", "exit_code", "elapsed_seconds", "timed_out", "report", "report_status", "observed_execution")}, sort_keys=True))
raise SystemExit(0 if passed else 1)
