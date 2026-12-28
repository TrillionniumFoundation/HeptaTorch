"""Explicit isolated component-model launch with retained child exit and streams."""
import hashlib,json,os,signal,subprocess,sys,time
from pathlib import Path
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def enc(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
root=Path(__file__).resolve().parent;actual=root.parent/"actual-v1";actual.mkdir();model=root.parent/"model-v1"
def put(n,b):
 if not isinstance(b,bytes):b=enc(b)
 p=actual/n
 with p.open("xb")as f:f.write(b);f.flush();os.fsync(f.fileno())
 assert p.read_bytes()==b
 return dict(path=str(p),**pin(b))
command=["/usr/bin/python3","-I","-S","-B",str(root/"CHECK_MODEL.py"),str(model)]
q=dict(command=command,cwd=str(root),env={},budget=dict(cpu_seconds=20,address_space_bytes=536870912,alarm_seconds=60,outer_wall_seconds=65),controller=pin((root/"CHECK_MODEL.py").read_bytes()),native_executed=False)
request=put("REQUEST.json",q);start=time.monotonic_ns();p=None;error=None;timeout=False
with(actual/"stdout.log").open("xb")as so,(actual/"stderr.log").open("xb")as se:
 try:
  p=subprocess.Popen(command,cwd=root,env={},stdin=subprocess.DEVNULL,stdout=so,stderr=se,start_new_session=True)
  try:p.wait(timeout=65)
  except subprocess.TimeoutExpired:timeout=True;os.killpg(p.pid,signal.SIGKILL);p.wait(timeout=10)
 except BaseException as exc:
  error=dict(type=type(exc).__name__,text=str(exc))
  if p is not None and p.poll()is None:os.killpg(p.pid,signal.SIGKILL);p.wait(timeout=10)
 finally:so.flush();se.flush();os.fsync(so.fileno());os.fsync(se.fileno())
R=dict(schema="r47.query96.getter-address-inline-component-model-launch-actual.v1",request=request,exit_code=None if p is None else p.returncode,pid=None if p is None else p.pid,elapsed_ns=time.monotonic_ns()-start,timed_out=timeout,error=error,output_complete=p is not None and p.poll()is not None,stdout=dict(path=str(actual/"stdout.log"),**pin((actual/"stdout.log").read_bytes())),stderr=dict(path=str(actual/"stderr.log"),**pin((actual/"stderr.log").read_bytes())),native_executed=False,compiler_executed=False)
rp=put("ACTUAL.json",R);print(json.dumps(dict(actual=rp,exit_code=R["exit_code"],timed_out=timeout),sort_keys=True),flush=True)
raise SystemExit(0 if R["exit_code"]==0 and not timeout and error is None else 1)
