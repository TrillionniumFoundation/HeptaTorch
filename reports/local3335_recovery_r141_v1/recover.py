from pathlib import Path
import ast,hashlib,json,os,stat,subprocess,sys
R=Path('/tmp/heptatorch-root-portable3335-recovery-r141-v1')
raw=(R/'preparation/spec.json').read_bytes()
assert hashlib.sha1(b'blob '+str(len(raw)).encode()+b'\0'+raw).hexdigest()=='3a1d327a339d07c345e3f5490c44a3a628580105'
C=json.loads(raw);os.umask(0o022);D=R/'repository';D.mkdir(exist_ok=False)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def read(p):
 a=p.lstat();assert stat.S_ISREG(a.st_mode) and a.st_nlink==1 and not p.is_symlink()
 b=p.read_bytes();z=p.lstat();assert all(getattr(a,k)==getattr(z,k) for k in ('st_dev','st_ino','st_mode','st_nlink','st_size','st_mtime_ns','st_ctime_ns'))
 return b
def save(p,x):
 with p.open('x') as f:f.write(json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+'\n')
def write(rel,b):
 p=D/rel;assert not Path(rel).is_absolute() and '..' not in Path(rel).parts
 p.parent.mkdir(parents=True,exist_ok=True)
 with p.open('xb') as f:f.write(b)
 p.chmod(C['files'][rel]['mode'])
 assert pin(read(p))=={k:C['files'][rel][k] for k in ('bytes','sha256')}
roots=[]
for parent in (Path(C['workspace']),Path('/tmp'),Path('/dev/shm')):
 for p in parent.iterdir():
  if p.is_dir() and not p.is_symlink() and p!=R and ('heptatorch' in p.name.lower() or p.name.startswith(('unified','registered','recovery','r125-','bi4-','rankn-','native_gap'))):roots.append(str(p))
argv=['rg','--files',*sorted(roots),'-g','*.py','-g','*.hepta','-g','*.json','-g','*.md','-g','*.cpp','-g','*.h','-g','*.txt','-g','Makefile','-g','!node_modules','-g','!.git']
save(R/'preparation/search-request.json',dict(argv=argv))
p=subprocess.run(argv,stdout=subprocess.PIPE,stderr=subprocess.PIPE,check=False,timeout=60)
(R/'preparation/search.stdout').write_bytes(p.stdout);(R/'preparation/search.stderr').write_bytes(p.stderr)
assert p.returncode==0 and not p.stderr
index={}
for name in p.stdout.decode().splitlines():index.setdefault(Path(name).name,[]).append(Path(name))
copied={};missing={};cache={}
for row in C['overlay']:
 b=row['text'].encode();assert pin(b)==row['pin']
 assert hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest()==row['blob']
 write(row['path'],b);copied[row['path']]=dict(origin='complete_verified_Git_overlay',blob=row['blob'],**pin(b))
for rel,want in C['files'].items():
 if rel in copied:continue
 expected={k:want[k] for k in ('bytes','sha256')};chosen=None
 candidates=sorted(index.get(Path(rel).name,[]),key=lambda p:(not str(p).endswith('/'+rel),str(p)))
 for src in candidates:
  try:
   if src.stat().st_size!=want['bytes']:continue
   old=cache.get(str(src))
   if old is None:old=pin(read(src));cache[str(src)]=old
   if old!=expected:continue
   b=read(src);assert pin(b)==expected;chosen=src;write(rel,b);break
  except (FileNotFoundError,PermissionError):continue
 if chosen:copied[rel]=dict(origin=str(chosen),**expected)
 else:missing[rel]=want
save(R/'preparation/copied.json',copied);save(R/'preparation/missing.json',missing)
result=dict(status='PASS_PARTIAL_LOCAL_RECOVERY' if missing else 'PASS_COMPLETE_LOCAL_RECOVERY',required=len(C['files']),copied=len(copied),missing=len(missing),search_stdout=pin(p.stdout),search_stderr=pin(p.stderr),all_found_source_whole_pinned=True,source_rebuilt=False,native_executed=False)
save(R/'preparation/recovery.json',result)
print(json.dumps(result));print(json.dumps(dict(missing=missing)))
