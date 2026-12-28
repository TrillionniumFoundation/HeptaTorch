import contextlib,hashlib,io,json,os,resource,runpy,signal,sys,time
from pathlib import Path
resource.setrlimit(resource.RLIMIT_CPU,(10,10))
resource.setrlimit(resource.RLIMIT_AS,(536870912,536870912))
signal.alarm(60)
def need(x,m):
 if not x:raise AssertionError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def enc(x):return(json.dumps(x,sort_keys=True,indent=2)+"\n").encode()
def put(p,b):
 with p.open("xb")as f:f.write(b);f.flush();os.fsync(f.fileno())
 need(p.read_bytes()==b,"full output readback")
 return dict(path=str(p),**pin(b))
q=json.loads(sys.argv[1]);p=Path(q["reader"]);o=Path(q["output"]);need(not o.exists(),"fresh readback directory")
b=p.read_bytes();need(pin(b)==q["reader_pin"],"fixed exact unchanged default reader")
o.mkdir();put(o/"RUN.py",sys.orig_argv[5].encode());put(o/"INPUTS.json",enc(q))
t=time.time_ns();stream=io.StringIO();old=list(sys.argv);sys.argv=[str(p)]
try:
 with contextlib.redirect_stdout(stream):runpy.run_path(str(p),run_name="__main__")
finally:sys.argv=old
ended=time.time_ns();need(p.read_bytes()==b,"reader unchanged after default invocation")
out=stream.getvalue().encode();summary=json.loads(out);need(summary["status"]=="PASS_COMPLETE_READONLY_ARCHIVE","exact full default reader result")
op=put(o/"stdout.log",out)
r=dict(schema="r47.fp8.owner6.protocol4.default-reader.actual.v1",status="PASS",started_ns=t,finished_ns=ended,reader=q["reader_pin"],frozen_ledger=q["ledger"],budget=dict(cpu_seconds=10,address_space_limit_bytes=536870912,alarm_seconds=60),default_arguments=[],summary=summary,stdout=op,reader_model_executed=False,source_gate_executed=False,compiler_executed=False,native_executed=False)
rp=put(o/"REPORT.json",enc(r));print(json.dumps(dict(status="PASS",reader=q["reader_pin"],report=rp,files=summary["files"]),sort_keys=True),flush=True)
