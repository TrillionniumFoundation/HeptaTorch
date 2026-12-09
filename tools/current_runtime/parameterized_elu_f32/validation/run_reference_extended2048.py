#!/usr/bin/env python3
"""Run one strict reference child under the existing shared oracle lock."""
import argparse
import datetime
import fcntl
import hashlib
import json
import os
from pathlib import Path
import stat
import subprocess
import time

B=Path("/home/qq/heptatorch-cbbf7222-20261208")
R=B/"development"
SOURCE=R/"tools/current_runtime/parameterized_elu_f32/validation/reference_extended2048.py"
PYTHON=B/"strict-oracle-v1/bin/python"
LOCK=B/"oracle.lock"

def sha(raw):return hashlib.sha256(raw).hexdigest()
def dump(path,value):path.write_text(json.dumps(value,sort_keys=True,indent=2)+"\n")
def identity(path):
    p=Path(path).resolve(strict=True);raw=p.read_bytes()
    return dict(path=str(p),bytes=len(raw),sha256=sha(raw),mode=stat.S_IMODE(p.stat().st_mode))

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--expected-reference-sha256",required=True)
    p.add_argument("--output",required=True,type=Path)
    p.add_argument("--metadata",required=True,type=Path)
    a=p.parse_args();a.output=a.output.absolute();a.metadata=a.metadata.absolute()
    a.metadata.mkdir(parents=True,exist_ok=False)
    source=SOURCE.read_bytes();assert sha(source)==a.expected_reference_sha256
    compile(source,str(SOURCE),"exec")
    (a.metadata/"reference.py").write_bytes(source)
    (a.metadata/"run_reference.py").write_bytes(Path(__file__).read_bytes())
    python=identity(PYTHON)
    args=[str(PYTHON),"-I","-B",str(SOURCE),"--repository",str(R),"--output",str(a.output)]
    env={"PATH":"/bin:/usr/bin","LANG":"C.UTF-8","LC_ALL":"C.UTF-8",
         "OMP_NUM_THREADS":"1","MKL_NUM_THREADS":"1","OPENBLAS_NUM_THREADS":"1","ATEN_CPU_CAPABILITY":"avx2"}
    intent=dict(schema="heptatorch.parameterized-elu-research-reference-launch.v1",argv=args,cwd=str(R),environment=env,
        python=python,reference_sha256=a.expected_reference_sha256,shared_oracle_lock=str(LOCK),
        outer_deadline_before_lock=False,child_timeout_seconds_after_lock=900)
    dump(a.metadata/"launch-intent.json",intent)
    print(json.dumps(dict(stage="waiting_for_existing_oracle_lock",lock=str(LOCK))),flush=True)
    start=time.monotonic()
    with LOCK.open("r+b") as lock:
        fcntl.flock(lock,fcntl.LOCK_EX)
        acquired=time.monotonic()
        assert SOURCE.read_bytes()==source and identity(PYTHON)==python
        print(json.dumps(dict(stage="reference_lock_acquired",wait_seconds=acquired-start)),flush=True)
        timed_out=False
        with (a.metadata/"reference.stdout").open("xb") as out,(a.metadata/"reference.stderr").open("xb") as err:
            process=subprocess.Popen(args,cwd=R,env=env,stdout=out,stderr=err)
            dump(a.metadata/"child-started.json",dict(pid=process.pid,ppid=os.getpid(),argv=args,
                lock_acquired=True,started_utc=datetime.datetime.now(datetime.timezone.utc).isoformat()))
            try:code=process.wait(timeout=900)
            except subprocess.TimeoutExpired:
                timed_out=True;process.kill();code=process.wait()
        stdout=(a.metadata/"reference.stdout").read_bytes();stderr=(a.metadata/"reference.stderr").read_bytes()
        receipt=dict(schema="heptatorch.parameterized-elu-research-reference-process.v1",pid=process.pid,ppid=os.getpid(),
            argv=args,cwd=str(R),environment=env,python=python,reference_sha256=a.expected_reference_sha256,
            shared_lock=str(LOCK),lock_wait_seconds=acquired-start,child_elapsed_seconds=time.monotonic()-acquired,
            exit_code=code,timed_out=timed_out,stdout_EOF=True,stderr_EOF=True,
            stdout_bytes=len(stdout),stdout_sha256=sha(stdout),stderr_bytes=len(stderr),stderr_sha256=sha(stderr),
            source_unchanged=SOURCE.read_bytes()==source,python_unchanged=identity(PYTHON)==python)
        dump(a.metadata/"process.json",receipt)
        assert code==0 and not timed_out and not stderr and receipt["source_unchanged"] and receipt["python_unchanged"],receipt
        report=json.loads((a.output/"report.json").read_bytes())
        assert report["status"]=="PASS_FIXED_TORCH_ELU_OBSERVATION_CAPTURE"
        assert report["actual_process"]["pid"]==process.pid and report["actual_process"]["ppid"]==os.getpid()
        assert report["actual_process"]["argv"]==args
        assert report["actual_process"]["python"]==python
        print(json.dumps(dict(status="PASS_STRICT_REFERENCE_UNDER_SHARED_LOCK",pid=process.pid,
            report_sha256=sha((a.output/"report.json").read_bytes()),
            process_sha256=sha((a.metadata/"process.json").read_bytes())),sort_keys=True),flush=True)

if __name__=="__main__":main()
