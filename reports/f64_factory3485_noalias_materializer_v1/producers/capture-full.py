from pathlib import Path
import hashlib,json,subprocess,sys,time
root=Path(__file__).resolve().parent
out=root/'actual-runtime-adapter-v2'
assert not out.exists()
producer=root/'full-runtime-adapter-source.py';before=producer.read_bytes()
request=[sys.executable,'-I','-S','-B',str(producer),str(out)]
start=time.monotonic();timeout=False
try:
 result=subprocess.run(request,stdout=subprocess.PIPE,stderr=subprocess.PIPE,timeout=300,check=False)
 code,stdout,stderr=result.returncode,result.stdout,result.stderr
except subprocess.TimeoutExpired as e:
 timeout=True;code=None;stdout=e.stdout or b'';stderr=e.stderr or b''
out.mkdir(parents=True,exist_ok=True)
(out/'stdout').write_bytes(stdout);(out/'stderr').write_bytes(stderr)
assert producer.read_bytes()==before
terminal=dict(argv=request,exit_code=code,timed_out=timeout,elapsed_seconds=time.monotonic()-start,
 wall_budget_seconds=300,memory_max_bytes=4*1024**3,cpu=1,nice=10,
 stdout_bytes=len(stdout),stderr_bytes=len(stderr),stdout_eof=True,stderr_eof=True,
 producer_bytes=len(before),producer_sha256=hashlib.sha256(before).hexdigest(),
 compiler_executed=False,native_executed=False,Torch_executed=False)
(out/'terminal.json').write_text(json.dumps(terminal,sort_keys=True,indent=2)+'\n')
print(json.dumps(terminal))
if code!=0 or timeout or stderr:raise SystemExit(1)
