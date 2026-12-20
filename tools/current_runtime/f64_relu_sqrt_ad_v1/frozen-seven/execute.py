"""Capture a fresh native test run, including failure, without reusing a prior output."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import signal
import subprocess
import sys
import time

def encoded(x):
    return (json.dumps(x, indent=2, sort_keys=True)+"\n").encode()

def main():
    p=argparse.ArgumentParser(allow_abbrev=False)
    p.add_argument("--control",type=Path,required=True)
    p.add_argument("command",nargs=argparse.REMAINDER)
    a=p.parse_args()
    command=a.command[1:] if a.command and a.command[0]=="--" else a.command
    assert command
    a.control.mkdir(parents=True,exist_ok=False)
    (a.control/"request.json").write_bytes(encoded(dict(argv=command,timeout_seconds=300,
        purpose="Independent finite mean numerical and lifecycle cases; not a source-admission budget.")))
    start=time.monotonic()
    timed_out=False
    with (a.control/"stdout.bin").open("xb") as stdout, (a.control/"stderr.bin").open("xb") as stderr:
        child=subprocess.Popen(command,stdout=stdout,stderr=stderr,start_new_session=True)
        try:
            exit_code=child.wait(timeout=300)
        except subprocess.TimeoutExpired:
            timed_out=True
            os.killpg(child.pid,signal.SIGTERM)
            try:
                exit_code=child.wait(timeout=5)
            except subprocess.TimeoutExpired:
                os.killpg(child.pid,signal.SIGKILL)
                exit_code=child.wait()
    result=dict(pid=child.pid,argv=command,exit_code=exit_code,timed_out=timed_out,
        elapsed_seconds=time.monotonic()-start,stdout_eof=True,stderr_eof=True)
    for name in ("stdout","stderr"):
        raw=(a.control/(name+".bin")).read_bytes()
        result[name]=dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
    (a.control/"terminal.json").write_bytes(encoded(result))
    print(json.dumps(result,sort_keys=True),flush=True)
    return exit_code if 0 <= exit_code <= 255 else 1

if __name__=="__main__":
    raise SystemExit(main())
