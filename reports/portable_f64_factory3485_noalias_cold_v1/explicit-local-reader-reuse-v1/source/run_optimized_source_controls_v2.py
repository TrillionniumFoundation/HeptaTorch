import hashlib,json,os,resource,subprocess,sys,time
from pathlib import Path
r=Path(__file__).resolve().parent;o=r/'optimized-source-execution-v2'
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
names=['prepare_optimized_bind_v2.py','optimized_bind_v2.py','optimized_adapter.py','retained_graphs.py','custody_read_once.py','basis-binding.py','basis-source.py','basis-custody.py','reference_controls.py','run_optimized_source_controls_v2.py']
before={n:record(r/n) for n in names};save(o/'inputs-before.json',before)
results=[]
for name,script in [('adapter','prepare_optimized_bind_v2.py'),('reference','reference_controls.py')]:
 d=o/name;d.mkdir(mode=0o755);argv=[sys.executable,'-I','-S','-B',str(r/script)]
 save(d/'request.json',dict(argv=argv,cwd=str(r),timeout_seconds=60,address_space_bytes=512*(1<<20),cpu_count=1,umask=0o022))
 t=time.monotonic();p=subprocess.run(argv,cwd=r,stdout=subprocess.PIPE,stderr=subprocess.PIPE,timeout=60,preexec_fn=limits)
 terminal=dict(returncode=p.returncode,elapsed_seconds=time.monotonic()-t,stdout_eof=True,stderr_eof=True,timed_out=False)
 save(d/'stdout',p.stdout);save(d/'stderr',p.stderr);save(d/'terminal.json',terminal);results.append(dict(name=name,terminal=terminal,stderr_bytes=len(p.stderr)))
 print(json.dumps(terminal,sort_keys=True));print(p.stdout.decode(),end='');print(p.stderr.decode(),end='')
 if p.returncode or p.stderr:break
after={n:record(r/n) for n in names};save(o/'inputs-after.json',after);assert before==after
passed=len(results)==2 and all(row['terminal']['returncode']==0 and row['stderr_bytes']==0 for row in results)
save(o/'report.json',dict(status='PASS_ADAPTER_AND_REFERENCE_FINITE_SOURCE_CONTROLS' if passed else 'FAIL_ADAPTER_OR_REFERENCE_FINITE_SOURCE_CONTROLS',jobs=results,full_binding_executed=False,pair_executed=False,native_executed=False,Torch_executed=False))
raise SystemExit(0 if passed else 1)
