from pathlib import Path
import hashlib,json,os,stat,tarfile,base64
root=Path('/tmp/heptatorch_select_scatter60006_sixdtype_v2');source=root/'source-v1';out=root/'sealed-source-v1'
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest(),git_blob_sha1=hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest())
def sig(s):return dict(dev=s.st_dev,ino=s.st_ino,mode=s.st_mode,nlink=s.st_nlink,size=s.st_size,mtime_ns=s.st_mtime_ns,ctime_ns=s.st_ctime_ns,uid=s.st_uid,gid=s.st_gid)
def save(p,b):
 if not isinstance(b,bytes):b=(json.dumps(b,sort_keys=True,indent=2)+'\n').encode()
 with p.open('xb') as f:f.write(b);f.flush();os.fsync(f.fileno())
 assert p.read_bytes()==b
 return pin(b)
out.mkdir()
members={}
for p in sorted(source.rglob('*')):
 s=p.lstat()
 if stat.S_ISDIR(s.st_mode):continue
 assert stat.S_ISREG(s.st_mode) and s.st_nlink==1
 b=p.read_bytes();assert sig(p.lstat())==sig(s)
 members['source-v1/'+str(p.relative_to(source))]=dict(**pin(b),mode=stat.S_IMODE(s.st_mode),physical=sig(s))
assert len(members)==50
manifest={'schema':'heptatorch.select-scatter60006.sixdtype-source-originals.v2','files':len(members),'bytes':sum(m['bytes'] for m in members.values()),'members':members,'products_executed':False}
archive=out/'source-complete.tar.xz'
with tarfile.open(archive,'x:xz',preset=6,format=tarfile.PAX_FORMAT) as tf:
 for n,m in members.items():
  p=root/n;s=p.lstat();assert sig(s)==m['physical'];tf.add(p,arcname=n,recursive=False);assert sig(p.lstat())==m['physical']
seen={}
with tarfile.open(archive,'r:xz') as tf:
 for t in tf:
  assert t.isfile() and t.name in members and t.name not in seen
  b=tf.extractfile(t).read();m=members[t.name]
  assert pin(b)=={k:m[k] for k in ['bytes','sha256','git_blob_sha1']} and t.size==m['bytes'] and t.mode==m['mode']
  assert t.uid==m['physical']['uid'] and t.gid==m['physical']['gid']
  seen[t.name]=True
assert set(seen)==set(members)
mp=save(out/'source-manifest.json',manifest);ap=pin(archive.read_bytes())
bp=save(out/'archive-base64.txt',base64.b64encode(archive.read_bytes()))
transport={'archive':ap,'manifest':mp,'carrier':bp,'encoding':'base64','member_files':len(members),'member_bytes':manifest['bytes'],'complete_member_readback':True}
tp=save(out/'transport.json',transport)
print(json.dumps({'transport':transport,'transport_pin':tp},sort_keys=True))
