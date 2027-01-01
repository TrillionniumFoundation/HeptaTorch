#!/usr/bin/env python3
"""Pinned actual Torch launcher with original 110-second outer deadline."""
import argparse,hashlib,json,os,signal,subprocess,sys,time
from pathlib import Path
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def need(ok,label):
    if not ok:raise AssertionError(label)
def save(p,b):
    with p.open("xb") as f:f.write(b);f.flush();os.fsync(f.fileno())
    need(p.read_bytes()==b,"complete output readback")
ap=argparse.ArgumentParser(allow_abbrev=False)
ap.add_argument("--request",type=Path,required=True);ap.add_argument("--sha256",required=True);ap.add_argument("--output",type=Path,required=True)
a=ap.parse_args();raw=a.request.read_bytes();need(hashlib.sha256(raw).hexdigest()==a.sha256,"exact fixed request")
q=json.loads(raw);need(q["budgets"]==dict(CPU_seconds=60,alarm_seconds=90,outer_seconds=110,AS_bytes=4294967296,nice=19,threads=1,aggregate_cgroup_enforced=False),"unchanged original reference limits")
need(q["retry_count"]==0,"single original launch")
worker=Path(q["worker"]);before=worker.read_bytes();need(pin(before)==q["worker_pin"],"whole fixed worker")
compile(before,str(worker),"exec")
a.output.mkdir(parents=True,exist_ok=False);save(a.output/"REQUEST.json",raw)
cmd=[sys.executable,"-I","-B",str(worker),*q["arguments"]]
start=time.monotonic();timed=False
p=subprocess.Popen(cmd,cwd=worker.parent,stdout=subprocess.PIPE,stderr=subprocess.PIPE,start_new_session=True)
try:out,err=p.communicate(timeout=110)
except subprocess.TimeoutExpired:
    timed=True;os.killpg(p.pid,signal.SIGKILL);out,err=p.communicate()
save(a.output/"stdout.original.log",out);save(a.output/"stderr.original.log",err)
try:os.killpg(p.pid,0);gone=False
except ProcessLookupError:gone=True
d=dict(schema="heptatorch.rankn-sgd28.actual-torch-terminal.v1",argv=cmd,pid=p.pid,pgid=p.pid,
    exit_code=p.returncode,elapsed_seconds=time.monotonic()-start,outer_seconds=110,timed_out=timed,
    stdout=pin(out),stderr=pin(err),stdout_EOF=True,stderr_EOF=True,reaped=p.poll() is not None,
    process_group_gone=gone,request=pin(raw),launcher=pin(Path(__file__).read_bytes()),
    worker_before=pin(before),worker_after=pin(worker.read_bytes()),retry_count=0)
save(a.output/"TERMINAL.json",(json.dumps(d,sort_keys=True,indent=2)+"\n").encode())
print(json.dumps(d,sort_keys=True),flush=True)
need(d["worker_before"]==d["worker_after"],"worker unchanged")
sys.exit(0 if p.returncode==0 and not timed and gone else 1)
