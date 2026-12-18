from pathlib import Path
import hashlib,json,subprocess,sys,time
root=Path(__file__).resolve().parent
part=sys.argv[1]
assert part in ('generation','policy','FE')
prefix=root/('actual-'+part+'-v3')
assert not prefix.exists()
producer=root/'run-source-parts.py';before=producer.read_bytes()
request=[sys.executable,'-I','-S','-B',str(producer),'--part',part,'--output',str(prefix)]
start=time.monotonic();failure=None
try:
 p=subprocess.run(request,stdout=subprocess.PIPE,stderr=subprocess.PIPE,timeout=300,check=False)
 code,stdout,stderr=p.returncode,p.stdout,p.stderr
except subprocess.TimeoutExpired as e:
 code=None;stdout=e.stdout or b'';stderr=e.stderr or b'';failure='original 300 second wall budget'
prefix.mkdir(parents=True,exist_ok=True)
(prefix/'stdout').write_bytes(stdout);(prefix/'stderr').write_bytes(stderr)
assert producer.read_bytes()==before
terminal=dict(argv=request,exit_code=code,elapsed_seconds=time.monotonic()-start,timed_out=failure is not None,
 wall_budget_seconds=300,memory_max_bytes=4*1024**3,cpu=1,nice=10,stdout_eof=True,stderr_eof=True,
 stdout_bytes=len(stdout),stderr_bytes=len(stderr),producer_bytes=len(before),producer_sha256=hashlib.sha256(before).hexdigest(),
 native_executed=False,Torch_executed=False,compiler_executed=False)
(prefix/'terminal.json').write_text(json.dumps(terminal,sort_keys=True,indent=2)+'\n')
print(json.dumps(terminal))
if code!=0 or failure or stderr:raise SystemExit(1)
