#!/usr/bin/env python3
"""Retain complete real command streams and its exit receipt on the data volume."""
import hashlib
import json
import os
from pathlib import Path
import subprocess
import sys
import time

def identity(path):
    raw=Path(path).read_bytes()
    return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())

def durable(path,value):
    with Path(path).open("x") as stream:
        stream.write(json.dumps(value,sort_keys=True,indent=2)+"\n")
        stream.flush()
        os.fsync(stream.fileno())

def main():
    request=json.load(sys.stdin)
    directory=Path(request["output"])
    directory.mkdir(parents=True,exist_ok=False)
    durable(directory/"request.json",request)
    result=dict(schema="heptatorch.complete-command-durable-streams.v1",status="RUNNING",
        argv=request["argv"],cwd=request["cwd"],started_unix_ns=time.time_ns(),
        output_streams="entire actual stdout/stderr retained on data volume",
        H_stdout_intentionally_empty=True,H_stderr_intentionally_empty=True)
    try:
        with (directory/"stdout").open("xb") as stdout,(directory/"stderr").open("xb") as stderr:
            actual=subprocess.run(request["argv"],cwd=request["cwd"],stdout=stdout,stderr=stderr,check=False)
            stdout.flush();stderr.flush()
            os.fsync(stdout.fileno());os.fsync(stderr.fileno())
        result.update(status="PASS_COMPLETE_COMMAND_AND_RETAINED_STREAMS" if actual.returncode==0 else "FAIL_COMPLETE_COMMAND",
            returncode=actual.returncode,stdout=identity(directory/"stdout"),stderr=identity(directory/"stderr"),
            finished_unix_ns=time.time_ns())
        durable(directory/"receipt.json",result)
        return actual.returncode if 0<=actual.returncode<=255 else 1
    except BaseException as error:
        result.update(status="FAIL_COMMAND_OR_STREAM_CUSTODY",error_type=type(error).__name__,error=str(error),
            finished_unix_ns=time.time_ns())
        durable(directory/"failure.json",result)
        return 1

if __name__=="__main__":
    raise SystemExit(main())
