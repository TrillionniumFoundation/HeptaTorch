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

import stat,traceback
ROOT=Path("/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1")
DRIVER_PATH=ROOT/"SOURCE_V5_ARCHIVE_REFERENCE_CONTROLS_DRIVER.v1.py"
OUTPUT=ROOT/"source-v5-archive-reference-controls-actual-v1"
BUDGET=dict(cpu_seconds=15,alarm_seconds=30,timeout_seconds=35,memory_max_bytes=536870912)
FIXED={"binder":{"path":"/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/PAGE_CURSOR_SOURCE_COLD_BINDING.ai-v5-archive-reference-v1.py","bytes":42806,"sha256":"4c6c13a6966a7af403652281ad6c18e5851ef8cdaa33d418af323e8bae095abe"},"controls":{"path":"/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/SOURCE_V5_ARCHIVE_REFERENCE_CONTROLS.v1.py","bytes":8898,"sha256":"4b277d10040129d35c1edcf5c96faecc8e6d0e3917d74824980b8abd667e081f"},"guard":{"path":"/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/SOURCE_V5_GENUINE_COLLECTOR_NO_EFFECTS.v1.py","bytes":2346,"sha256":"54d6a17ddb6eb8eecb42214a22210879580892cd471206210059ac0ecd998ca9"},"archive":{"bytes":1802,"path":"/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/ai-current-source-inputs-v1/logical/home/qian-qi/HeptaTorch-work/r47-complex-real-export-copy-format-source-precision-v1/controls-v5a-prep2/model_records/HANDOFF.json","sha256":"44b1793699486abee5ce3e337a151bb249b050837050004e2bd1a5610632a60a"}}
READS={}
READ_CALLS=0
def validate_request(q):
 need(type(q)is dict and set(q)=={"schema","ready","driver","binder","controls","guard","archive","output","resource"},"closed actual archive classification request")
 need(q["schema"]=="r47.source-v5.archive-reference-controls-caller.v1"and q["ready"]is True,"actual frozen classification controls")
 need(q["resource"]==BUDGET and q["output"]==str(OUTPUT),"fixed original metadata-control budget and fresh output")
 need(q["driver"]["path"]==str(DRIVER_PATH),"fixed installed classifier caller")
 for name in FIXED:need(q[name]==FIXED[name],"whole actual fixed "+name)
 return OUTPUT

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
def alarm_handler(_signum,_frame):raise TimeoutError("archive reference controls finite wall budget")
def main():
 started=time.monotonic();cpu=time.process_time()
 need(sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode and not sys.flags.optimize,"isolated controls")
 request_raw=sys.stdin.buffer.read(65537);need(len(request_raw)<=65536,"bounded complete request")
 q=parse(request_raw);out=validate_request(q)
 need(Path(__file__)==DRIVER_PATH and ROOT.is_dir()and all(not p.is_symlink()for p in(ROOT,*ROOT.parents))and not out.exists(),"ordinary actual caller and new output")
 resource.setrlimit(resource.RLIMIT_CPU,(15,15));signal.signal(signal.SIGALRM,alarm_handler);signal.alarm(30)
 raw={name:stable_read(q[name])for name in("driver","binder","controls","guard","archive")}
 B=module("_r47_fixed_archive_reference_binder",raw["binder"]);X=module("_r47_archive_reference_method_controls",raw["controls"]);G=module("_r47_original_no_effects",raw["guard"])
 out.mkdir(mode=0o700);fixed={}
 for name in raw:fixed[name]=put(out/(name+".original"),raw[name])
 fixed["request"]=put(out/"REQUEST.json",request_raw)
 guard=G.NoEffects();result=None
 try:
  with guard:
   result=X.verify(B,raw["archive"],q["archive"])
   need(result["status"]=="PASS_FIXED_ARCHIVE_REFERENCE_METHOD_CONTROLS_ONLY"and result["positive_count"]==5 and result["negative_count"]==36,"all targeted original-method controls")
   for name in raw:need(stable_read(q[name])==raw[name],"whole final original control inputs unchanged")
  need(not guard.events and guard.stdout.getvalue()==guard.stderr.getvalue()=="","no method side effects or unbound output")
  proof=put(out/"COMPLETE_PROOF.json",enc(result))
  report=dict(schema="r47.source-v5.archive-reference-controls-actual.v1",status="PASS_FIXED_ARCHIVE_REFERENCE_METHOD_CONTROLS_ONLY",positive_count=5,negative_count=36,complete_proof=proof,fixed_inputs=fixed,
   resource=BUDGET,cpu_limit=list(resource.getrlimit(resource.RLIMIT_CPU)),elapsed_seconds=time.monotonic()-started,cpu_seconds=time.process_time()-cpu,maximum_rss_kib=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,
   read_calls=READ_CALLS,complete_input_rows=[READS[p]for p in sorted(READS)],original_guard_events=guard.events,
   SOURCE_executed=False,binder_verify_executed=False,collector_executed=False,original32_executed=False,full_SOURCE_admission=None)
  rr=put(out/"REPORT.json",enc(report));signal.alarm(0)
  print(json.dumps(dict(status=report["status"],report=rr,proof=proof),sort_keys=True),flush=True);return 0
 except BaseException as error:
  signal.alarm(0);partial=[];tb=error.__traceback__
  while tb is not None:
   if tb.tb_frame.f_code is X.verify.__code__:partial.append({k:tb.tb_frame.f_locals[k]for k in("positive","negative","delegations")if k in tb.tb_frame.f_locals})
   tb=tb.tb_next
  failure=dict(schema="r47.source-v5.archive-reference-controls-failure.v1",status="FAIL_ARCHIVE_REFERENCE_METHOD_CONTROLS",error_type=type(error).__name__,error=str(error),traceback=traceback.format_exception(type(error),error,error.__traceback__),
   fixed_inputs=fixed,partial_complete_control_records=partial,original_guard_events=guard.events,
   stdout=guard.stdout.getvalue()if hasattr(guard,"stdout")else None,stderr=guard.stderr.getvalue()if hasattr(guard,"stderr")else None,
   read_calls=READ_CALLS,complete_input_rows=[READS[p]for p in sorted(READS)],resource=BUDGET,full_SOURCE_admission=None)
  rr=put(out/"FAILURE.json",enc(failure));print(json.dumps(dict(status=failure["status"],report=rr),sort_keys=True),flush=True);return 1
if __name__=="__main__":raise SystemExit(main())
