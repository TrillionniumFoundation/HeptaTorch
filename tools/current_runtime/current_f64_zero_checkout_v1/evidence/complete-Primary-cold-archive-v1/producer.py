import gzip, hashlib, io, json, os, stat, tarfile
from pathlib import Path
R=Path('/tmp/HeptaTorch-current-f64-zero3146-checkout-run-v1')
D=Path('/tmp/HeptaTorch-current-f64-zero3146-checkout-v1')
T=D/'HeptaTorch_Current3146_Complete_Paired_Cold_20261216.tar.gz'
def pin(b):return {'bytes':len(b),'sha256':hashlib.sha256(b).hexdigest()}
def read(p):
 a=p.lstat();assert stat.S_ISREG(a.st_mode) and a.st_nlink==1 and not p.is_symlink(),str(p)
 b=p.read_bytes();c=p.lstat()
 assert all(getattr(a,k)==getattr(c,k) for k in ('st_dev','st_ino','st_mode','st_size','st_mtime_ns','st_ctime_ns'))
 return b,a
paths=sorted(p for p in R.rglob('*') if p.is_file())
assert paths and all(not p.is_symlink() for p in R.rglob('*'))
records={}
with T.open('xb') as target,gzip.GzipFile(filename='',mode='wb',fileobj=target,compresslevel=6,mtime=0) as gz,tarfile.open(fileobj=gz,mode='w|',format=tarfile.PAX_FORMAT) as tar:
 for p in paths:
  b,s=read(p);name=p.relative_to(R).as_posix();records[name]={**pin(b),'mode':stat.S_IMODE(s.st_mode)}
  info=tarfile.TarInfo(name);info.size=len(b);info.mode=records[name]['mode'];info.mtime=0
  tar.addfile(info,io.BytesIO(b))
 manifest=(json.dumps({'schema':'heptatorch.complete-primary-cold-archive.v1','original_root':str(R),'files':records},indent=2,sort_keys=True)+'\n').encode()
 info=tarfile.TarInfo('COMPLETE_ARCHIVE_MANIFEST.json');info.size=len(manifest);info.mode=0o644;info.mtime=0
 tar.addfile(info,io.BytesIO(manifest))
seen={}
with tarfile.open(T,'r:gz') as tar:
 for member in tar:
  assert member.isfile() and member.name not in seen
  b=tar.extractfile(member).read()
  if member.name=='COMPLETE_ARCHIVE_MANIFEST.json':assert b==manifest
  else:assert {**pin(b),'mode':member.mode}==records[member.name]
  seen[member.name]=pin(b)
assert set(seen)==set(records)|{'COMPLETE_ARCHIVE_MANIFEST.json'}
for p in paths:
 b,s=read(p);assert {**pin(b),'mode':stat.S_IMODE(s.st_mode)}==records[p.relative_to(R).as_posix()]
report={'status':'PASS_ENTIRE_ORIGINAL_COLD_ARCHIVE_READBACK','archive':{'path':str(T),**pin(T.read_bytes())},'original_files':len(records),'original_bytes':sum(x['bytes'] for x in records.values()),'all_members_complete_and_equal':True,'all_original_files_unchanged':True,'manifest':pin(manifest)}
(D/'whole-cold-archive-readback.json').write_text(json.dumps(report,indent=2,sort_keys=True)+'\n')
(D/'whole-cold-archive-manifest.json').write_bytes(manifest)
print(json.dumps(report),flush=True)
