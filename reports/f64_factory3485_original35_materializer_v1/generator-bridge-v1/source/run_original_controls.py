"""One bounded ordinary-Python source-control run with complete original streams."""
import hashlib
import json
import os
from pathlib import Path
import resource
import signal
import subprocess
import sys
import time

ROOT=Path(__file__).resolve().parent


def encoded(value):
    return (json.dumps(value,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()


def digest(raw):
    return hashlib.sha256(raw).hexdigest()


def limits():
    os.sched_setaffinity(0,{min(os.sched_getaffinity(0))})
    os.nice(10)
    resource.setrlimit(resource.RLIMIT_CPU,(300,300))
    resource.setrlimit(resource.RLIMIT_AS,(4*1024*1024*1024,4*1024*1024*1024))


def main():
    output=ROOT/"original-control-process-v1";output.mkdir()
    source=ROOT/"repository/tests/f64_factory3485_original35_materializer_v1/controls.py";raw=source.read_bytes()
    argv=[sys.executable,"-I","-S","-B",str(source),"--repository",str(ROOT/"repository"),"--source","/workspace/scratch/c10d27f434b9/f64-factory3485-resource37-audit-join-c10d-v1/source-inputs/actual3485.hepta","--canonical","/workspace/scratch/c10d27f434b9/f64-factory3485-resource37-audit-join-c10d-v1/source-inputs/canonical800.hepta","--output",str(ROOT/"original-controls-actual-v1")]
    request=dict(argv=argv,cwd=str(ROOT),timeout_seconds=300,cpu_count=1,
                 memory_max_bytes=4*1024*1024*1024,nice=10,
                 source=dict(bytes=len(raw),sha256=digest(raw)),ordinary_python_source_only=True,
                 native_executed=False,Torch_executed=False)
    (output/"request.json").write_bytes(encoded(request))
    started=time.monotonic()
    child=subprocess.Popen(argv,cwd=ROOT,stdout=subprocess.PIPE,stderr=subprocess.PIPE,
                           start_new_session=True,preexec_fn=limits)
    timeout=False
    try:stdout,stderr=child.communicate(timeout=300)
    except subprocess.TimeoutExpired:
        timeout=True;os.killpg(child.pid,signal.SIGKILL);stdout,stderr=child.communicate()
    (output/"stdout").write_bytes(stdout);(output/"stderr").write_bytes(stderr)
    terminal=dict(pid=child.pid,exit_code=child.returncode,timed_out=timeout,
                  elapsed_seconds=time.monotonic()-started,
                  stdout=dict(bytes=len(stdout),sha256=digest(stdout),eof=True),
                  stderr=dict(bytes=len(stderr),sha256=digest(stderr),eof=True),
                  peak_rss_kib=resource.getrusage(resource.RUSAGE_CHILDREN).ru_maxrss,
                  source_unchanged=source.read_bytes()==raw)
    (output/"terminal.json").write_bytes(encoded(terminal))
    assert (output/"stdout").read_bytes()==stdout and (output/"stderr").read_bytes()==stderr
    assert (output/"terminal.json").read_bytes()==encoded(terminal)
    print(json.dumps(terminal,sort_keys=True))
    if timeout or child.returncode!=0 or stderr or not terminal["source_unchanged"]:
        raise SystemExit(1)


if __name__=="__main__":
    main()
