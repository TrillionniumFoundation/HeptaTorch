import ast,hashlib,json,os,resource,signal,sys,time,types
from pathlib import Path
def need(v,m):
 if not v:raise ValueError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def ident(r):return {k:r[k]for k in("bytes","sha256")}
def unique(items):
 d={}
 for k,v in items:need(k not in d,"duplicate JSON key");d[k]=v
 return d
def parse(b):return json.loads(b,object_pairs_hook=unique)
def enc(x):return(json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def whole(r):
 b=r["whole_utf8"].encode();need(pin(b)==ident(r),"whole inverse side");return b
def inverse(x,expected):
 a,b=whole(x["before"]),whole(x["after"]);need(b==expected,"exact candidate")
 v=a;positions=[]
 for e in x["edits"]:
  f,t=e["before"].encode(),e["after"].encode()
  need(v.count(f)==1 and pin(v)==e["whole_before"],"unique whole forward")
  at=v.index(f);need(at==e["offset"],"exact offset");positions.append(at)
  v=v[:at]+t+v[at+len(f):];need(pin(v)==e["whole_after"],"whole forward output")
 need(v==b,"whole forward")
 for e,at in reversed(list(zip(x["edits"],positions))):
  f,t=e["before"].encode(),e["after"].encode();need(v[at:at+len(t)]==t,"reverse span")
  v=v[:at]+f+v[at+len(t):];need(pin(v)==e["whole_before"],"whole reverse")
 need(v==a,"entire inverse")
 return dict(before=pin(a),after=pin(b),edits=len(positions))
def metadata(x,expected,key):
 a,b=whole(x["before"]),whole(x["after"]);need(b==expected,"whole metadata after")
 before,restored=parse(a),parse(b)
 for field in x[key]:
  parts=field.split("/");old,current=before,restored
  for k in parts[:-1]:old,current=old[k],current[k]
  if parts[-1]in old:current[parts[-1]]=old[parts[-1]]
  else:current.pop(parts[-1])
 need(enc(restored)==enc(before),"only declared complete metadata fields")
 return dict(before=pin(a),after=pin(b),fields=x[key])
def put(p,b):
 with p.open("xb")as f:f.write(b);f.flush();os.fsync(f.fileno())
 need(p.read_bytes()==b,"whole new file readback");return dict(path=str(p),**pin(b))
def module(name,b):
 ast.parse(b);m=types.ModuleType(name);m.__file__=name;exec(compile(b,name,"exec"),m.__dict__);return m

import re,stat,traceback,zlib
ROOT=Path("/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1")
CONTROLS=ROOT/"r56-current110-source147-original32-controls-v1"
EXECUTOR={'path': '/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r56-current110-source147-original32-controls-v1/EXECUTOR.source147.py', 'bytes': 35209, 'sha256': 'cc9ef01a0170cd3ad9e723bb4a04c60ddccb7de27316cb5f558e4e581c9740c3'}
BUDGET=dict(cpu_seconds=900,alarm_seconds=1200,timeout_seconds=1210,memory_max_bytes=2147483648)
EXPECTED_STATUS="PASS_ALL32_ORIGINAL_CONTROLS_WITH_GENUINE_COMPLETE_POSITIVE"
READS={}
READ_CALLS=0
def validate_request(q):
 need(type(q)is dict and set(q)=={"schema","ready","driver","executor_request","output","resource"},"closed original32 caller request")
 need(q["schema"]=="r47.source-original65.original32-caller.v1"and q["ready"]is True,"genuine bound original32 caller required before any read")
 need(q["resource"]==BUDGET,"fixed finite caller verification budget")
 for name in("driver","executor_request"):
  r=q[name];need(type(r)is dict and set(r)=={"path","bytes","sha256"}and type(r["path"])is str and type(r["bytes"])is int and r["bytes"]>=0 and type(r["sha256"])is str and re.fullmatch("[0-9a-f]{64}",r["sha256"])is not None,"whole caller input row")
 need(q["driver"]["path"]==str(CONTROLS/"RUN_ORIGINAL32.py"),"exact installed caller")
 p=Path(q["output"]);need(p.parent==ROOT and re.fullmatch(r"r56-current110-source147-original32-actual-v[1-9][0-9]*",p.name)is not None,"isolated versioned output")
 return p

def stable_read(r):
 global READ_CALLS
 need(type(r)is dict and all(k in r for k in("path","bytes","sha256")),"full source input")
 p=Path(r["path"]);need(p.is_absolute()and str(p)==r["path"]and ".."not in p.parts and type(r["bytes"])is int and r["bytes"]>=0,"absolute regular input")
 parent=os.open("/",os.O_RDONLY|os.O_DIRECTORY)
 try:
  for part in p.parts[1:-1]:
   child=os.open(part,os.O_RDONLY|os.O_DIRECTORY|os.O_NOFOLLOW,dir_fd=parent);os.close(parent);parent=child
  fd=os.open(p.name,os.O_RDONLY|os.O_NOFOLLOW|os.O_NONBLOCK,dir_fd=parent)
  try:
   before=os.fstat(fd);need(stat.S_ISREG(before.st_mode)and before.st_nlink==1 and before.st_size==r["bytes"],"whole ordinary pinned input")
   with os.fdopen(fd,"rb",closefd=False)as f:b=f.read(r["bytes"]+1)
   after=os.fstat(fd);named=os.stat(p.name,dir_fd=parent,follow_symlinks=False)
   stamp=lambda s:(s.st_dev,s.st_ino,s.st_size,s.st_mtime_ns,s.st_ctime_ns,s.st_nlink,s.st_mode,s.st_uid,s.st_gid)
   need(stamp(before)==stamp(after)==stamp(named)and pin(b)==ident(r),"whole stable input bytes and directory entry")
  finally:os.close(fd)
 finally:os.close(parent)
 prior=READS.get(r["path"]);rr=dict(path=r["path"],**pin(b))
 need(prior is None or prior["row"]==rr,"one immutable identity per physical input")
 READS[r["path"]]=dict(row=rr,calls=1 if prior is None else prior["calls"]+1);READ_CALLS+=1
 return b
def alarm_handler(_signum,_frame):raise TimeoutError("original32 finite caller wall budget")
def load_executor(raw):
 ast.parse(raw);m=types.ModuleType("_r47_original32_fixed_executor");m.__file__=EXECUTOR["path"]
 sys.modules[m.__name__]=m;exec(compile(raw,m.__file__,"exec"),m.__dict__);return m
def complete_zlib(raw):
 packed=zlib.compress(raw,1);d=zlib.decompressobj();restored=d.decompress(packed,len(raw)+1)
 need(restored==raw and d.eof and not d.unused_data and not d.unconsumed_tail and d.flush()==b"","complete result compression inverse")
 return packed

def main():
 started=time.monotonic();cpu=time.process_time()
 need(sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode and not sys.flags.optimize,"isolated caller flags")
 raw=sys.stdin.buffer.read(65537);need(len(raw)<=65536,"bounded complete caller request")
 q=parse(raw);out=validate_request(q)
 need(Path(__file__)==Path(q["driver"]["path"]),"actual caller path")
 resource.setrlimit(resource.RLIMIT_CPU,(900,900));signal.signal(signal.SIGALRM,alarm_handler);signal.alarm(1200)
 need(ROOT.is_dir()and all(not p.is_symlink()for p in(ROOT,*ROOT.parents))and not out.exists(),"ordinary root and fresh result directory")
 driver_raw=stable_read(q["driver"]);executor_raw=stable_read(EXECUTOR)
 request_raw=stable_read(q["executor_request"]);request=parse(request_raw)
 need(type(request)is dict and request.get("ready")is True,"actual executor request must be genuinely bound")
 X=load_executor(executor_raw);need(X.BINDING=={'bytes': 59030, 'sha256': '65481a9622a9c9f588db33962cbb6511c2e2eaa205c1ddd2017658306f87f6dd'},"exact current SOURCE147 binder authority")
 out.mkdir(mode=0o700)
 fixed=dict(driver=put(out/"DRIVER.py",driver_raw),executor=put(out/"EXECUTOR.py",executor_raw),caller_request=put(out/"CALLER_REQUEST.json",raw),executor_request=put(out/"EXECUTOR_REQUEST.json",request_raw))
 try:
  result=X.execute(stable_read,request)
  need(type(result)is dict and result["schema"]=="r47.source-original65.original32-executor-actual.v1","complete original executor return")
  for entry in(q["driver"],EXECUTOR,q["executor_request"]):stable_read(entry)
  need(result["source_record_resource"]==dict(timeout_seconds=180,memory_max_bytes=2147483648),"original SOURCE resource unchanged")
  result_raw=enc(result);compressed=complete_zlib(result_raw)
  complete=put(out/"COMPLETE_RESULT.json.zlib",compressed)
  passed=result["status"]==EXPECTED_STATUS
  if passed:
   need(result["executed_controls"]==result["passed_controls"]==result["original_control_count"]==32 and [x["original_control"]["id"]for x in result["controls"]]==list(range(1,33))and len(result["complete_mutation_inverses"])==32,"complete successful original population")
  report=dict(schema="r47.source-original65.original32-caller-actual.v1",status="PASS_ALL32_GENUINE_CALLER"if passed else"FAIL_ORIGINAL32_EXECUTION",executor_status=result["status"],controls_executed=result["executed_controls"],controls_passed=result["passed_controls"],complete_result=dict(compressed=complete,decoded=pin(result_raw)),fixed_artifacts=fixed,original_executor=EXECUTOR,binding=request["binding"],original_plan=request["plan"],actual_request=request["actual_request"],resource=BUDGET,cpu_limit=list(resource.getrlimit(resource.RLIMIT_CPU)),elapsed_seconds=time.monotonic()-started,cpu_seconds=time.process_time()-cpu,maximum_rss_kib=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,read_calls=READ_CALLS,complete_input_rows=[READS[p]for p in sorted(READS)],SOURCE_started=False,original65_started=False,compiler_or_native_started=False,full_SOURCE_admission=None,full3043_qualification=None,full_PyTorch_qualification=None)
  rr=put(out/"REPORT.json",enc(report));signal.alarm(0)
  print(json.dumps(dict(status=report["status"],report=rr,complete_result=complete,controls=report["controls_executed"],passed=report["controls_passed"]),sort_keys=True),flush=True)
  return 0 if passed else 2
 except BaseException as error:
  signal.alarm(0)
  failure=dict(schema="r47.source-original65.original32-caller-failure.v1",status="FAIL_ORIGINAL32_CALLER",error_type=type(error).__name__,error=str(error),traceback=traceback.format_exception(type(error),error,error.__traceback__),fixed_artifacts=fixed,resource=BUDGET,elapsed_seconds=time.monotonic()-started,cpu_seconds=time.process_time()-cpu,maximum_rss_kib=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,read_calls=READ_CALLS,complete_input_rows=[READS[p]for p in sorted(READS)],original32_qualified=False,full_SOURCE_admission=None)
  rr=put(out/"FAILURE.json",enc(failure));print(json.dumps(dict(status=failure["status"],report=rr),sort_keys=True),flush=True)
  return 2
if __name__=="__main__":raise SystemExit(main())
