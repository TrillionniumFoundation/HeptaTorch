#!/usr/bin/env python3
"""Run one explicitly pinned paired native and fixed Torch diagnostic with complete EOF and no retry."""
import argparse, hashlib, json, os, resource, signal, subprocess, sys, time
from pathlib import Path
def need(x,m):
    if not x:raise AssertionError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def enc(x):return (json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def put(p,b):
    with p.open("xb") as f:f.write(b);f.flush();os.fsync(f.fileno())
    need(p.read_bytes()==b,"complete physical readback")
def main():
    ap=argparse.ArgumentParser(allow_abbrev=False)
    ap.add_argument("--request",type=Path,required=True)
    ap.add_argument("--request-sha256",required=True)
    ap.add_argument("--directory",type=Path,required=True)
    a=ap.parse_args()
    raw=a.request.read_bytes();need(hashlib.sha256(raw).hexdigest()==a.request_sha256,"fixed request")
    q=json.loads(raw);worker=Path(q["worker"]["path"]);body=worker.read_bytes()
    need(pin(body)=={k:q["worker"][k] for k in ("bytes","sha256")},"whole fixed worker")
    need(q["limits"]==dict(CPU_seconds=90,alarm_seconds=120,outer_seconds=150,AS_bytes=2147483648,nice=19,aggregate_cgroup_enforced=False),"exact original diagnostic limits")
    need(q["native_executed"] is True and q["Torch_executed"] is True,"explicit paired native and Torch scope")
    os.nice(max(0,19-os.nice(0)))
    a.directory.mkdir(parents=True,exist_ok=False)
    argv=[sys.executable,"-I","-B",str(worker)]+q["arguments"]
    put(a.directory/"REQUEST.json",raw)
    initial_usage=resource.getrusage(resource.RUSAGE_CHILDREN)
    started=time.monotonic();r=dict(request=pin(raw),argv=argv,retry_count=0,started=False,timed_out=False)
    child=None;out=err=b""
    try:
        child=subprocess.Popen(argv,cwd=a.directory,stdout=subprocess.PIPE,stderr=subprocess.PIPE,start_new_session=True)
        r.update(started=True,pid=child.pid,pgid=os.getpgid(child.pid))
        try:out,err=child.communicate(timeout=150)
        except subprocess.TimeoutExpired:
            r["timed_out"]=True;os.killpg(child.pid,signal.SIGKILL);r["group_kill_sent"]=True
            out,err=child.communicate(timeout=5)
        r.update(stdout_eof=True,stderr_eof=True,exit_code=child.returncode,child_reaped=child.poll() is not None)
        try:os.killpg(child.pid,0);r["process_group_gone"]=False
        except ProcessLookupError:r["process_group_gone"]=True
        need(worker.read_bytes()==body,"worker unchanged")
    except BaseException as e:
        r["supervisor_error"]=dict(type=type(e).__name__,message=str(e))
        if child is not None and child.poll() is None:
            os.killpg(child.pid,signal.SIGKILL);out,err=child.communicate(timeout=5)
            r.update(group_kill_sent=True,stdout_eof=True,stderr_eof=True,exit_code=child.returncode,child_reaped=True)
    finally:
        r["elapsed_seconds"]=time.monotonic()-started
        final_usage=resource.getrusage(resource.RUSAGE_CHILDREN)
        r["actual_child_CPU_seconds"]=(final_usage.ru_utime+final_usage.ru_stime)-(initial_usage.ru_utime+initial_usage.ru_stime)
        r["actual_child_CPU_within_original_bound"]=r["actual_child_CPU_seconds"]<=90
        for name,data in (("stdout.original.log",out),("stderr.original.log",err)):
            put(a.directory/name,data);r[name]=pin(data)
        put(a.directory/"TERMINAL.json",enc(r));print(json.dumps(r,sort_keys=True),flush=True)
    return 0 if r.get("exit_code")==0 and r.get("child_reaped") and r.get("process_group_gone") and not r["timed_out"] and "supervisor_error" not in r and r.get("actual_child_CPU_within_original_bound") else 1
if __name__=="__main__":raise SystemExit(main())
