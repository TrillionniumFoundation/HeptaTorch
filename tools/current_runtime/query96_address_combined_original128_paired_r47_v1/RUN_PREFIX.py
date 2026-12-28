"""Bounded read-only complete-prefix supervisor; original native runs are separate."""
import ast,hashlib,json,os,resource,signal,stat,subprocess,sys,time,traceback
from pathlib import Path
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def enc(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def read(e):
 p=Path(e["path"]);assert p.is_absolute()and not any(x.is_symlink()for x in(p,*p.parents))
 with p.open("rb")as f:
  a=os.fstat(f.fileno());assert stat.S_ISREG(a.st_mode)and a.st_nlink==1;b=f.read();z=os.fstat(f.fileno())
 assert all(getattr(a,k)==getattr(z,k)==getattr(p.stat(),k)for k in("st_dev","st_ino","st_size","st_mtime_ns","st_ctime_ns"))
 assert pin(b)=={k:e[k]for k in("bytes","sha256")};return b
def put(p,b):
 if not isinstance(b,bytes):b=enc(b)
 with p.open("xb")as f:f.write(b);f.flush();os.fsync(f.fileno())
 assert p.read_bytes()==b;return dict(path=str(p),**pin(b))
assert sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode and not sys.flags.optimize
assert len(sys.argv)==3
raw=Path(sys.argv[1]).read_bytes();assert pin(raw)["sha256"]==sys.argv[2];q=json.loads(raw)
assert q["schema"]=="r47.original128.diagnostic-prefix-launch.v1"
assert q["timeout_seconds"]==600 and q["address_space_limit_bytes"]==4294967296 and q["cgroup_limit_claimed"]is False
assert {k:q["controller"][k]for k in("bytes","sha256")}=={"bytes":6999,"sha256":"36ef0c2c387d17b566f73f06e5f59d90741eb4452e98f3666d5257a5d29e1dd7"}
controller=read(q["controller"]);ast.parse(controller);compile(controller,q["controller"]["path"],"exec")
assert {k:q["interpreter"][k]for k in("bytes","sha256")}=={"bytes":31062600,"sha256":"4a1fe4df3f608f79f79d2f18693ba4440eca4998cf9806b480e48c84a6fc5b6d"}
read(q["interpreter"]);read(q["request"])
out=Path(q["output"]);assert not out.exists();out.mkdir(parents=True)
command=[q["interpreter"]["path"],"-I","-S","-B",q["controller"]["path"],q["request"]["path"],q["request"]["sha256"],q["prefix_output"]]
request=dict(schema="r47.original128.diagnostic-prefix-process-request.v1",command=command,cwd="/home/qq/HeptaTorch-work",env={"PYTHONHASHSEED":"0"},timeout_seconds=600,address_space_limit_bytes=4294967296,cgroup_limit_claimed=False,controller=q["controller"],inputs=[q["request"],q["interpreter"]],native_executed=False,Torch_executed=False)
rp=put(out/"REQUEST.json",request);so=out/"stdout.log";se=out/"stderr.log"
started=time.monotonic();p=None;failure=None;timeout=False
def limits():resource.setrlimit(resource.RLIMIT_AS,(4294967296,4294967296))
try:
 with so.open("xb")as stdout,se.open("xb")as stderr:
  p=subprocess.Popen(command,cwd=request["cwd"],env=request["env"],stdin=subprocess.DEVNULL,stdout=stdout,stderr=stderr,start_new_session=True,preexec_fn=limits)
  try:p.wait(timeout=600)
  except subprocess.TimeoutExpired:timeout=True;os.killpg(p.pid,signal.SIGKILL);p.wait(timeout=10)
  stdout.flush();stderr.flush();os.fsync(stdout.fileno());os.fsync(stderr.fileno())
except BaseException as e:
 failure=dict(type=type(e).__name__,text=str(e),traceback=traceback.format_exc())
 if p is not None and p.poll()is None:os.killpg(p.pid,signal.SIGKILL);p.wait(timeout=10)
R=dict(schema="r47.original128.diagnostic-prefix-process-actual.v1",request=rp,exit_code=None if p is None else p.returncode,pid=None if p is None else p.pid,elapsed_seconds=time.monotonic()-started,timed_out=timeout,error=failure,output_complete=p is not None and p.poll()is not None,streams={x.name:dict(path=str(x),**pin(x.read_bytes()))for x in(so,se)if x.is_file()},native_executed=False,Torch_executed=False,compiler_executed=False,cgroup_limit_claimed=False)
ap=put(out/"ACTUAL.json",R);print(json.dumps(dict(actual=ap,exit_code=R["exit_code"],streams=R["streams"]),sort_keys=True),flush=True)
raise SystemExit(0 if R["exit_code"]==0 and not timeout and failure is None else 1)
