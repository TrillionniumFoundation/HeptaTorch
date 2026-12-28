import base64,hashlib,json,os,resource,signal,sys,time,types
from pathlib import Path
resource.setrlimit(resource.RLIMIT_CPU,(10,10));resource.setrlimit(resource.RLIMIT_AS,(536870912,536870912));signal.alarm(60)
def need(x,m):
 if not x:raise AssertionError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def enc(x):return(json.dumps(x,sort_keys=True,indent=2)+"\n").encode()
Q=json.loads(sys.argv[1]);D=Path(Q["output"]);D.mkdir(exist_ok=False);P=D/"package";P.mkdir();start=time.time_ns();cpu=time.process_time_ns()
def put(p,b):
 p.parent.mkdir(parents=True,exist_ok=True)
 with p.open("xb")as f:f.write(b);f.flush();os.fsync(f.fileno())
 need(p.read_bytes()==b,"whole exact materialized record");return dict(path=str(p),**pin(b))
proof=Path(Q["proof"]["path"]).read_bytes();need(pin(proof)=={k:Q["proof"][k]for k in("bytes","sha256")},"full original compressed proof")
coded=base64.b64encode(proof);created={}
for i,pos in enumerate(range(0,len(coded),880000)):
 name="parts/"+str(i).zfill(4)+".b64";created[name]=put(P/name,coded[pos:pos+880000]+b"\n")
for name,text in Q["small_files"].items():created[name]=put(P/name,text.encode())
need(set(created)==set(Q["files"]),"exact complete package membership")
for name,row in Q["files"].items():need({k:created[name][k]for k in("bytes","sha256")}==row,"whole frozen package member")
source=(P/"VERIFY.py").read_bytes();need(pin(source)==Q["reader"],"exact default reader")
old=sys.argv;sys.argv=[str(P/"VERIFY.py")]
try:
 M=types.ModuleType("fixed_proof_reader");M.__file__=str(P/"VERIFY.py");exec(compile(source,M.__file__,"exec"),M.__dict__);result=M.main()
finally:sys.argv=old
actual=D/"actual";actual.mkdir();put(actual/"SOURCE.py",sys.orig_argv[5].encode());put(actual/"INPUTS.json",enc(Q))
report=dict(schema="r47.fp8-repeat-v10-proof-materialization-and-readback.v1",status="PASS_EXACT_DEFAULT_READER",started_ns=start,finished_ns=time.time_ns(),cpu_ns=time.process_time_ns()-cpu,package=str(P),files=created,reader=Q["reader"],reader_result=result,pid=os.getpid(),cpu_limit=list(resource.getrlimit(resource.RLIMIT_CPU)),address_space_limit=list(resource.getrlimit(resource.RLIMIT_AS)),alarm_seconds=60,model_executed=False,source_gate_executed=False,compiler_executed=False,native_executed=False)
rp=put(actual/"REPORT.json",enc(report));print(json.dumps(dict(status=report["status"],report=rp,reader_result=result,cpu_ns=report["cpu_ns"]),sort_keys=True),flush=True)
