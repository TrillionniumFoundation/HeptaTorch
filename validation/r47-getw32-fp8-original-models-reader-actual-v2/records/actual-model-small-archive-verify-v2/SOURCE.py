import hashlib,json,os,resource,runpy,signal,sys,time
from pathlib import Path
resource.setrlimit(resource.RLIMIT_CPU,(10,10));resource.setrlimit(resource.RLIMIT_AS,(536870912,536870912));signal.alarm(60)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def need(v,m):
 if not v:raise AssertionError(m)
def put(p,b):
 with p.open("xb")as f:f.write(b);f.flush();os.fsync(f.fileno())
 need(p.read_bytes()==b,"complete original verification control")
need(sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode and not sys.flags.optimize,"isolated archive reader")
q=json.loads(sys.argv[1]);out=Path(q["output"]);need(not out.exists(),"fresh read-only execution record");out.mkdir()
source=sys.orig_argv[sys.orig_argv.index("-c")+1].encode();put(out/"SOURCE.py",source);put(out/"INPUTS.json",sys.argv[1].encode())
entry=Path(q["entry"]["path"]);raw=entry.read_bytes();need(pin(raw)=={k:q["entry"][k]for k in("bytes","sha256")},"whole fixed unchanged default verifier")
observed=dict(schema="r47.getw32-fp8.archive-reader-observed-budget.v1",pid=os.getpid(),started_ns=time.time_ns(),cpu_limit=list(resource.getrlimit(resource.RLIMIT_CPU)),address_space_limit=list(resource.getrlimit(resource.RLIMIT_AS)),alarm_seconds=60,entry=q["entry"],source_gate_executed=False,model_executed=False,native_executed=False)
put(out/"OBSERVED_BUDGET.json",(json.dumps(observed,sort_keys=True,indent=2)+"\n").encode())
runpy.run_path(str(entry),run_name="__main__")
