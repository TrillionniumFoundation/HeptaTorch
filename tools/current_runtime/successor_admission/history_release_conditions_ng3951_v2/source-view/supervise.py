import argparse,hashlib,json,os,subprocess,time,traceback
from pathlib import Path
R=Path(__file__).resolve().parent
def enc(v):return (json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def pin(p):
 b=p.read_bytes();return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def save(p,v):
 b=enc(v);p.parent.mkdir(parents=True,exist_ok=True)
 with p.open('xb') as f:f.write(b);f.flush();os.fsync(f.fileno())
 assert p.read_bytes()==b
p=argparse.ArgumentParser(allow_abbrev=False);p.add_argument('--label',required=True);a=p.parse_args()
assert a.label.replace('-','').replace('_','').isalnum()
C=R/(a.label+'-control');C.mkdir(exist_ok=False)
argv=['/opt/codex/runtimes/codex-primary-runtime/dependencies/python/bin/python3','-I','-S','-B',str(R/'run_proof.py'),'--output',str(R/a.label),'--phase','full']
save(C/'request.json',dict(argv=argv,cwd='/',timeout_seconds=300,executed_supervisor=pin(Path(__file__))))
t=time.monotonic();timed_out=False;exception=None;code=None;child=None
with (C/'stdout').open('xb') as out,(C/'stderr').open('xb') as err:
 try:
  child=subprocess.Popen(argv,cwd='/',stdout=out,stderr=err,start_new_session=True)
  try:code=child.wait(timeout=300)
  except subprocess.TimeoutExpired:
   timed_out=True;import signal;os.killpg(child.pid,signal.SIGKILL);code=child.wait()
 except BaseException:exception=traceback.format_exc()
 out.flush();err.flush();os.fsync(out.fileno());os.fsync(err.fileno())
term=dict(exit_code=code,timeout=timed_out,exception=exception,elapsed_seconds=time.monotonic()-t,stdout=pin(C/'stdout'),stderr=pin(C/'stderr'),stdout_EOF=code is not None,stderr_EOF=code is not None)
save(C/'terminal.json',term);print(json.dumps(term,sort_keys=True),flush=True)
raise SystemExit(code if code is not None and not timed_out and not exception else 1)

