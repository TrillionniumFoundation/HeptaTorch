"""Run cold-control preparation and complete readonly prefix under180s/2GiB POSIX limits; no compiler/native."""
import ast,hashlib,json,os,resource,signal,subprocess,sys,time,traceback
from pathlib import Path
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def enc(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def put(p,v):
 b=v if isinstance(v,bytes)else enc(v)
 with p.open("xb")as f:f.write(b);f.flush();os.fsync(f.fileno())
 assert p.read_bytes()==b
 return dict(path=str(p),**pin(b))
assert sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode
assert len(sys.argv)==3
b=Path(sys.argv[1]).read_bytes();assert pin(b)["sha256"]==sys.argv[2];q=json.loads(b)
assert q["schema"]=="r47.query96.unroll.original65.preparation-launch.v1"and q["timeout_seconds"]==180 and q["address_space_limit_bytes"]==2147483648 and q["cgroup_limit_claimed"]is False
for e in(q["controller"],q["inputs"]):assert pin(Path(e["path"]).read_bytes())=={k:e[k]for k in("bytes","sha256")}
code=Path(q["controller"]["path"]).read_bytes();ast.parse(code);compile(code,q["controller"]["path"],"exec")
out=Path(q["output"]);assert not out.exists();out.mkdir(parents=True)
assert json.loads(Path(q["inputs"]["path"]).read_bytes())["output"]==q["result_output"]
cmd=["/usr/bin/python3","-I","-S","-B",q["controller"]["path"],"--bundle",q["inputs"]["path"],"--bundle-sha256",q["inputs"]["sha256"]]
req=dict(command=cmd,cwd="/home/qq/HeptaTorch-work",env={"PATH":"/usr/bin:/bin","LC_ALL":"C.UTF-8","PYTHONHASHSEED":"0"},timeout_seconds=180,address_space_limit_bytes=2147483648,cgroup_limit_claimed=False,controller=q["controller"],inputs=[q["inputs"]],SOURCE_executed=False,model_executed=False,native_executed=False)
rp=put(out/"REQUEST.json",req);so=out/"stdout.log";se=out/"stderr.log";started=time.monotonic();p=None;error=None;timeout=False
def limits():resource.setrlimit(resource.RLIMIT_AS,(2147483648,2147483648))
try:
 with so.open("xb")as stdout,se.open("xb")as stderr:
  p=subprocess.Popen(cmd,cwd=req["cwd"],env=req["env"],stdin=subprocess.DEVNULL,stdout=stdout,stderr=stderr,start_new_session=True,preexec_fn=limits)
  try:p.wait(timeout=180)
  except subprocess.TimeoutExpired:timeout=True;os.killpg(p.pid,signal.SIGKILL);p.wait(timeout=10)
  stdout.flush();stderr.flush();os.fsync(stdout.fileno());os.fsync(stderr.fileno())
except BaseException as e:
 error=dict(type=type(e).__name__,text=str(e),traceback=traceback.format_exc())
 if p is not None and p.poll()is None:os.killpg(p.pid,signal.SIGKILL);p.wait(timeout=10)
r=dict(schema="r47.query96.unroll.original65.preparation-actual.v1",request=rp,exit_code=None if p is None else p.returncode,pid=None if p is None else p.pid,elapsed_seconds=time.monotonic()-started,timed_out=timeout,error=error,output_complete=p is not None and p.poll()is not None,streams={x.name:dict(path=str(x),**pin(x.read_bytes()))for x in(so,se)},SOURCE_executed=False,model_executed=False,native_executed=False,compiler_executed=False,Torch_executed=False,cgroup_limit_claimed=False)
ap=put(out/"ACTUAL.json",r);print(json.dumps(dict(actual=ap,exit_code=r["exit_code"],streams=r["streams"]),sort_keys=True),flush=True)
raise SystemExit(0 if r["exit_code"]==0 and not timeout and error is None else 1)
