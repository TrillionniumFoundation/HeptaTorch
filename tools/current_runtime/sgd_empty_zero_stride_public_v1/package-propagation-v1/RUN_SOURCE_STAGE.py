#!/usr/bin/env python3
"""Supervise one fixed source-only stage with complete pipes and no retry."""
import argparse,hashlib,json,os,signal,subprocess,sys,time
from pathlib import Path
PINS={"apply":("candidate/APPLY_SGD_ZERO_CANDIDATE.py",6542,"c2657f7f63cbff328bb080201b7588443d4715d76f99f719acab50c4177334bd"),
      "package":("MATERIALIZE_AND_CHECK.py",15778,"1c104ac6ddbc6ff4ad3d92d5e44f7234685e45161d1df881e74cf0b6a0eed214")}
def need(x,m):
    if not x:raise AssertionError(m)
def pin(b):return {"bytes":len(b),"sha256":hashlib.sha256(b).hexdigest()}
def enc(x):return(json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def put(p,b):
    with p.open("xb")as f:f.write(b);f.flush();os.fsync(f.fileno())
    need(p.read_bytes()==b,"complete output readback")
def main():
    ap=argparse.ArgumentParser(allow_abbrev=False)
    ap.add_argument("--stage",choices=tuple(PINS),required=True)
    for key in("controls","parent","source","output","directory"):ap.add_argument("--"+key,type=Path,required=True)
    a=ap.parse_args()
    os.nice(max(0,19-os.nice(0)))
    name,n,h=PINS[a.stage];worker=a.controls/name;body=worker.read_bytes()
    need((len(body),hashlib.sha256(body).hexdigest())==(n,h),"whole fixed worker")
    a.directory.mkdir(mode=0o700,parents=True,exist_ok=False)
    argv=[sys.executable,"-I","-S","-B",str(worker)]
    if a.stage=="apply":
        argv+=["--baseline-root",str(a.parent/"source82/tools/current_runtime/source"),"--output",str(a.source),
          "--builder",str(a.parent/"tools/current_runtime/build.py"),"--before-function",str(a.controls/"before/tb221_contiguous.hepta"),
          "--after-function",str(a.controls/"after/tb221_contiguous.hepta")]
    else:argv+=["--parent",str(a.parent),"--source",str(a.source),"--controls",str(a.controls),"--output",str(a.output)]
    request={"schema":"heptatorch.public-sgd-source-stage.request.v1","stage":a.stage,"argv":argv,"worker":pin(body),"outer_seconds":150,
      "child_CPU_seconds":90,"child_alarm_seconds":120,"child_AS_bytes":2147483648 if a.stage=="package"else None,
      "nice":19,"native_executed":False,"aggregate_cgroup_qualification":False}
    put(a.directory/"REQUEST.json",enc(request))
    began=time.monotonic();report={"request":request,"started":False,"timed_out":False,"retry_count":0};out=err=b"";child=None
    try:
        child=subprocess.Popen(argv,cwd=a.directory,stdout=subprocess.PIPE,stderr=subprocess.PIPE,start_new_session=True)
        report.update(started=True,pid=child.pid,pgid=os.getpgid(child.pid))
        try:out,err=child.communicate(timeout=150)
        except subprocess.TimeoutExpired:
            report["timed_out"]=True;os.killpg(child.pid,signal.SIGKILL);report["group_kill_sent"]=True
            out,err=child.communicate(timeout=5)
        report.update(stdout_eof=True,stderr_eof=True,exit_code=child.returncode,child_reaped=child.poll()is not None)
        try:os.killpg(child.pid,0);report["process_group_gone"]=False
        except ProcessLookupError:report["process_group_gone"]=True
        need(worker.read_bytes()==body,"worker complete body unchanged")
    except BaseException as error:
        report["supervisor_error"]={"type":type(error).__name__,"message":str(error)}
        if child is not None and child.poll()is None:
            os.killpg(child.pid,signal.SIGKILL);out,err=child.communicate(timeout=5)
            report.update(group_kill_sent=True,stdout_eof=True,stderr_eof=True,exit_code=child.returncode,child_reaped=True)
    finally:
        report["elapsed_seconds"]=time.monotonic()-began
        for name,data in(("stdout.original.log",out),("stderr.original.log",err)):
            put(a.directory/name,data);report[name]=pin(data)
        put(a.directory/"TERMINAL.json",enc(report));print(json.dumps(report,sort_keys=True),flush=True)
    return 0 if report.get("exit_code")==0 and report.get("child_reaped")and report.get("process_group_gone")and not report["timed_out"]and "supervisor_error"not in report else 1
if __name__=="__main__":raise SystemExit(main())
