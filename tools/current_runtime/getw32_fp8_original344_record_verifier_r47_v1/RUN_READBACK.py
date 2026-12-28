"""Supervise complete record-only verification under explicit POSIX limits; no native execution."""
import ast,hashlib,json,os,resource,signal,stat,subprocess,sys,time,traceback
from pathlib import Path
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def enc(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def read(e):
 p=Path(e["path"]);assert p.is_absolute()and not any(x.is_symlink()for x in(p,*p.parents))
 with p.open("rb")as f:
  a=os.fstat(f.fileno());assert stat.S_ISREG(a.st_mode)and a.st_nlink==1;b=f.read();z=os.fstat(f.fileno())
 assert all(getattr(a,k)==getattr(z,k)==getattr(p.lstat(),k)for k in("st_dev","st_ino","st_size","st_mtime_ns","st_ctime_ns"))
 assert pin(b)=={k:e[k]for k in("bytes","sha256")};return b
def put(p,v):
 b=v if isinstance(v,bytes)else enc(v)
 with p.open("xb")as f:f.write(b);f.flush();os.fsync(f.fileno())
 assert p.read_bytes()==b;return dict(path=str(p),**pin(b))
def main():
 q=json.loads(sys.argv[1]);out=Path(q["output"]);out.mkdir(parents=True,exist_ok=False)
 source=read(q["controller"]);config=read(q["config"]);inverse=json.loads(read(q["inverse"]))
 assert inverse["whole_after_utf8"].encode()==source
 before=read(inverse["before"]);assert inverse["whole_before_utf8"].encode()==before
 value=before.decode()
 for edit in inverse["exact_edits"]:
  assert value.count(edit["before"])==1;value=value.replace(edit["before"],edit["after"],1)
 assert value.encode()==source
 for edit in reversed(inverse["exact_edits"]):
  assert value.count(edit["after"])==1;value=value.replace(edit["after"],edit["before"],1)
 assert value.encode()==before
 ast.parse(source);compile(source,q["controller"]["path"],"exec")
 command=["/usr/bin/python3","-I","-S","-B",q["controller"]["path"],q["config"]["path"],q["config"]["sha256"]]
 request=dict(schema="r47.original344.record-readback-request.v1",command=command,cwd="/home/qian-qi/HeptaTorch-work",env={"PATH":"/usr/bin:/bin","LC_ALL":"C.UTF-8","PYTHONHASHSEED":"0"},timeout_seconds=600,address_space_limit_bytes=4294967296,cgroup_limit_claimed=False,controller=q["controller"],config=q["config"],inverse=q["inverse"],native_executed=False,Torch_executed=False)
 rq=put(out/"REQUEST.json",request);so=out/"stdout.log";se=out/"stderr.log";started=time.monotonic();p=None;timeout=False;error=None
 def limits():resource.setrlimit(resource.RLIMIT_AS,(4294967296,4294967296))
 try:
  with so.open("xb")as stdout,se.open("xb")as stderr:
   p=subprocess.Popen(command,cwd=request["cwd"],env=request["env"],stdin=subprocess.DEVNULL,stdout=stdout,stderr=stderr,start_new_session=True,preexec_fn=limits)
   try:p.wait(timeout=600)
   except subprocess.TimeoutExpired:
    timeout=True;os.killpg(p.pid,signal.SIGKILL);p.wait(timeout=10)
   stdout.flush();stderr.flush();os.fsync(stdout.fileno());os.fsync(stderr.fileno())
 except BaseException as e:error=dict(type=type(e).__name__,text=str(e),traceback=traceback.format_exc())
 result=dict(schema="r47.original344.record-readback-actual.v1",request=rq,exit_code=None if p is None else p.returncode,pid=None if p is None else p.pid,elapsed_seconds=time.monotonic()-started,timed_out=timeout,error=error,output_complete=p is not None and p.poll()is not None,streams={f.name:dict(path=str(f),**pin(f.read_bytes()))for f in(so,se)if f.is_file()},native_executed=False,Torch_executed=False,cgroup_limit_claimed=False)
 ap=put(out/"ACTUAL.json",result);print(json.dumps(dict(actual=ap,exit_code=result["exit_code"],streams=result["streams"]),sort_keys=True),flush=True)
 return 0 if result["exit_code"]==0 and not timeout and error is None else 1
if __name__=="__main__":raise SystemExit(main())
