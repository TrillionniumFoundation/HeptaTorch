import hashlib,json,resource,signal,sys,time,types,zlib
from pathlib import Path
resource.setrlimit(resource.RLIMIT_CPU,(5,5));resource.setrlimit(resource.RLIMIT_AS,(134217728,134217728));signal.alarm(15)
q=json.loads(sys.stdin.buffer.read())
def need(v,m):
 if not v:raise AssertionError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
r=q["original_source"];raw=Path(r["path"]).read_bytes();need(pin(raw)=={k:r[k]for k in("bytes","sha256")},"original full stable I/O")
S=types.ModuleType("_adjacent_actual7_transport_io");S.__file__=r["path"];exec(compile(raw,S.__file__,"exec"),S.__dict__)
out=Path(q["output"]);need(not out.exists(),"fresh actual7 transport");out.mkdir(parents=True)
started=time.monotonic_ns();files=[]
need(len(q["files"])==7 and len({r["path"]for r in q["files"]})==7,"seven exact original artifact paths")
for row in q["files"]:
 raw=S.read(row["path"],row);text=raw.decode();need(text.encode()==raw,"whole reversible UTF8");files.append(dict(**row,utf8=text))
package=dict(schema="r47.current47.adjacent-state-complete-seven-actual-files.v1",files=files,file_count=7,total_bytes=sum(r["bytes"]for r in files),source_artifacts_unchanged=True,SOURCE_executed=False,model_executed=False,full_SOURCE_admission=None)
packed=S.packed(out/"COMPLETE_ACTUAL7.json.zlib",package)
for row in files:need(S.read(row["path"],row)==row["utf8"].encode(),"every whole original artifact unchanged after complete transport inverse")
report=dict(schema="r47.current47.adjacent-state-actual-transport-report.v1",status="PASS_ALL7_COMPLETE_ORIGINAL_UTF8_TRANSPORT",transport=packed,files=[{k:r[k]for k in("path","bytes","sha256")}for r in files],file_count=7,total_bytes=package["total_bytes"],all_inputs_final_reread=True,elapsed_ns=time.monotonic_ns()-started,resource=dict(cpu_seconds=5,wall_seconds=15,memory_bytes=134217728),model_executed=False,SOURCE_executed=False,full_SOURCE_admission=None)
rp=S.put(out/"REPORT.json",report);print(json.dumps(dict(status=report["status"],report=rp,transport=packed),sort_keys=True),flush=True)
