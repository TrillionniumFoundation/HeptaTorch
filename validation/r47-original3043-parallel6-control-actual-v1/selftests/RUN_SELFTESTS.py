"""Run all three process-control selftests under bounded resources."""
import hashlib,json,os,resource,signal,subprocess,sys,time,traceback
from pathlib import Path
resource.setrlimit(resource.RLIMIT_CPU,(20,20));resource.setrlimit(resource.RLIMIT_AS,(536870912,536870912))
D=Path(__file__).parent;C=D/"controls-v1";O=D/"selftests-v1"
def pin(b):return {"bytes":len(b),"sha256":hashlib.sha256(b).hexdigest()}
def enc(o):return(json.dumps(o,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def put(p,b):
 with p.open("xb")as f:f.write(b);f.flush();os.fsync(f.fileno())
 assert p.read_bytes()==b
 return dict(path=str(p),**pin(b))
def timeout(signum,frame):raise TimeoutError("45-second selftest supervisor deadline")
signal.signal(signal.SIGALRM,timeout);signal.alarm(45)
O.mkdir(exist_ok=False);start=time.monotonic();children=[];active=None;failure=None
manifest=(C/"CONTROL_MANIFEST.json").read_bytes();M=json.loads(manifest)
try:
 for name,p in M["files"].items():assert pin((C/name).read_bytes())==p
 for mode in("layout","success","failure"):
  argv=[sys.executable,"-I","-S","-B",str(C/"SELFTEST.py"),mode,str(O/mode)]
  t=time.monotonic();active=subprocess.Popen(argv,cwd=str(D),stdin=subprocess.DEVNULL,stdout=subprocess.PIPE,stderr=subprocess.PIPE,start_new_session=True,env={"PATH":"/usr/bin:/bin","PYTHONHASHSEED":"0"})
  pid=active.pid
  try:out,err=active.communicate(timeout=12)
  except BaseException:
   try:os.killpg(pid,signal.SIGTERM)
   except ProcessLookupError:pass
   try:out,err=active.communicate(timeout=3)
   except subprocess.TimeoutExpired:
    try:os.killpg(pid,signal.SIGKILL)
    except ProcessLookupError:pass
    out,err=active.communicate(timeout=3)
   raise
  row={"mode":mode,"argv":argv,"pid":pid,"exit_code":active.returncode,"elapsed_seconds":time.monotonic()-t,"stdout":put(O/(mode+".stdout"),out),"stderr":put(O/(mode+".stderr"),err)}
  children.append(row);active=None;assert row["exit_code"]==0 and not err
  raw=(O/mode/"REPORT.json").read_bytes();r=json.loads(raw)
  assert r["all_inputs_unchanged"]and not r["native_executed"]and not r["HIA_executed"]
  row["report"]=dict(path=str(O/mode/"REPORT.json"),**pin(raw));row["status"]=r["status"]
  if mode!="layout":assert r["pool"]["maximum_live"]==6 and r["pool"]["all_direct_children_reaped"]
 for name,p in M["files"].items():assert pin((C/name).read_bytes())==p
 assert (C/"CONTROL_MANIFEST.json").read_bytes()==manifest
except BaseException as e:failure={"type":type(e).__name__,"message":str(e),"traceback":traceback.format_exc()}
finally:
 signal.alarm(0)
 if active is not None:
  try:os.killpg(active.pid,signal.SIGKILL)
  except ProcessLookupError:pass
  active.wait(timeout=3)
result={"schema":"r47.parallel6.selftest-supervisor-actual.v1","status":"PASS_THREE_COMPLETE_CONTROL_TESTS"if failure is None else"FAIL_SELFTEST","failure":failure,"elapsed_seconds":time.monotonic()-start,"limits":{"cpu_seconds":20,"memory_bytes":536870912,"wall_seconds":45},"source":dict(path=__file__,**pin(Path(__file__).read_bytes())),"control_manifest":dict(path=str(C/"CONTROL_MANIFEST.json"),**pin(manifest)),"children":children,"native_executed":False,"HIA_executed":False,"all_source_cold_native_qualification":None}
rp=put(O/"ACTUAL.json",enc(result));print(json.dumps({"status":result["status"],"report":rp},sort_keys=True),flush=True)
raise SystemExit(0 if failure is None else 1)
