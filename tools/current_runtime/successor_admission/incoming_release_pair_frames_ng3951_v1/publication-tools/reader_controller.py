import hashlib,json,os,subprocess,sys,time,traceback
from pathlib import Path
P=Path(__file__).resolve().parent;N=P/'repository/tools/current_runtime/successor_admission/incoming_release_pair_frames_ng3951_v1';C=P/'reader-control-v1';C.mkdir(exist_ok=False)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def save(n,x):
 with(C/n).open('x')as f:json.dump(x,f,sort_keys=True,indent=2);f.write('\n');f.flush();os.fsync(f.fileno())
b=(P/'verify.py').read_bytes()
with(N/'verify.py').open('xb')as f:f.write(b)
args=[sys.executable,'-I','-S','-B',str(N/'verify.py'),'--output',str(P/'reader-v1'),'--replay']
save('request.json',dict(argv=args,reader=pin(b),outer_timeout_seconds=360,inner_source_timeout_seconds=300));start=time.monotonic()
try:
 with(C/'stdout').open('xb')as stdout,(C/'stderr').open('xb')as stderr:r=subprocess.run(args,stdin=subprocess.DEVNULL,stdout=stdout,stderr=stderr,timeout=360,check=False)
 report=dict(exit_code=r.returncode,elapsed_seconds=time.monotonic()-start,stdout=pin((C/'stdout').read_bytes()),stderr=pin((C/'stderr').read_bytes()));save('terminal.json',report);print(json.dumps(report,sort_keys=True),flush=True);raise SystemExit(r.returncode)
except subprocess.TimeoutExpired:
 save('timeout.json',dict(timed_out=True,elapsed_seconds=time.monotonic()-start,whole_result_available=False));raise
