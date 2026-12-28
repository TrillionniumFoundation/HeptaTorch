"""Bounded exact-byte preparation; never executes a model, SOURCE or native."""
import ast,hashlib,json,os,pathlib,resource,signal,subprocess,sys,time,traceback
P=pathlib.Path
REQUEST_PIN={"bytes":1098,"sha256":"d1ccd9b7a066b2f5c0749f5079df0d985001857e87faa15ae60138dee9493744"}
def need(v,m):
 if not v:raise ValueError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def enc(o):return(json.dumps(o,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def write(p,b):
 with p.open("xb")as f:f.write(b);f.flush();os.fsync(f.fileno())
 need(p.read_bytes()==b,"write readback");return dict(path=str(p),**pin(b))
def main():
 need(sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode and not sys.flags.optimize,"isolated interpreter")
 qraw=P(sys.argv[1]).read_bytes();need(pin(qraw)==REQUEST_PIN,"fixed request")
 q=json.loads(qraw);out=P(q["actual_output"]);out.mkdir(parents=True,exist_ok=False)
 write(out/"REQUEST.json",qraw)
 for label in("program","inputs"):
  row=q[label];raw=P(row["path"]).read_bytes();need(pin(raw)=={k:row[k]for k in("bytes","sha256")},"complete input "+label)
  if label=="program":ast.parse(raw.decode(),filename=row["path"]);compile(raw,row["path"],"exec",dont_inherit=True,optimize=0)
 need(q["limits"]==dict(cpu_seconds=90,address_space_bytes=2147483648,wall_seconds=120),"bounded transport limits")
 argv=["/usr/bin/python3","-I","-S","-B",q["program"]["path"],"create","--inputs",q["inputs"]["path"],"--output",q["output"]]
 env={"PATH":"/usr/bin:/bin","LC_ALL":"C.UTF-8","PYTHONHASHSEED":"0"};started=time.monotonic_ns()
 launch=dict(argv=argv,cwd=str(out),environment=env,host="desktop",limits=q["limits"],model_reexecution=False,SOURCE_execution=False,compiler_execution=False,native_execution=False)
 write(out/"LAUNCH.json",enc(launch))
 def child_limits():
  resource.setrlimit(resource.RLIMIT_CPU,(90,90));resource.setrlimit(resource.RLIMIT_AS,(2147483648,2147483648));resource.setrlimit(resource.RLIMIT_CORE,(0,0));os.setsid()
 status=None;ru=None;timed=False;failure=None
 with(out/"stdout").open("xb")as so,(out/"stderr").open("xb")as se:
  proc=subprocess.Popen(argv,cwd=out,env=env,stdin=subprocess.DEVNULL,stdout=so,stderr=se,preexec_fn=child_limits)
  def deadline(a,b):raise TimeoutError("bounded preparation 120 second wall limit")
  old=signal.signal(signal.SIGALRM,deadline);signal.setitimer(signal.ITIMER_REAL,120)
  try:pid,status,ru=os.wait4(proc.pid,0);need(pid==proc.pid,"exact child reaped")
  except BaseException as e:
   timed=isinstance(e,TimeoutError);failure=dict(type=type(e).__name__,text=str(e),traceback=traceback.format_exc())
   try:os.killpg(proc.pid,signal.SIGKILL)
   except ProcessLookupError:pass
   pid,status,ru=os.wait4(proc.pid,0)
  finally:
   signal.setitimer(signal.ITIMER_REAL,0);signal.signal(signal.SIGALRM,old);so.flush();se.flush();os.fsync(so.fileno());os.fsync(se.fileno())
  proc.returncode=os.waitstatus_to_exitcode(status)
 R=dict(schema="r47.owner196.parallel45-v3.original-proof-archive.actual.v1",status="PASS_ACTUAL_ORIGINAL_RECORDS_ARCHIVE_ONLY"if proc.returncode==0 and failure is None else"FAIL_ACTUAL_ORIGINAL_RECORDS_ARCHIVE_ONLY",host="desktop",pid=proc.pid,exit_code=proc.returncode,wait_status=status,timed_out=timed,failure=failure,elapsed_ns=time.monotonic_ns()-started,usage=dict(user_seconds=ru.ru_utime,system_seconds=ru.ru_stime,maxrss_KiB=ru.ru_maxrss),request=pin(qraw),limits=q["limits"],stdout=pin((out/"stdout").read_bytes()),stderr=pin((out/"stderr").read_bytes()),model_reexecution=False,SOURCE_execution=False,compiler_execution=False,native_execution=False)
 for label in("program","inputs"):
  row=q[label];need(pin(P(row["path"]).read_bytes())=={k:row[k]for k in("bytes","sha256")},"original control unchanged "+label)
 rp=write(out/"ACTUAL.json",enc(R));print(json.dumps(dict(status=R["status"],actual=rp),sort_keys=True),flush=True)
 return 0 if R["status"].startswith("PASS_")else 1
if __name__=="__main__":raise SystemExit(main())
