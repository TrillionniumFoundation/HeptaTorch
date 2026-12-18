import hashlib,json,os,resource,subprocess,sys,time
from pathlib import Path
r=Path(__file__).resolve().parent;o=r/'optimized-source-execution-v1'
assert not o.exists();o.mkdir(mode=0o755)
def save(p,v):
 b=v if type(v) is bytes else (json.dumps(v,indent=2,sort_keys=True,allow_nan=False)+'\n').encode()
 with p.open('xb') as f:f.write(b)
 p.chmod(0o644);assert p.read_bytes()==b
def record(p):
 b=p.read_bytes();return dict(path=str(p),bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def limits():
 resource.setrlimit(resource.RLIMIT_AS,(512*(1<<20),512*(1<<20)))
 os.sched_setaffinity(0,{min(os.sched_getaffinity(0))});os.umask(0o022)
names=['prepare_optimized_bind.py','optimized_bind.py','optimized_adapter.py','retained_graphs.py','custody_read_once.py','basis-binding.py','basis-source.py','basis-custody.py','run_optimized_source_controls.py']
before={n:record(r/n) for n in names};save(o/'inputs-before.json',before)
argv=[sys.executable,'-I','-S','-B',str(r/'prepare_optimized_bind.py')]
save(o/'request.json',dict(argv=argv,cwd=str(r),timeout_seconds=60,address_space_bytes=512*(1<<20),cpu_count=1,umask=0o022))
t=time.monotonic();p=subprocess.run(argv,cwd=r,stdout=subprocess.PIPE,stderr=subprocess.PIPE,timeout=60,preexec_fn=limits)
terminal=dict(returncode=p.returncode,elapsed_seconds=time.monotonic()-t,stdout_eof=True,stderr_eof=True,timed_out=False)
save(o/'stdout',p.stdout);save(o/'stderr',p.stderr);save(o/'terminal.json',terminal)
after={n:record(r/n) for n in names};save(o/'inputs-after.json',after);assert before==after
print(json.dumps(terminal,sort_keys=True));print(p.stdout.decode(),end='');print(p.stderr.decode(),end='');raise SystemExit(p.returncode)
