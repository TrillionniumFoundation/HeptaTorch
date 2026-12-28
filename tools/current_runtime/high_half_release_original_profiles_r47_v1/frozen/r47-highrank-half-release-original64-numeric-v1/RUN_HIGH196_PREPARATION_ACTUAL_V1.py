import hashlib,json,os,resource,signal,stat,subprocess,sys,time,traceback
from pathlib import Path
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def enc(x):return(json.dumps(x,sort_keys=True,indent=2)+"\n").encode()
def read(e):
 p=Path(e["path"]);assert not any(x.is_symlink()for x in(p,*p.parents))
 with p.open("rb")as f:
  a=os.fstat(f.fileno());assert stat.S_ISREG(a.st_mode)and a.st_nlink==1;b=f.read();z=os.fstat(f.fileno())
 assert all(getattr(a,k)==getattr(z,k)==getattr(p.lstat(),k)for k in("st_dev","st_ino","st_size","st_mtime_ns","st_ctime_ns"))
 assert pin(b)=={k:e[k]for k in("bytes","sha256")};return b
def put(p,b):
 b=b if isinstance(b,bytes)else enc(b)
 with p.open("xb")as f:f.write(b);f.flush();os.fsync(f.fileno())
 assert p.read_bytes()==b;return dict(path=str(p),**pin(b))
def limit():resource.setrlimit(resource.RLIMIT_AS,(4294967296,4294967296))
def main():
 q=json.loads(sys.argv[1]);O=Path(q["output"]);O.mkdir(parents=True,exist_ok=False)
 for n in("python","controller","packet"):read(q[n])
 request=dict(schema="r47.original196.readonly-preparation-request.v1",executable=q["python"]["path"],args=["-I","-S","-B",q["controller"]["path"],json.dumps(q["packet"],sort_keys=True)],cwd="/home/qq/HeptaTorch-work",env={"PYTHONHASHSEED":"0"},stdin=None,timeout_seconds=600,memory_max_bytes=4294967296,memory_mechanism="POSIX_RLIMIT_AS",not_cgroup_native_execution=True)
 rp=put(O/"REQUEST.json",request);start=time.monotonic();error=None;p=None;timeout=False
 try:
  with (O/"stdout.log").open("xb")as so,(O/"stderr.log").open("xb")as se:
   p=subprocess.Popen([request["executable"],*request["args"]],stdin=subprocess.DEVNULL,stdout=so,stderr=se,cwd=request["cwd"],env=request["env"],preexec_fn=limit,start_new_session=True)
   try:p.wait(timeout=600)
   except subprocess.TimeoutExpired:
    timeout=True;os.killpg(p.pid,signal.SIGKILL);p.wait(timeout=10)
   so.flush();se.flush();os.fsync(so.fileno());os.fsync(se.fileno())
 except BaseException as e:error=dict(type=type(e).__name__,text=str(e),traceback=traceback.format_exc())
 files={n:dict(path=str(O/n),**pin((O/n).read_bytes()))for n in("stdout.log","stderr.log")if(O/n).is_file()}
 R=dict(schema="r47.original196.readonly-preparation-actual.v1",request=rp,exit_code=p.returncode if p else None,pid=p.pid if p else None,elapsed_seconds=time.monotonic()-start,timed_out=timeout,error=error,output_complete=p is not None and p.returncode is not None and len(files)==2,streams=files,native_executed=False,compiler_executed=False,Torch_executed=False)
 ap=put(O/"ACTUAL.json",R);print(json.dumps(dict(actual=ap,exit_code=R["exit_code"],streams=files),sort_keys=True),flush=True)
 return 0 if R["exit_code"]==0 and not timeout and error is None else 1
if __name__=="__main__":raise SystemExit(main())
