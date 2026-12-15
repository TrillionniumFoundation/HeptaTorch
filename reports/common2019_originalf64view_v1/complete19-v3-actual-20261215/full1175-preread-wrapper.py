from pathlib import Path
import hashlib,json,os,shutil,stat,sys,time
base=Path('/home/qian-qi/heptatorch-1b03-f64-evidence-v1')
base.mkdir(parents=True,exist_ok=True)
control=base/'typed-controls-recovery-v3';control.mkdir(exist_ok=False)
payload=json.load(sys.stdin)
for name,raw in payload['evidence'].items():
 p=control/name
 p.write_text(raw)
def sha(raw):return hashlib.sha256(raw).hexdigest()
def stable(p):
 a=p.lstat()
 if not stat.S_ISREG(a.st_mode) or a.st_nlink!=1:raise AssertionError(('ordinary single-link file',str(p)))
 h=hashlib.sha256();total=0
 with p.open('rb')as f:
  while b:=f.read(1024*1024):h.update(b);total+=len(b)
 z=p.lstat()
 key=lambda s:(s.st_dev,s.st_ino,s.st_mode,s.st_size,s.st_mtime_ns,s.st_ctime_ns,s.st_nlink)
 if key(a)!=key(z)or total!=a.st_size:raise AssertionError(('stable bytes',str(p)))
 return dict(bytes=total,sha256=h.hexdigest(),mode=stat.S_IMODE(a.st_mode),device=a.st_dev,inode=a.st_ino,mtime_ns=a.st_mtime_ns,ctime_ns=a.st_ctime_ns)
def dump(name,v):(control/name).write_text(json.dumps(v,indent=2,sort_keys=True,allow_nan=False)+'\n')
free=shutil.disk_usage(base).free
required=16000000000
if free<required:raise AssertionError(('root output budget',free,required))
pins={
'contract.py':'615e3e7ebf8cdcca62f6062ce870125fa3c8c1e24efe8b96bdffb93048713ab8',
'reference.py':'a27e5a9be73e39657de25a135e6fb0994c292f4d58b01cc052ca85d3f15865dc',
'reference_reader.py':'e467916745cd0ba2c8ea4ca9bb02ae081b75005e919839d4c8096958264a3537',
'run.py':'097d3f924da7a0f255dd2ce075423cd10fd4fab522817ea111712ce887fb81e8'}
src=Path('/home/qian-qi/heptatorch-1b03-f64-typed-controls-src-v3/tests/common2019_f64_typed_controls_v3')
sources={k:stable(src/k)for k in pins}
if any(sources[k]['sha256']!=pin for k,pin in pins.items()):raise AssertionError('all four frozen successor sources')
dump('source-before.json',sources)
old=Path('/data/heptatorch-1b03-f64-typed-controls-run-v1')
failed={str(p.relative_to(old)):stable(p)for p in sorted(old.rglob('*'))if p.is_file()}
if failed['report.json']['bytes']!=0 or failed['retained-original-failed-session-replay.json']['bytes']!=0:raise AssertionError('unchanged ENOSPC evidence')
dump('enospc-v1-complete-file-inventory.json',failed)
prefix=Path('/data/heptatorch-1b03-f64-reference-official-numpy-v1/private')
mp=Path('/data/heptatorch-1b03-f64-reference-official-numpy-target-v3/private-installation-manifest.json')
raw=mp.read_bytes()
if sha(raw)!='1bc42a8aace60150295862f442593fea47e5d136f2f1023e8a4a96efcf372166':raise AssertionError('complete actual-install manifest')
pins_private=json.loads(raw)
paths={str(p.relative_to(prefix)):p for p in prefix.rglob('*')if p.is_file()or p.is_symlink()}
if len(paths)!=17482 or set(paths)!=set(pins_private)|{'strict-oracle.lock'}:raise AssertionError('complete private census')
t=time.monotonic();observed={}
for name,p in sorted(paths.items()):
 v=stable(p);pin=pins_private[name]if name!='strict-oracle.lock'else dict(bytes=0,sha256=sha(b''),mode=420)
 if any(v[k]!=pin[k]for k in ('bytes','sha256','mode')):raise AssertionError(('exact private input',name))
 observed[name]=v
dump('complete-private-preread.json',observed)
if mp.read_bytes()!=raw:raise AssertionError('same manifest after reread')
if sources!={k:stable(src/k)for k in pins}:raise AssertionError('whole producer stays fixed')
if failed!={str(p.relative_to(old)):stable(p)for p in sorted(old.rglob('*'))if p.is_file()}:raise AssertionError('old failure files stay fixed')
argv=payload['argv']
if argv[-2:]!=['--output',str(base/'typed-controls-run-v3')]:raise AssertionError('fresh root output')
dump('preread-report.json',dict(status='PASS_COMPLETE_UNCHANGED_PRIVATE_PREREAD',numeric_qualification=False,source_unchanged=True,old_enospc_v1_unchanged=True,output_filesystem=str(base),actual_available_before=free,minimum_required=required,files=len(observed),bytes=sum(v['bytes']for v in observed.values()),elapsed_seconds=time.monotonic()-t,next_argv=argv))
os.execv(argv[0],argv)
