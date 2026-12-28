import base64,concurrent.futures,contextlib,hashlib,io,json,os,resource,signal,sys,time,types
from pathlib import Path
resource.setrlimit(resource.RLIMIT_CPU,(10,10));resource.setrlimit(resource.RLIMIT_AS,(536870912,536870912));signal.alarm(60)
def need(x,m):
 if not x:raise AssertionError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def enc(x):return(json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
Q=json.loads(sys.argv[1]);D=Path(Q["output"]);D.mkdir(exist_ok=False);P=D/"package";P.mkdir();start=time.time_ns();cpu=time.process_time_ns()
def put(p,b):
 p.parent.mkdir(parents=True,exist_ok=True)
 with p.open("xb")as f:f.write(b);f.flush();os.fsync(f.fileno())
 need(p.read_bytes()==b,"whole exact materialized record");return dict(path=str(p),**pin(b))
ar=D/"actual";ar.mkdir();put(ar/"SOURCE.py",sys.orig_argv[5].encode());put(ar/"INPUTS.json",enc(Q))
tr=Path(Q["transport"]["path"]).read_bytes();need(pin(tr)=={k:Q["transport"][k]for k in("bytes","sha256")},"whole frozen static transport")
T=json.loads(tr);need(T["schema"]=="r47.fp8-diagnostic-static-transport.v1","static transport schema")
inputs={n:s.encode()for n,s in T["files"].items()}
for r in Q["parts"]:
 b=Path(r["path"]).read_bytes();need(pin(b)=={k:r[k]for k in("bytes","sha256")},"whole original archive part");inputs["records/"+r["name"]]=b
need(set(inputs)==set(Q["files"]),"exact declared membership")
for n,b in inputs.items():need(pin(b)==Q["files"][n],"complete frozen member")
def one(n):
 p=Path(n);need(not p.is_absolute()and all(x not in (".","..")for x in p.parts),"safe relative package member");return n,put(P/p,inputs[n])
with concurrent.futures.ThreadPoolExecutor(max_workers=4)as pool:
 futures=[pool.submit(one,n)for n in inputs];created=dict(f.result()for f in futures)
need(set(created)==set(Q["files"]),"all independent original writes joined")
source=(P/"VERIFY.py").read_bytes();need(pin(source)==Q["reader"],"exact default reader")
M=types.ModuleType("fixed_diagnostic_archive_reader");M.__file__=str(P/"VERIFY.py");exec(compile(source,M.__file__,"exec"),M.__dict__)
old=sys.argv;sys.argv=[M.__file__];buf=io.StringIO()
try:
 with contextlib.redirect_stdout(buf):M.main()
finally:sys.argv=old
rr=buf.getvalue().encode();rpout=put(ar/"READER.stdout",rr);result=json.loads(rr);print(rr.decode(),end="",flush=True)
report=dict(schema="r47.fp8-diagnostics-default-readback-actual.v1",status="PASS_EXACT_DEFAULT_READER",started_ns=start,finished_ns=time.time_ns(),cpu_ns=time.process_time_ns()-cpu,package=str(P),files=created,reader=Q["reader"],reader_result=result,reader_stdout=rpout,pid=os.getpid(),cpu_limit=list(resource.getrlimit(resource.RLIMIT_CPU)),address_space_limit=list(resource.getrlimit(resource.RLIMIT_AS)),alarm_seconds=60,model_executed=False,source_gate_executed=False,compiler_executed=False,native_executed=False)
rp=put(ar/"REPORT.json",enc(report));print(json.dumps(dict(status=report["status"],report=rp,reader_result=result,cpu_ns=report["cpu_ns"]),sort_keys=True),flush=True)
