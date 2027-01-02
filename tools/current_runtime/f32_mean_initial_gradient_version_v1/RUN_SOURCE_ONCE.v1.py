#!/usr/bin/env python3
"""Fresh source-only process identity, complete pipes, original 10/15/20 bounds."""
import hashlib
import json
import os
from pathlib import Path
import resource
import signal
import subprocess
import sys
import time
import traceback

ROOT=Path(__file__).resolve().parent
WORKER=ROOT/'PREPARE_MEAN_OWNED_GRADIENT.v1.py'

def encode(x):
    return (json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()

def pin(b):
    return {'bytes':len(b),'sha256':hashlib.sha256(b).hexdigest()}

def main():
    out=ROOT/'source-process-v1';out.mkdir(exist_ok=False)
    argv=[sys.executable,'-I','-S',str(WORKER)]
    request={'argv':argv,'worker':pin(WORKER.read_bytes()),
        'bounds':{'worker_CPU':10,'worker_wall':15,'outer_wall':20,'AS':256<<20,'nice':19},
        'old_identity_repeated':False,'HIA_VM_native_Torch_executed':False}
    (out/'REQUEST.json').write_bytes(encode(request))
    w0=time.monotonic();r0=resource.getrusage(resource.RUSAGE_CHILDREN)
    p=subprocess.Popen(argv,stdin=subprocess.DEVNULL,stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,start_new_session=True,close_fds=True)
    error=None;stdout_EOF=stderr_EOF=False
    try:
        stdout,stderr=p.communicate(timeout=20)
        stdout_EOF=stderr_EOF=True
    except BaseException:
        error=traceback.format_exc()
        try:os.killpg(p.pid,signal.SIGKILL)
        except ProcessLookupError:pass
        try:
            stdout,stderr=p.communicate(timeout=10)
            stdout_EOF=stderr_EOF=True
        except BaseException:
            stdout=stderr=b'';error+='\n'+traceback.format_exc()
    r1=resource.getrusage(resource.RUSAGE_CHILDREN);wall=time.monotonic()-w0
    cpu=r1.ru_utime+r1.ru_stime-r0.ru_utime-r0.ru_stime
    try:os.killpg(p.pid,0);group_gone=False
    except ProcessLookupError:group_gone=True
    (out/'stdout.bin').write_bytes(stdout);(out/'stderr.bin').write_bytes(stderr)
    report={'status':'PASS' if p.returncode==0 and not error and not stderr and stdout_EOF and stderr_EOF
        and group_gone and cpu<=10 and wall<=20 else 'FAIL','exit_code':p.returncode,
        'wait_returned':p.returncode is not None,'stdout_EOF':stdout_EOF,'stderr_EOF':stderr_EOF,
        'stdout':pin(stdout),'stderr':pin(stderr),'process_group_absent':group_gone,
        'child_CPU_seconds':cpu,'wall_seconds':wall,'maxrss_KiB':r1.ru_maxrss,
        'request':pin((out/'REQUEST.json').read_bytes()),'error':error,
        'hard_cgroup_qualification':False,'native_HIA_VM_Torch_executed':False}
    (out/'TERMINAL.json').write_bytes(encode(report))
    print(json.dumps(report,sort_keys=True),flush=True)
    return 0 if report['status']=='PASS' else 1

if __name__=='__main__':raise SystemExit(main())
