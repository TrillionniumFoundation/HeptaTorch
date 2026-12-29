"""Read-only call-count definitions for the original and physical C32 sources."""
import hashlib,json,os,resource,signal,stat,sys,time,types
from pathlib import Path
resource.setrlimit(resource.RLIMIT_CPU,(15,15));resource.setrlimit(resource.RLIMIT_AS,(1073741824,1073741824));signal.alarm(60)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def read(q):
 p=Path(q["path"]);fd=os.open(p,os.O_RDONLY|os.O_NOFOLLOW)
 try:
  a=os.fstat(fd);assert stat.S_ISREG(a.st_mode)and a.st_nlink==1
  with os.fdopen(fd,"rb",closefd=False)as f:b=f.read()
  z=os.fstat(fd);assert(a.st_dev,a.st_ino,a.st_size,a.st_mtime_ns,a.st_ctime_ns)==(z.st_dev,z.st_ino,z.st_size,z.st_mtime_ns,z.st_ctime_ns)
 finally:os.close(fd)
 assert pin(b)=={k:q[k]for k in("bytes","sha256")};return b
start=time.monotonic();Q=json.load(sys.stdin);D=Path(Q["output"]);D.mkdir(parents=True,exist_ok=False)
M=json.loads(read(Q["parent_physical"]));I=json.loads(read(Q["parent_index"]));C=json.loads(read(Q["candidate_index"]));B=types.ModuleType("original_builder");B.__file__=M["source82"]["tools/current_runtime/build.py"]["path"];br=read(M["source82"]["tools/current_runtime/build.py"]);exec(compile(br,B.__file__,"exec"),B.__dict__)
rows={}
for label,source,index in(("parent",M["source82"],I),("candidate",C["source82"],C)):
 prefix="tools/current_runtime/source/";raw=read(source[prefix+"runtime.hepta"]);A=B.parse_source(raw);manifest=json.loads(read(source[prefix+"manifest.json"]))
 total=0;edges=0;per={}
 for e in manifest["units"]:
  if e["name"]in B.SUPPORT:continue
  b=read(source[prefix+e["path"]]);U=B.parse_source(b,unit=True)
  count=sum(sum(t.decode()in U["imports"]for t in B.CALL.findall(body))for body in U["definitions"].values())
  unique=sum(len(U["calls"][n]&U["imports"].keys())for n in U["definitions"])
  total+=count;edges+=unique;per[e["name"]]=dict(imported_call_occurrences=count,distinct_imported_callee_edges=unique)
 rows[label]=dict(runtime=pin(raw),reported_external_calls=index["external_calls"],all_call_instruction_occurrences=len(B.CALL.findall(raw)),distinct_function_callee_edges=sum(len(x)for x in A["calls"].values()),imported_call_occurrences=total,distinct_imported_callee_edges=edges,per_unit=per)
R=dict(schema="r47.complex32.readonly.call-count-definition-census.v1",status="PASS_EXACT_ORIGINAL_AND_CANDIDATE_COUNTS_NO_PRODUCT_MUTATION",rows=rows,original_files_unchanged=True,product_or_model_executed=False,compiler_executed=False,native_executed=False,elapsed_seconds=time.monotonic()-start,inputs=Q,limits=dict(cpu=resource.getrlimit(resource.RLIMIT_CPU),address_space=resource.getrlimit(resource.RLIMIT_AS),wall_seconds=60,cgroup_claimed=False))
b=(json.dumps(R,sort_keys=True,indent=2,allow_nan=False)+"\n").encode();p=D/"REPORT.json"
with p.open("xb")as f:f.write(b)
assert p.read_bytes()==b
print(json.dumps(dict(status=R["status"],elapsed_seconds=R["elapsed_seconds"],report=dict(path=str(p),**pin(b)),counts={k:{a:v[a]for a in("reported_external_calls","all_call_instruction_occurrences","distinct_function_callee_edges","imported_call_occurrences","distinct_imported_callee_edges")}for k,v in rows.items()}),sort_keys=True),flush=True)
