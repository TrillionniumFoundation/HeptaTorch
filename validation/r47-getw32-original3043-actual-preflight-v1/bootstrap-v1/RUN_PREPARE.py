"""Materialize frozen full3043 controls with bounded POSIX resources; do not execute native."""
import ast,hashlib,json,os,pathlib,resource,signal,subprocess,sys,time,traceback
P=pathlib.Path
def pin(b):return {"bytes":len(b),"sha256":hashlib.sha256(b).hexdigest()}
def enc(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def write(p,b):
 with p.open("xb")as f:f.write(b);f.flush();os.fsync(f.fileno())
 assert p.read_bytes()==b
 return {"path":str(p),**pin(b)}
def main():
 raw=P(sys.argv[1]).read_bytes();assert hashlib.sha256(raw).hexdigest()==sys.argv[2];q=json.loads(raw)
 out=P(q["output"]);out.mkdir(parents=True,exist_ok=False);e=q["controller"];source=P(e["path"]).read_bytes();assert pin(source)=={k:e[k]for k in("bytes","sha256")};ast.parse(source);compile(source,e["path"],"exec")
 for row in q["inputs"]:
  b=P(row["path"]).read_bytes();assert pin(b)=={k:row[k]for k in("bytes","sha256")},row["path"]
 request={"schema":"r47.getw32-full3043-control-preparation-process-request.v1","command":["/usr/bin/python3","-I","-S","-B",e["path"]]+q["arguments"],"cwd":"/home/qq/HeptaTorch-work","env":{"PATH":"/usr/bin:/bin","LC_ALL":"C.UTF-8","PYTHONHASHSEED":"0"},"timeout_seconds":180,"address_space_limit_bytes":2147483648,"cgroup_limit_claimed":False,"controller":e,"inputs":q["inputs"],"native_executed":False,"Torch_executed":False}
 re=write(out/"REQUEST.json",enc(request));so=out/"stdout.log";se=out/"stderr.log";started=time.monotonic();p=None;error=None;timeout=False
 def limits():resource.setrlimit(resource.RLIMIT_AS,(2147483648,2147483648))
 try:
  with so.open("xb")as stdout,se.open("xb")as stderr:
   p=subprocess.Popen(request["command"],cwd=request["cwd"],env=request["env"],stdin=subprocess.DEVNULL,stdout=stdout,stderr=stderr,start_new_session=True,preexec_fn=limits)
   try:p.wait(timeout=180)
   except subprocess.TimeoutExpired:timeout=True;os.killpg(p.pid,signal.SIGKILL);p.wait(timeout=10)
   stdout.flush();stderr.flush();os.fsync(stdout.fileno());os.fsync(stderr.fileno())
 except BaseException as e:
  error={"type":type(e).__name__,"text":str(e),"traceback":traceback.format_exc()}
  if p is not None and p.poll()is None:
   os.killpg(p.pid,signal.SIGKILL);p.wait(timeout=10)
 result={"schema":"r47.getw32-full3043-control-preparation-process-actual.v1","request":re,"exit_code":None if p is None else p.returncode,"pid":None if p is None else p.pid,"elapsed_seconds":time.monotonic()-started,"timed_out":timeout,"error":error,"output_complete":p is not None and p.poll()is not None,"streams":{f.name:{"path":str(f),**pin(f.read_bytes())}for f in(so,se)if f.is_file()},"native_executed":False,"Torch_executed":False,"cgroup_limit_claimed":False}
 ae=write(out/"ACTUAL.json",enc(result));print(json.dumps({"actual":ae,"exit_code":result["exit_code"],"streams":result["streams"]},sort_keys=True),flush=True)
 return 0 if result["exit_code"]==0 and not timeout and error is None else 1
if __name__=="__main__":raise SystemExit(main())
