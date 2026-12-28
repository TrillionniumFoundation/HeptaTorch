"""Retain the exact bounded component process result and both complete streams."""
import hashlib,json,os,signal,subprocess,sys,time
from pathlib import Path
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def enc(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
root=Path("/home/qq/HeptaTorch-work");out=root/"r47-query96-address-loop-directory-launch-v1";out.mkdir()
def put(n,b):
 b=b if isinstance(b,bytes)else enc(b);p=out/n
 with p.open("xb")as f:f.write(b);f.flush()
 assert p.read_bytes()==b
 return dict(path=str(p),**pin(b))
entry=root/"R47_ADDRESS_COMBO_ENTRY_V1.py";bundle=root/"R47_ADDRESS_COMBO_BUNDLE_V1.json"
command=["/usr/bin/python3","-I","-S","-B",str(entry),str(bundle),sys.argv[1]]
assert pin(bundle.read_bytes())["sha256"]==sys.argv[1]
request=put("REQUEST.json",dict(command=command,cwd=str(root),env={"LC_ALL":"C.UTF-8","PATH":"/usr/bin:/bin","PYTHONHASHSEED":"0"},entry=pin(entry.read_bytes()),bundle=pin(bundle.read_bytes()),limits=dict(cpu_seconds=60,address_space_bytes=2147483648,alarm_seconds=70,outer_wall_seconds=75),full_SOURCE_qualification=None,native_qualification=None))
p=None;error=None;timeout=False;started=time.monotonic()
with(out/"stdout.log").open("xb")as so,(out/"stderr.log").open("xb")as se:
 try:
  p=subprocess.Popen(command,cwd=root,env={"LC_ALL":"C.UTF-8","PATH":"/usr/bin:/bin","PYTHONHASHSEED":"0"},stdin=subprocess.DEVNULL,stdout=so,stderr=se,start_new_session=True)
  try:p.wait(timeout=75)
  except subprocess.TimeoutExpired:timeout=True;os.killpg(p.pid,signal.SIGKILL);p.wait(timeout=10)
 except BaseException as exc:
  error=dict(type=type(exc).__name__,text=str(exc))
  if p is not None and p.poll()is None:os.killpg(p.pid,signal.SIGKILL);p.wait(timeout=10)
 finally:so.flush();se.flush()
R=dict(schema="r47.query96.address-combined-component-launch.v1",request=request,exit_code=None if p is None else p.returncode,pid=None if p is None else p.pid,error=error,timed_out=timeout,elapsed_seconds=time.monotonic()-started,output_complete=p is not None and p.poll()is not None,stdout=dict(path=str(out/"stdout.log"),**pin((out/"stdout.log").read_bytes())),stderr=dict(path=str(out/"stderr.log"),**pin((out/"stderr.log").read_bytes())),full_SOURCE_qualification=None,native_qualification=None)
rp=put("ACTUAL.json",R);print(json.dumps(dict(actual=rp,exit_code=R["exit_code"],timed_out=timeout),sort_keys=True),flush=True)
raise SystemExit(0 if R["exit_code"]==0 and not timeout and error is None else 1)
