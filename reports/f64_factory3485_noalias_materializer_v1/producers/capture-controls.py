from pathlib import Path
import hashlib,json,subprocess,sys,time,resource,os
root=Path(__file__).resolve().parent
out=root/'actual-controls-v1';assert not out.exists()
producer=root/'repository/tests/f64_factory3485_noalias_materializer_v1/controls.py';before=producer.read_bytes()
request=[sys.executable,'-I','-S','-B',str(producer),str(root),str(out)]
def limits():
 resource.setrlimit(resource.RLIMIT_AS,(4*1024**3,4*1024**3));resource.setrlimit(resource.RLIMIT_CPU,(120,120))
 os.sched_setaffinity(0,{min(os.sched_getaffinity(0))});os.nice(10)
start=time.monotonic();timeout=False
try:
 p=subprocess.run(request,stdout=subprocess.PIPE,stderr=subprocess.PIPE,timeout=120,check=False,preexec_fn=limits)
 code,stdout,stderr=p.returncode,p.stdout,p.stderr
except subprocess.TimeoutExpired as e:
 code=None;timeout=True;stdout=e.stdout or b'';stderr=e.stderr or b''
out.mkdir(parents=True,exist_ok=True);(out/'stdout').write_bytes(stdout);(out/'stderr').write_bytes(stderr)
assert producer.read_bytes()==before
terminal=dict(argv=request,exit_code=code,timed_out=timeout,elapsed_seconds=time.monotonic()-start,
 wall_budget_seconds=120,memory_max_bytes=4*1024**3,cpu=1,nice=10,stdout_bytes=len(stdout),stderr_bytes=len(stderr),
 stdout_eof=True,stderr_eof=True,producer_bytes=len(before),producer_sha256=hashlib.sha256(before).hexdigest(),
 native_executed=False,Torch_executed=False,compiler_executed=False)
(out/'terminal.json').write_text(json.dumps(terminal,sort_keys=True,indent=2)+'\n');print(json.dumps(terminal))
if code!=0 or timeout or stderr:raise SystemExit(1)
