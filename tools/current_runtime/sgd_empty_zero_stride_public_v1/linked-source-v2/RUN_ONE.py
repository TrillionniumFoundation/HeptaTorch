#!/usr/bin/env python3
"""One bounded, immutable-source worker; original 150-second outer allowance."""
import argparse,hashlib,json,os,signal,subprocess,sys,time
from pathlib import Path
WORKER=(24110,"2340f6893a28bbe6736192ead3e8403277d854a1fb0962ec46b4afb7c6c0c3f2")
def pin(b):return {"bytes":len(b),"sha256":hashlib.sha256(b).hexdigest()}
def enc(x):return (json.dumps(x,sort_keys=True,indent=2)+"\n").encode()
def main():
    ap=argparse.ArgumentParser();ap.add_argument("--worker",type=Path,required=True)
    ap.add_argument("--root",type=Path,required=True);ap.add_argument("--case",type=int,choices=range(6),required=True)
    ap.add_argument("--directory",type=Path,required=True);ap.add_argument("--rng-package",type=Path,required=True);a=ap.parse_args()
    body=a.worker.read_bytes()
    assert (len(body),hashlib.sha256(body).hexdigest())==WORKER,"actual immutable worker"
    a.directory.mkdir(parents=True,exist_ok=False,mode=0o700)
    command=[sys.executable,"-I","-S","-B",str(a.worker),"--root",str(a.root),"--case",str(a.case),"--output",str(a.directory/"result"),"--source-profile","linked-rng03","--rng-package",str(a.rng_package)]
    request={"schema":"heptatorch.public-sgd-linked-original-hia.single-process.v2","source_profile":"linked-rng03","argv":command,"worker":pin(body),
             "outer_seconds":150,"child_cpu_seconds":90,"child_alarm_seconds":120,
             "child_AS_bytes":2147483648,"nice":19,"no_native":True,"aggregate_cgroup_qualification":False}
    (a.directory/"REQUEST.json").write_bytes(enc(request))
    began=time.monotonic()
    child=subprocess.Popen(command,cwd=a.directory,stdout=subprocess.PIPE,stderr=subprocess.PIPE,start_new_session=True)
    result={"request":request,"pid":child.pid,"pgid":os.getpgid(child.pid),"timed_out":False,"retry_count":0}
    try:
        out,err=child.communicate(timeout=150)
        result.update(stdout_eof=True,stderr_eof=True)
    except subprocess.TimeoutExpired:
        result["timed_out"]=True
        os.killpg(child.pid,signal.SIGKILL)
        out,err=child.communicate(timeout=5)
        result.update(stdout_eof=True,stderr_eof=True,group_kill_sent=True)
    result["exit_code"]=child.returncode;result["child_reaped"]=child.poll() is not None
    try:os.killpg(child.pid,0);result["process_group_gone"]=False
    except ProcessLookupError:result["process_group_gone"]=True
    result["elapsed_seconds"]=time.monotonic()-began
    for name,data in (("stdout.original.log",out),("stderr.original.log",err)):
        with (a.directory/name).open("xb") as f:f.write(data);f.flush();os.fsync(f.fileno())
        assert (a.directory/name).read_bytes()==data
        result[name]=pin(data)
    with (a.directory/"TERMINAL.json").open("xb") as f:f.write(enc(result));f.flush();os.fsync(f.fileno())
    print(json.dumps(result,sort_keys=True))
    return 0 if child.returncode==0 and not result["timed_out"] and result["process_group_gone"] else 1
if __name__=="__main__":raise SystemExit(main())
