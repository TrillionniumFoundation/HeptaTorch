#!/usr/bin/env python3
"""Run only the immutable complete113 ENTRY check under original source limits."""
import hashlib,json,os,resource,signal,stat,subprocess,sys,time
from pathlib import Path
ENTRY="/home/qq/HeptaTorch-work/owner-native-capacity-on1d83-r76-v1/result-v1/ENTRY.py"
PACKAGE="/home/qq/HeptaTorch-work/owner-native-capacity-on1d83-r76-v1/result-v1/package"
EXPECTED_ENTRY={"bytes":11421,"sha256":"525b834879f8d7f7e87f56dc08a7a5a85c5416aa8dd777b054e8415c354e497d","git_blob_sha":"531c0796d28ee86bab7a71500b9b88da673f937e"}
EXPECTED_PROFILE={"bytes":99198,"sha256":"1428cebd41708ae3446b43e32e448a87c5756f84a33664f6b732ec35eb6886aa"}
OUTPUT="/home/qq/HeptaTorch-work/owner-native-capacity-on1d83-r76-v1/source-check-v1"
LIMITS={"CPU_seconds":10,"worker_wall_seconds":15,"outer_wall_seconds":20,"AS_bytes":268435456,"nice":19}

def need(x,m):
 if not x:raise ValueError(m)
def rawjson(x):return (json.dumps(x,indent=2,sort_keys=True,allow_nan=False)+"\n").encode()
def pin(b):return {"bytes":len(b),"sha256":hashlib.sha256(b).hexdigest(),"git_blob_sha":hashlib.sha1(b"blob "+str(len(b)).encode()+b"\0"+b).hexdigest()}
def physical(s):
 return {n:str(getattr(s,n)) for n in ("st_dev","st_ino","st_mode","st_nlink","st_size","st_mtime_ns","st_ctime_ns")}
def read(p,expected):
 p=Path(p);need(all(not q.is_symlink() for q in (p,*p.parents)),"symlink input")
 fd=os.open(p,os.O_RDONLY|os.O_NOFOLLOW|os.O_NONBLOCK|os.O_CLOEXEC)
 try:
  a=os.fstat(fd);need(stat.S_ISREG(a.st_mode),"regular file")
  chunks=[]
  while True:
   b=os.read(fd,65536)
   if not b:break
   chunks.append(b)
  raw=b"".join(chunks);z=os.fstat(fd)
  need(physical(a)==physical(z)==physical(p.lstat()),"input physical changed")
  actual=pin(raw);need(all(actual[k]==v for k,v in expected.items()),"input pin")
  return raw,physical(z)
 finally:os.close(fd)
def save(p,raw):
 with p.open("xb") as f:f.write(raw);f.flush();os.fsync(f.fileno())
def child_limits():
 resource.setrlimit(resource.RLIMIT_CPU,(10,10))
 resource.setrlimit(resource.RLIMIT_AS,(268435456,268435456))
 signal.alarm(15)
 current=os.getpriority(os.PRIO_PROCESS,0)
 if current<19:os.nice(19-current)

def main():
 resource.setrlimit(resource.RLIMIT_CPU,(10,10))
 resource.setrlimit(resource.RLIMIT_AS,(268435456,268435456))
 current=os.getpriority(os.PRIO_PROCESS,0)
 if current<19:os.nice(19-current)
 begin=time.monotonic();cpu0=time.process_time()
 out=Path(OUTPUT);need(not out.exists(),"create-only source check");out.mkdir()
 entry,ev=read(ENTRY,EXPECTED_ENTRY)
 profile,pv=read(Path(PACKAGE)/"PROFILE.json",EXPECTED_PROFILE)
 argv=[sys.executable,"-I","-S","-B",ENTRY,"--package",PACKAGE,"check"]
 save(out/"REQUEST.json",rawjson({"schema":"heptatorch.capacity.original-source-check-request.v1",
  "argv":argv,"cwd":str(out),"entry":EXPECTED_ENTRY,"profile":EXPECTED_PROFILE,"limits":LIMITS,
  "ENTRY_check_function_modified":False,"native_tools_executed":False}))
 child_begin=time.monotonic()
 p=subprocess.Popen(argv,cwd=str(out),stdin=subprocess.DEVNULL,stdout=subprocess.PIPE,stderr=subprocess.PIPE,
  start_new_session=True,preexec_fn=child_limits,close_fds=True)
 timed_out=False
 try:stdout,stderr=p.communicate(timeout=15)
 except subprocess.TimeoutExpired:
  timed_out=True;os.killpg(p.pid,signal.SIGKILL);stdout,stderr=p.communicate()
 child_wall=time.monotonic()-child_begin
 ru=resource.getrusage(resource.RUSAGE_CHILDREN)
 save(out/"stdout.original.bin",stdout);save(out/"stderr.original.bin",stderr)
 terminal={"schema":"heptatorch.capacity.original-source-check-terminal.v1","argv":argv,"pid":p.pid,
  "exit_code":p.returncode,"stdout_EOF":True,"stderr_EOF":True,"reaped":p.returncode is not None,
  "stdout":pin(stdout),"stderr":pin(stderr),"timed_out":timed_out,
  "child_user_CPU_seconds":ru.ru_utime,"child_system_CPU_seconds":ru.ru_stime,
  "total_child_CPU_seconds":ru.ru_utime+ru.ru_stime,"supervisor_CPU_seconds":time.process_time()-cpu0,
  "total_CPU_seconds":ru.ru_utime+ru.ru_stime+time.process_time()-cpu0,
  "child_wall_seconds":child_wall,"outer_wall_seconds":time.monotonic()-begin,
  "maxrss_KiB":ru.ru_maxrss,"limits":LIMITS,"entry_before":ev,"profile_before":pv,
  "native_tools_executed":False,"HIA_VM_executed":False}
 save(out/"TERMINAL.json",rawjson(terminal))
 need(p.returncode==0 and not timed_out and not stderr,"original ENTRY process PASS")
 need(terminal["total_CPU_seconds"]<10 and child_wall<15 and terminal["outer_wall_seconds"]<20,"original source resource bounds")
 result=json.loads(stdout)
 need(result["status"]=="PASS_COMPLETE110_SOURCE_ONLY" and result["all_inputs_unchanged"] is True,"complete original source result")
 need(result["source"]["complete_core_bodies_matched"]==4771,"all4771 whole original functions")
 need(result["source"]["functions"]==4771 and result["source"]["blocks"]==46010 and result["source"]["instructions"]==218940,"new census")
 need(read(ENTRY,EXPECTED_ENTRY)==(entry,ev) and read(Path(PACKAGE)/"PROFILE.json",EXPECTED_PROFILE)==(profile,pv),"entry/profile unchanged")
 report={"schema":"heptatorch.capacity.original-source-check-result.v1","status":"PASS_COMPLETE113_ORIGINAL_SOURCE_CHECK",
  "original_ENTRY_result":result,"ENTRY":EXPECTED_ENTRY,"profile":EXPECTED_PROFILE,"limits":LIMITS,
  "terminal":pin((out/"TERMINAL.json").read_bytes()),"input_ENTRY_and_PROFILE_unchanged":True,
  "native_tools_executed":False,"HIA_VM_executed":False,"runtime_qualified":False}
 save(out/"REPORT.json",rawjson(report))
 print(json.dumps({"status":report["status"],"REPORT":pin((out/"REPORT.json").read_bytes()),
  "TERMINAL":pin((out/"TERMINAL.json").read_bytes()),"total_CPU_seconds":terminal["total_CPU_seconds"],
  "wall_seconds":terminal["outer_wall_seconds"]},sort_keys=True))
 return 0
if __name__=="__main__":
 try:sys.exit(main())
 except Exception as e:
  print(json.dumps({"status":"FAIL","error_type":type(e).__name__,"error":str(e),"native_tools_executed":False},sort_keys=True),file=sys.stderr)
  raise
