from pathlib import Path
import fcntl,hashlib,json,os,subprocess,sys
BASE=Path('/home/qq/heptatorch-work/20261210-96be4b2d')
pool=BASE/'oracle-replicas/parallel-v3'
assert pool.resolve(strict=True)==pool and pool.is_dir()
actual=pool/'oracle/bin/python';pure=pool/'python-base/bin/python3.12';lock=pool/'strict-oracle.lock'
assert actual.is_file() and pure.is_file() and lock.is_file()
tasks=[]
spellings={str(actual),str(pure),str(actual.resolve()),str(pure.resolve())}
for p in Path('/proc').iterdir():
 if not p.name.isdigit():continue
 try:
  argv=[x.decode(errors='replace') for x in (p/'cmdline').read_bytes().split(b'\0') if x]
 except (OSError,PermissionError):continue
 if argv and (argv[0] in spellings or str(lock) in argv):
  tasks.append(dict(pid=int(p.name),argv=argv))
need_empty=not tasks
with lock.open('r+b') as f:
 try:
  fcntl.flock(f.fileno(),fcntl.LOCK_EX|fcntl.LOCK_NB);available=True
  fcntl.flock(f.fileno(),fcntl.LOCK_UN)
 except BlockingIOError:available=False
receipts=[]
for p in sorted(pool.iterdir()):
 if p.is_file() and p.suffix=='.json':
  raw=p.read_bytes();value=json.loads(raw)
  receipts.append(dict(path=str(p),bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest(),
   top_level_keys=sorted(value) if isinstance(value,dict) else None,status=value.get('status') if isinstance(value,dict) else None))
records=[]
for executable,flags in ((pure,['-I','-S','-B']),(actual,['-I','-B'])):
 argv=[str(executable),*flags,'-c',
  'import json,sys; assert sys.implementation.name=="cpython" and sys.version_info[:2]==(3,12) and sys.flags.isolated and sys.flags.dont_write_bytecode and not sys.flags.optimize; assert "torch" not in sys.modules; print(json.dumps(dict(executable=sys.executable,version=sys.version,isolated=sys.flags.isolated,no_site=sys.flags.no_site,Torch_imported=False),sort_keys=True))']
 p=subprocess.Popen(argv,stdin=subprocess.DEVNULL,stdout=subprocess.PIPE,stderr=subprocess.PIPE,
  env=dict(PATH='/bin:/usr/bin',LANG='C.UTF-8',LC_ALL='C.UTF-8'))
 out,err=p.communicate()
 assert p.returncode==0 and not err
 records.append(dict(argv=argv,pid=p.pid,exit_code=p.returncode,stdout=out.decode(),stderr=err.decode(),
  stdout_EOF=True,stderr_EOF=True,stdout_sha256=hashlib.sha256(out).hexdigest()))
report=dict(schema='heptatorch.same-view1063.pool3-runtime-preflight.v1',
 status='PASS_AVAILABLE_ACTUAL_CPYTHON312_POOL' if available and need_empty else 'POOL_BUSY',
 pool=str(pool),oracle=str(actual),coordinator=str(pure),lock=str(lock),
 existing_pool_processes=tasks,nonblocking_lock_probe_available=available,actual_processes=records,
 preparation_receipts=receipts,Torch_executed=False,native_executed=False,
 strict_reference_custody_still_required_by_qualification=True)
out=BASE/'same-view-mutation/pool3-preflight-v1.json'
with out.open('x') as f:json.dump(report,f,sort_keys=True,indent=2);f.write('\n')
print(json.dumps(dict(path=str(out),sha256=hashlib.sha256(out.read_bytes()).hexdigest(),report=report),sort_keys=True),flush=True)
assert available and need_empty
