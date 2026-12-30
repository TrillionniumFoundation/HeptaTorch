import hashlib,json,os,resource,signal,stat,sys
from pathlib import Path
resource.setrlimit(resource.RLIMIT_CPU,(15,15))
resource.setrlimit(resource.RLIMIT_AS,(268435456,268435456))
signal.alarm(30)
q=json.loads(sys.stdin.buffer.read(1048577));out=[]
for root,expected in sorted(q['closed_directories'].items()):
 p=Path(root);assert p.is_absolute() and not any(x.is_symlink() for x in (p,*p.parents))
 found=[];versions={}
 for f in p.rglob('*'):
  s=f.lstat();assert not stat.S_ISLNK(s.st_mode)
  assert stat.S_ISREG(s.st_mode) or stat.S_ISDIR(s.st_mode)
  if stat.S_ISREG(s.st_mode):
   assert s.st_nlink==1;name=f.relative_to(p).as_posix();found.append(name)
   versions[name]={k:getattr(s,k) for k in ('st_dev','st_ino','st_size','st_mtime_ns','st_ctime_ns')}
  assert len(found)<=4096
 found.sort();extra=sorted(set(found)-set(expected));missing=sorted(set(expected)-set(found));added=[]
 for n in extra:
  f=p/n;fd=os.open(f,os.O_RDONLY|os.O_NOFOLLOW);h=hashlib.sha256();count=0
  try:
   a=os.fstat(fd)
   with os.fdopen(fd,'rb',closefd=False) as r:
    while True:
     b=r.read(65536)
     if not b:break
     count+=len(b);h.update(b)
   z=os.fstat(fd);v=f.lstat()
   keys=('st_dev','st_ino','st_size','st_mtime_ns','st_ctime_ns')
   assert all(getattr(a,k)==getattr(z,k)==getattr(v,k)==versions[n][k] for k in keys)
  finally:os.close(fd)
  added.append(dict(name=n,bytes=count,sha256=h.hexdigest(),version=versions[n]))
 out.append(dict(root=root,expected_count=len(expected),actual_count=len(found),members=found,extra=added,missing=missing))
signal.alarm(0)
print(json.dumps(dict(schema='r54.source27.exact-six-directory-readonly-inventory.v1',status='PASS_COMPLETE_READONLY_DIRECTORY_DIAGNOSIS',directories=out,outputs_absent={k:not os.path.lexists(q[k]) for k in ('stage','staging','audit','actual_output','proposal_output')},files_modified=False),sort_keys=True,separators=(',',':')),flush=True)
