"""Record one finite ordinary-Python derivation/control attempt, without any reader run."""
import hashlib,json,os,resource,subprocess,sys,time
from pathlib import Path

ROOT=Path(__file__).resolve().parent
OUT=ROOT/'execution-v2'

def save(path,value):
    raw=value if isinstance(value,bytes) else (json.dumps(value,indent=2,sort_keys=True,allow_nan=False)+'\n').encode()
    with path.open('xb') as stream:stream.write(raw)
    path.chmod(0o644)
    assert path.read_bytes()==raw

def pin(path):
    raw=path.read_bytes()
    return dict(path=str(path),bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())

def limits():
    resource.setrlimit(resource.RLIMIT_AS,(512*(1<<20),512*(1<<20)))
    if hasattr(os,'sched_getaffinity'):os.sched_setaffinity(0,{min(os.sched_getaffinity(0))})
    os.umask(0o022)

assert not OUT.exists()
OUT.mkdir(mode=0o755)
before={name:pin(ROOT/name) for name in ('basis-custody.py','custody_read_once.py','controls-v2.py','execute_controls_v2.py')}
save(OUT/'inputs-before.json',before)
jobs=[('derive',[sys.executable,'-I','-S','-B',str(ROOT/'custody_read_once.py'),'--basis',str(ROOT/'basis-custody.py'),'--output',str(OUT/'derived')]),
      ('controls',[sys.executable,'-I','-S','-B',str(ROOT/'controls-v2.py'),'--producer',str(ROOT/'custody_read_once.py'),'--basis',str(ROOT/'basis-custody.py'),'--output',str(OUT/'controls')])]
results=[]
for name,argv in jobs:
    directory=OUT/name+'-process' if False else OUT/(name+'-process')
    directory.mkdir(mode=0o755)
    request=dict(argv=argv,cwd=str(ROOT),timeout_seconds=60,address_space_bytes=512*(1<<20),cpu_count=1,umask=0o022)
    save(directory/'request.json',request)
    started=time.monotonic()
    try:
        result=subprocess.run(argv,cwd=ROOT,stdout=subprocess.PIPE,stderr=subprocess.PIPE,timeout=60,preexec_fn=limits)
        terminal=dict(returncode=result.returncode,elapsed_seconds=time.monotonic()-started,stdout_eof=True,stderr_eof=True,timed_out=False)
        stdout,stderr=result.stdout,result.stderr
    except subprocess.TimeoutExpired as error:
        terminal=dict(returncode=None,elapsed_seconds=time.monotonic()-started,stdout_eof=False,stderr_eof=False,timed_out=True)
        stdout,stderr=error.stdout or b'',error.stderr or b''
    save(directory/'stdout',stdout);save(directory/'stderr',stderr);save(directory/'terminal.json',terminal)
    results.append(dict(name=name,terminal=terminal,stdout=pin(directory/'stdout'),stderr=pin(directory/'stderr')))
    if terminal['returncode']!=0 or stderr:break
after={name:pin(ROOT/name) for name in before}
save(OUT/'inputs-after.json',after)
passed=len(results)==2 and all(row['terminal']['returncode']==0 and row['stderr']['bytes']==0 for row in results) and before==after
report=dict(status='PASS_FINITE_SOURCE_DERIVATION_AND_CONTROLS' if passed else 'FAIL_FINITE_SOURCE_DERIVATION_OR_CONTROLS',jobs=results,inputs_unchanged=before==after,full_binding_executed=False,pair_executed=False,compiler_executed=False,native_executed=False,Torch_executed=False)
save(OUT/'report.json',report)
print(json.dumps(report,sort_keys=True),flush=True)
raise SystemExit(0 if passed else 1)
