import hashlib,json,os,resource,signal,stat,sys,time
from pathlib import Path
def need(x,m):
 if not x:raise AssertionError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def enc(x):return(json.dumps(x,sort_keys=True,indent=2)+"\n").encode()
def read(path):
 fd=os.open(path,os.O_RDONLY|os.O_NOFOLLOW)
 try:
  a=os.fstat(fd);need(stat.S_ISREG(a.st_mode)and a.st_nlink==1,"regular single-link exact input")
  with os.fdopen(fd,"rb",closefd=False)as f:b=f.read()
  z=os.fstat(fd);need((a.st_dev,a.st_ino,a.st_size,a.st_mtime_ns,a.st_ctime_ns)==(z.st_dev,z.st_ino,z.st_size,z.st_mtime_ns,z.st_ctime_ns),"whole stable read")
 finally:os.close(fd)
 return b
def put(p,b):
 with p.open("xb")as f:f.write(b);f.flush();os.fsync(f.fileno())
 need(read(p)==b,"whole observation output")
 return dict(path=str(p),**pin(b))
need(sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode and not sys.flags.optimize,"observer flags")
q=json.loads(sys.argv[1]);raw=read(q["launch"]["path"]);need(pin(raw)=={k:q["launch"][k]for k in("bytes","sha256")},"exact original model launch")
L=json.loads(raw);args=L["args"]
need(L["schema"]=="r47.fp8.exact-first-case-profile-child-launch.v1"and L["executable"]=="/usr/bin/python3"and L["env"]=={}and L["cwd"]=="/home/qian-qi/HeptaTorch-work","fixed isolated launch")
need(len(args)==6 and args[:4]==["-I","-S","-B","-c"]and pin(args[4].encode())==L["controller"]and pin(args[5].encode())==L["model_inputs"],"complete exact child source and declaration")
need(L["child_limits"]==dict(cpu_seconds=30,address_space_limit_bytes=1073741824,alarm_seconds=90),"unchanged original model budget")
D=Path(q["output"]);D.mkdir(exist_ok=False);put(D/"OBSERVER.py",sys.orig_argv[5].encode());put(D/"INPUTS.json",enc(q));put(D/"LAUNCH.json",raw)
started=time.time_ns();pid=os.fork()
if pid==0:
 try:os.chdir(L["cwd"]);os.execve(L["executable"],[L["executable"],*args],L["env"])
 except BaseException as error:print(json.dumps(dict(phase="child-exec-failure",type=type(error).__name__,message=str(error))),flush=True);os._exit(126)
# These apply only to the observer after fork. Child code retains its original limits.
resource.setrlimit(resource.RLIMIT_CPU,(5,5));resource.setrlimit(resource.RLIMIT_AS,(536870912,536870912));signal.alarm(120)
put(D/"STARTED.json",enc(dict(observer_pid=os.getpid(),child_pid=pid,started_ns=started,launch=pin(raw),child_limits=L["child_limits"])))
got,status,usage=os.wait4(pid,0);ended=time.time_ns();signal.alarm(0);need(got==pid,"same exact observed child")
rc=os.waitstatus_to_exitcode(status);artifacts={}
for name in("OBSERVED_BUDGET.json","RUN_MODEL.py","INPUTS.json","REPORT.json","FAILURE.json"):
 path=Path(L["child_output"])/name
 if path.is_file():b=read(path);artifacts[name]=dict(path=str(path),**pin(b))
if "OBSERVED_BUDGET.json"in artifacts:
 budget=json.loads(read(artifacts["OBSERVED_BUDGET.json"]["path"]));need(budget["pid"]==pid and budget["cpu_limit"]==[30,30]and budget["address_space_limit"]==[1073741824,1073741824],"actual exact original child limits")
if rc==0:
 need("REPORT.json"in artifacts and"OBSERVED_BUDGET.json"in artifacts,"complete successful original model and budget")
 rr=json.loads(read(artifacts["REPORT.json"]["path"]));need(rr["status"]=="COMPLETED_DECLARED_PARTIAL_PERFORMANCE_OBSERVATION_ONLY"and rr["completed_original_cases"]==1 and rr["original_case_target"]==4 and rr["completed_four_case_model"]is False and rr["source_gate_executed"]is False and rr["compiler_executed"]is False and rr["native_executed"]is False,"only exact declared partial diagnostic")
r=dict(schema="r47.fp8-first-case-profile-budget-wait4-observation.v1",observer_pid=os.getpid(),child_pid=pid,started_ns=started,finished_ns=ended,launch=q["launch"],child_exit_code=rc,raw_wait_status=status,signal=os.WTERMSIG(status)if os.WIFSIGNALED(status)else None,ru_utime_seconds=usage.ru_utime,ru_stime_seconds=usage.ru_stime,ru_maxrss_linux_kib=usage.ru_maxrss,ru_minflt=usage.ru_minflt,ru_majflt=usage.ru_majflt,ru_nvcsw=usage.ru_nvcsw,ru_nivcsw=usage.ru_nivcsw,observed_on_platform=sys.platform,child_limits=L["child_limits"],observer_limits=dict(cpu_seconds=5,address_space_limit_bytes=536870912,alarm_seconds=120),child_artifacts=artifacts,source_gate_executed=False,compiler_executed=False,native_executed=False)
rp=put(D/"WAIT4.json",enc(r));print(json.dumps(dict(phase="complete_original_budget_observation",child_exit_code=rc,record=rp,ru_utime_seconds=usage.ru_utime,ru_stime_seconds=usage.ru_stime,ru_maxrss_linux_kib=usage.ru_maxrss),sort_keys=True),flush=True)
sys.exit(0 if rc==0 else 1)
