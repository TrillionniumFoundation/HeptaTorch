import hashlib,json,os,resource,subprocess,sys,time
from pathlib import Path
ROOT=Path(__file__).resolve().parent
OUT=ROOT/'graph-execution-v1'
assert not OUT.exists();OUT.mkdir(mode=0o755)
def save(path,value):
    raw=value if type(value) is bytes else (json.dumps(value,indent=2,sort_keys=True,allow_nan=False)+'\n').encode()
    with path.open('xb') as stream:stream.write(raw)
    path.chmod(0o644);assert path.read_bytes()==raw
def info(path):
    raw=path.read_bytes();return dict(path=str(path),bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def limits():
    resource.setrlimit(resource.RLIMIT_AS,(512*(1<<20),512*(1<<20)))
    if hasattr(os,'sched_getaffinity'):os.sched_setaffinity(0,{min(os.sched_getaffinity(0))})
    os.umask(0o022)
sources=['basis-binding.py','basis-source.py','basis-custody.py','retained_graphs.py','retained_graphs_controls.py','execute_graphs_controls.py']
before={name:info(ROOT/name) for name in sources};save(OUT/'inputs-before.json',before)
argv=[sys.executable,'-I','-S','-B',str(ROOT/'retained_graphs_controls.py'),'--binding',str(ROOT/'basis-binding.py'),'--source',str(ROOT/'basis-source.py'),'--custody',str(ROOT/'basis-custody.py'),'--producer',str(ROOT/'retained_graphs.py'),'--output',str(OUT/'actual')]
save(OUT/'request.json',dict(argv=argv,cwd=str(ROOT),timeout_seconds=60,address_space_bytes=512*(1<<20),cpu_count=1,umask=0o022))
start=time.monotonic();p=subprocess.run(argv,cwd=ROOT,stdout=subprocess.PIPE,stderr=subprocess.PIPE,timeout=60,preexec_fn=limits)
terminal=dict(returncode=p.returncode,elapsed_seconds=time.monotonic()-start,stdout_eof=True,stderr_eof=True,timed_out=False)
save(OUT/'stdout',p.stdout);save(OUT/'stderr',p.stderr);save(OUT/'terminal.json',terminal)
after={name:info(ROOT/name) for name in sources};save(OUT/'inputs-after.json',after)
assert before==after
print(json.dumps(terminal,sort_keys=True));print(p.stdout.decode(),end='');print(p.stderr.decode(),end='')
raise SystemExit(p.returncode)
