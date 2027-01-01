#!/usr/bin/env python3
"""Run one complete original-VM cohort with its original child resource limits."""
import hashlib
import json
from pathlib import Path
import subprocess
import sys
import time

root = Path(__file__).resolve().parent
out = root / "linux-process-v1"
out.mkdir(mode=0o700)
command = [sys.executable, "-I", "-S", "-B", str(root / "CHECK_ZERO_STRIDES_LINUX.py")]
started = time.monotonic()
result = {"command": command, "outer_timeout_seconds": 150,
          "aggregate_cgroup_qualification": False, "full_SOURCE_admission": False}
try:
    child = subprocess.run(command, cwd=root, capture_output=True, timeout=150)
    stdout, stderr = child.stdout, child.stderr
    result.update(exit_code=child.returncode, timed_out=False, pipes_eof=True, child_reaped=True)
except subprocess.TimeoutExpired as error:
    stdout, stderr = error.stdout or b"", error.stderr or b""
    result.update(exit_code=None, timed_out=True, pipes_eof=False, child_reaped=True)
result["elapsed_seconds"] = time.monotonic() - started
for name, body in (("stdout.original.log", stdout), ("stderr.original.log", stderr)):
    with (out / name).open("xb") as handle:
        handle.write(body)
    assert (out / name).read_bytes() == body
    result[name] = {"bytes": len(body), "sha256": hashlib.sha256(body).hexdigest()}
with (out / "RESULT.json").open("x") as handle:
    json.dump(result, handle, sort_keys=True, indent=2)
    handle.write("\n")
print(json.dumps(result, sort_keys=True))
raise SystemExit(0 if result["exit_code"] == 0 and not result["timed_out"] else 1)
