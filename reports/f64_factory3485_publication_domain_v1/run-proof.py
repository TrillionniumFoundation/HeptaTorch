"""Capture the complete source-only publication proof process without tensor execution."""
import ast
import hashlib
import json
from pathlib import Path
import subprocess
import sys
import time
import traceback

def digest(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())

def main():
    import argparse
    p = argparse.ArgumentParser(allow_abbrev=False)
    p.add_argument("--module", type=Path, required=True)
    p.add_argument("--source", type=Path, required=True)
    p.add_argument("--canonical", type=Path, required=True)
    p.add_argument("--expected-source-sha256", required=True)
    p.add_argument("--output", type=Path, required=True)
    a = p.parse_args()
    a.output.mkdir(parents=True, exist_ok=False)
    producer = a.module.read_bytes()
    (a.output/"publication-domain-producer.py").write_bytes(producer)
    compile(ast.parse(producer), str(a.module), "exec", dont_inherit=True, optimize=0)
    command = [sys.executable, "-I", "-S", "-B", str(a.module),
               "--source", str(a.source), "--canonical", str(a.canonical),
               "--expected-source-sha256", a.expected_source_sha256,
               "--output", str(a.output/"report.json")]
    request = dict(argv=command, timeout_seconds=120,
                   producer=digest(producer), native_executed=False, Torch_executed=False)
    (a.output/"request.json").write_text(json.dumps(request,sort_keys=True,indent=2)+"\n")
    started=time.monotonic()
    with (a.output/"stdout").open("xb") as out, (a.output/"stderr").open("xb") as err:
        proc=subprocess.Popen(command,stdin=subprocess.DEVNULL,stdout=out,stderr=err)
        timed_out=False
        try:
            exit_code=proc.wait(timeout=120)
        except subprocess.TimeoutExpired:
            timed_out=True;proc.kill();exit_code=proc.wait()
    stdout=(a.output/"stdout").read_bytes();stderr=(a.output/"stderr").read_bytes()
    terminal=dict(pid=proc.pid,exit_code=exit_code,timed_out=timed_out,
                  elapsed_seconds=time.monotonic()-started,stdout=digest(stdout),stderr=digest(stderr),
                  stdout_eof=True,stderr_eof=True,producer_unchanged=a.module.read_bytes()==producer,
                  native_executed=False,Torch_executed=False)
    (a.output/"terminal.json").write_text(json.dumps(terminal,sort_keys=True,indent=2)+"\n")
    print(json.dumps(terminal,sort_keys=True))
    if exit_code or timed_out or stderr or not terminal["producer_unchanged"]:
        if stderr: print(stderr.decode(errors="replace"),file=sys.stderr)
        raise SystemExit(1)

if __name__=="__main__":
    main()

