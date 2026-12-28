"""Run record collection and its default reader under explicit POSIX limits."""
import ast,hashlib,json,os,pathlib,resource,signal,subprocess,sys,time,traceback
ROOT=pathlib.Path("/home/qq/HeptaTorch-work/r47-ci22-compact-originals-numeric-v1")
C=ROOT/"controls-v2";A=ROOT/"actual-archive-v2";A.mkdir(parents=True,exist_ok=False)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def enc(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def put(p,b):
 p.parent.mkdir(parents=True,exist_ok=True);b=b if isinstance(b,bytes)else enc(b)
 with p.open("xb")as f:f.write(b);f.flush();os.fsync(f.fileno())
 assert p.read_bytes()==b;return dict(path=str(p),**pin(b))
def limits():
 resource.setrlimit(resource.RLIMIT_AS,(2147483648,2147483648));resource.setrlimit(resource.RLIMIT_CPU,(120,120));signal.alarm(120)
def run(name,command):
 out=A/name;out.mkdir();controller=pathlib.Path(command[4]);raw=controller.read_bytes();ast.parse(raw)
 q=dict(schema="r47.ci22.local-record-task-request.v1",name=name,command=command,cwd=str(ROOT),env={"PATH":"/usr/bin:/bin","LC_ALL":"C.UTF-8","PYTHONHASHSEED":"0"},stdin=None,timeout_seconds=120,supervisor_timeout_seconds=135,memory_max_bytes=2147483648,limit_mechanism="POSIX_RLIMIT_AS_RLIMIT_CPU_and_alarm_not_cgroup",controller=dict(path=str(controller),**pin(raw)),compiler_executed=False,native_executed=False)
 qp=put(out/"REQUEST.json",q);start=time.monotonic();p=None;timed=False;error=None
 try:
  p=subprocess.Popen(command,cwd=ROOT,env=q["env"],stdin=subprocess.DEVNULL,stdout=subprocess.PIPE,stderr=subprocess.PIPE,start_new_session=True,preexec_fn=limits)
  try:stdout,stderr=p.communicate(timeout=135)
  except subprocess.TimeoutExpired:
   timed=True;os.killpg(p.pid,signal.SIGKILL);stdout,stderr=p.communicate(timeout=10)
 except BaseException as e:
  error=dict(type=type(e).__name__,text=str(e),traceback=traceback.format_exc())
  if p is not None and p.poll()is None:os.killpg(p.pid,signal.SIGKILL);stdout,stderr=p.communicate(timeout=10)
  else:stdout,stderr=b"",b""
 actual=dict(schema="r47.ci22.actual-local-record-task.v1",name=name,request=qp,command=command,pid=p.pid if p is not None else None,supervisor_pid=os.getpid(),exit_code=p.returncode if p is not None else None,elapsed_seconds=time.monotonic()-start,supervisor_timeout=timed,error=error,output_complete=error is None,stdout=put(out/"stdout.log",stdout),stderr=put(out/"stderr.log",stderr),POSIX_limits_only=True,new_CI_execution=False,compiler_executed=False,native_executed=False)
 ap=put(out/"ACTUAL.json",actual);print(json.dumps(dict(stage=name,actual=ap,exit_code=actual["exit_code"],elapsed_seconds=actual["elapsed_seconds"]),sort_keys=True),flush=True);return actual,ap
stages=[];x,e=run("collect",["/usr/bin/python3","-I","-S","-B",str(C/"BUILD_CI22_COMPACT.py"),str(ROOT/"package-v2")]);stages.append(e)
if x["exit_code"]==0 and x["output_complete"]and not x["supervisor_timeout"]:
 x,e=run("default-reader",["/usr/bin/python3","-I","-S","-B",str(ROOT/"package-v2/VERIFY_RECORDS.py")]);stages.append(e)
ok=len(stages)==2 and x["exit_code"]==0 and x["output_complete"]and not x["supervisor_timeout"]
h=put(A/"HANDOFF.json",dict(status="PASS_CI22_COLLECTION_AND_DEFAULT_READER"if ok else"FAIL_CI22_COLLECTION_OR_DEFAULT_READER",stages=stages,new_CI_execution=False,compiler_executed=False,native_executed=False,actual_cold=None,actual_native=None))
print(json.dumps(dict(handoff=h),sort_keys=True),flush=True)
raise SystemExit(0 if ok else 1)
