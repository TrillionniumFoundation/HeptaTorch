"""Read-only original-parser imported-call census for the fixed e09 endpoint."""
import ast,collections,hashlib,json,os,resource,signal,stat,sys,time,traceback,types
from pathlib import Path
resource.setrlimit(resource.RLIMIT_CPU,(15,15))
resource.setrlimit(resource.RLIMIT_AS,(536870912,536870912))
signal.alarm(30)
def need(v,m):
 if not v:raise AssertionError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def enc(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def unique(rows):
 d={}
 for k,v in rows:
  need(k not in d,"unique JSON key");d[k]=v
 return d
def parse(b):return json.loads(b,object_pairs_hook=unique)
watched={}
def read(e):
 p=Path(e["path"]);need(p.is_absolute()and not any(x.is_symlink()for x in(p,*p.parents)),"ordinary input")
 with p.open("rb")as f:
  a=os.fstat(f.fileno());need(stat.S_ISREG(a.st_mode)and a.st_nlink==1,"regular single-link");raw=f.read();z=os.fstat(f.fileno())
 c=p.lstat();need(all(getattr(a,k)==getattr(z,k)==getattr(c,k)for k in("st_dev","st_ino","st_size","st_mtime_ns","st_ctime_ns")),"stable full read")
 need(pin(raw)=={k:e[k]for k in("bytes","sha256")},"full fixed input pin")
 watched[str(p)]=dict(**pin(raw),dev=a.st_dev,ino=a.st_ino,mtime_ns=a.st_mtime_ns,ctime_ns=a.st_ctime_ns)
 return raw
def put(p,raw):
 need(not any(x.is_symlink()for x in(p,*p.parents)),"ordinary output")
 p.parent.mkdir(parents=True,exist_ok=True)
 with p.open("xb")as f:f.write(raw);f.flush();os.fsync(f.fileno())
 need(p.read_bytes()==raw,"complete durable readback");return dict(path=str(p),**pin(raw))
need(sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode and not sys.flags.optimize,"isolated census")
Q=parse(sys.argv[1]);out=Path(Q["output"]);out.mkdir(parents=True,exist_ok=False)
put(out/"CONTROLLER.py",sys.orig_argv[-2].encode());put(out/"REQUEST.raw.json",sys.argv[1].encode())
start=time.time_ns();cpu=time.process_time_ns();error=None;result={}
try:
 I=parse(read(Q["current_index"]));P=parse(read(Q["parent_index"]));BQ=parse(read(Q["original_build_request"]))
 need(BQ["source_index"]==Q["parent_index"]and I["original_index"]==Q["parent_index"],"exact parent")
 br=read(Q["builder"]);need(pin(br)==dict(bytes=18797,sha256="7cf056553670ee4c179e449dcfd91cea7c69f8e90ca5ded85a67c6f9c776cd46"),"original builder")
 ast.parse(br);M=types.ModuleType("_e09_call_census_original_builder");M.__file__=Q["builder"]["path"];exec(compile(br,M.__file__,"exec"),M.__dict__)
 need(M.LIMITS==Q["limits"]and len(M.LIMITS)==14,"all original limits")
 mr="tools/current_runtime/source/manifest.json";CM=parse(read(I["source82"][mr]));PM=parse(read(P["source82"][mr]))
 need(len(CM["units"])==len(PM["units"])==64,"all64 unit population")
 need([x["name"]for x in CM["units"]]==[x["name"]for x in PM["units"]],"same original64 ordered units")
 def counts(u):
  rows={}
  for name,body in u["definitions"].items():
   targets=[x.decode("ascii")for x in M.CALL.findall(body)]
   need(len(targets)==body.count(b" = call("),"every original CALL occurrence")
   external=sum(t in u["imports"]for t in targets)
   rows[name]=dict(body=pin(body),all_calls=len(targets),imported_calls=external,local_calls=len(targets)-external,targets=dict(sorted(collections.Counter(targets).items())))
  return dict(imports=sorted(u["imports"]),all_calls=sum(x["all_calls"]for x in rows.values()),imported_calls=sum(x["imported_calls"]for x in rows.values()),local_calls=sum(x["local_calls"]for x in rows.values()),functions=rows)
 units=[];changed_functions=[];function_bodies={}
 for ce,pe in zip(CM["units"],PM["units"]):
  need(ce["path"]==pe["path"],"same logical unit path")
  name=ce["name"];key="tools/current_runtime/source/"+ce["path"];a=I["source82"][key];z=P["source82"][key]
  cr=read(a);cu=M.parse_source(cr,unit=True);same=pin(cr)=={k:z[k]for k in("bytes","sha256")}
  pr=cr if same else read(z);pu=cu if same else M.parse_source(pr,unit=True)
  need(pin(cr)["sha256"]==ce["sha256"]and pin(pr)["sha256"]==pe["sha256"],"whole manifest unit pins")
  need(set(cu["definitions"])==set(pu["definitions"]),"no function population change")
  cc=counts(cu);pc=cc if same else counts(pu)
  need(cu["imports"]==pu["imports"],"all original import signatures unchanged")
  import_wire={n:[[v.hex()for v in part]for part in sig]for n,sig in cu["imports"].items()}
  need({n:tuple(tuple(bytes.fromhex(v)for v in part)for part in sig)for n,sig in import_wire.items()}==cu["imports"],"complete import signature serialization inverse")
  row=dict(name=name,current_input=a,parent_input=z,parent_bytes_reused_by_equal_full_pin=same,current={k:cc[k]for k in("all_calls","imported_calls","local_calls")},parent={k:pc[k]for k in("all_calls","imported_calls","local_calls")},imports=pin(enc(import_wire)),imports_count=len(cu["imports"]),functions=cu["functions"],imported_delta=cc["imported_calls"]-pc["imported_calls"],local_delta=cc["local_calls"]-pc["local_calls"])
  units.append(row)
  for fn,body in cu["definitions"].items():
   if body!=pu["definitions"][fn]:
    changed_functions.append(dict(name=fn,unit=key,before=pc["functions"][fn],after=cc["functions"][fn],imported_delta=cc["functions"][fn]["imported_calls"]-pc["functions"][fn]["imported_calls"],all_call_delta=cc["functions"][fn]["all_calls"]-pc["functions"][fn]["all_calls"]))
    function_bodies[fn]=(pu["definitions"][fn],body,key)
 need(set(function_bodies)=={c["function"]for c in BQ["functions"]},"exact four changed function population")
 for c in BQ["functions"]:
  before,after,key=function_bodies[c["function"]]
  need(key==c["unit"]and pin(before)=={k:c["before"][k]for k in("bytes","sha256")}and pin(after)=={k:c["after"][k]for k in("bytes","sha256")},"complete original four body identities")
  need(after.count(b" = call(")-before.count(b" = call(")==c["call_delta"],"original whole-call delta")
 totals={side:{metric:sum(u[side][metric]for u in units)for metric in("all_calls","imported_calls","local_calls")}for side in("parent","current")}
 support={side:sum(u[side]["imported_calls"]for u in units if u["name"]in M.SUPPORT)for side in("parent","current")}
 result=dict(status="PASS_READONLY_IMPORTED_CALL_CENSUS",current_index=Q["current_index"],parent_index=Q["parent_index"],current_index_claim=I["external_calls"],parent_index_claim=P["external_calls"],totals=totals,support_imported_calls=support,core_imported_calls={side:totals[side]["imported_calls"]-support[side]for side in("parent","current")},index_count_matches=totals["current"]["imported_calls"]==I["external_calls"],changed_functions=changed_functions,units=units)
except BaseException as e:error=dict(type=type(e).__name__,text=str(e),traceback=traceback.format_exc())
report=dict(**result,error=error,watched_inputs=watched,started_ns=start,finished_ns=time.time_ns(),cpu_ns=time.process_time_ns()-cpu,resources=dict(cpu_seconds=15,memory_max_bytes=536870912,alarm_seconds=30),HIA_executed=False,compiler_executed=False,native_executed=False,full_SOURCE_admission=None,machine_qualification=None)
if error is not None:report["status"]="FAIL_READONLY_IMPORTED_CALL_CENSUS"
rp=put(out/"REPORT.json",enc(report))
print(json.dumps(dict(status=report["status"],report=rp,error=error,totals=report.get("totals"),index_count_matches=report.get("index_count_matches")),sort_keys=True),flush=True)
raise SystemExit(0 if error is None else 1)
