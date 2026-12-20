"""Collect exact stdout/stderr/termination for a fresh source proof."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import signal
import subprocess
import time

def write(path, value):
    with path.open("x") as f:
        json.dump(value, f, indent=2, sort_keys=True)
        f.write("\n")
        f.flush()
        os.fsync(f.fileno())

def main():
    p=argparse.ArgumentParser(allow_abbrev=False)
    p.add_argument("--control", type=Path, required=True)
    p.add_argument("command", nargs=argparse.REMAINDER)
    a=p.parse_args()
    command=a.command[1:] if a.command and a.command[0]=="--" else a.command
    if not command:
        raise ValueError("explicit original command required")
    a.control.mkdir(parents=True, exist_ok=False)
    write(a.control/"request.json", dict(argv=command, timeout_seconds=1200,
        purpose="Independent expression/prefix component, original budgets retained; not source33 admission.",
        original_guard_step_budget=4096, original_guard_call_depth=128))
    start=time.monotonic()
    timeout=False
    with (a.control/"stdout.bin").open("xb") as stdout, (a.control/"stderr.bin").open("xb") as stderr:
        child=subprocess.Popen(command, stdout=stdout, stderr=stderr, start_new_session=True)
        try:
            code=child.wait(timeout=1200)
        except subprocess.TimeoutExpired:
            timeout=True
            os.killpg(child.pid, signal.SIGTERM)
            try:
                code=child.wait(timeout=5)
            except subprocess.TimeoutExpired:
                os.killpg(child.pid, signal.SIGKILL)
                code=child.wait()
    result=dict(argv=command, pid=child.pid, exit_code=code, timed_out=timeout,
        elapsed_seconds=time.monotonic()-start, stdout_eof=True, stderr_eof=True)
    for name in ("stdout","stderr"):
        raw=(a.control/(name+".bin")).read_bytes()
        result[name]=dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())
    write(a.control/"terminal.json",result)
    print(json.dumps(result,sort_keys=True),flush=True)
    return code if 0<=code<=255 else 1
if __name__=="__main__":
    raise SystemExit(main())
