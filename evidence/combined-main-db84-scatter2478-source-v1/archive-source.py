#!/usr/bin/env python3
"""Preserve complete source-only originals and independently hash every archive member."""
import argparse,hashlib,io,json,os,stat,tarfile
from pathlib import Path
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest(),git_blob_sha1=hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest())
def stable(p):
 a=p.lstat();assert stat.S_ISREG(a.st_mode) and not p.is_symlink()
 b=p.read_bytes();z=p.lstat()
 assert tuple(getattr(a,k)for k in ('st_dev','st_ino','st_mode','st_nlink','st_size','st_mtime_ns','st_ctime_ns'))==tuple(getattr(z,k)for k in ('st_dev','st_ino','st_mode','st_nlink','st_size','st_mtime_ns','st_ctime_ns'))
 return b,a
def jb(v):return(json.dumps(v,sort_keys=True,indent=2)+'\n').encode()
def main():
 p=argparse.ArgumentParser();p.add_argument('--root',type=Path,required=True);p.add_argument('--extension',type=Path,required=True);p.add_argument('--output',type=Path,required=True);a=p.parse_args()
 root=a.root.resolve(strict=True);out=a.output
 assert not out.exists() and out.parent.resolve(strict=True)==root
 entries=[(str(x.relative_to(root)),x)for x in sorted(root.rglob('*'))if x.is_file()]
 assert all(not x.is_symlink() for _,x in entries)
 entries.append(('external-parents/root-combined2393.hepta',a.extension.resolve(strict=True)))
 assert len({n for n,_ in entries})==len(entries)
 out.mkdir();archive=out/'source-only-complete.tar.xz';members=[]
 with tarfile.open(archive,'x:xz',preset=1)as tf:
  for name,path in entries:
   raw,s=stable(path);t=tarfile.TarInfo(name);t.size=len(raw);t.mode=s.st_mode&4095;t.uid=s.st_uid;t.gid=s.st_gid;t.mtime=s.st_mtime
   t.pax_headers={'mtime':str(s.st_mtime_ns//1000000000)+'.'+str(s.st_mtime_ns%1000000000).zfill(9)}
   tf.addfile(t,io.BytesIO(raw))
   members.append(dict(path=name,original_path=str(path),type='regular',**pin(raw),mode=s.st_mode&4095,uid=s.st_uid,gid=s.st_gid,physical=dict(device=s.st_dev,inode=s.st_ino,nlink=s.st_nlink,mtime_ns=s.st_mtime_ns,ctime_ns=s.st_ctime_ns)))
  ledger=jb(dict(schema='heptatorch.source-only-original-members.v1',members=members))
  t=tarfile.TarInfo('MEMBER-INDEX.json');t.size=len(ledger);t.mode=0o600;tf.addfile(t,io.BytesIO(ledger))
 with archive.open('rb')as stream:os.fsync(stream.fileno())
 got=[]
 with tarfile.open(archive,'r:xz')as tf:
  allm=tf.getmembers();assert len(allm)==len(members)+1
  assert len({m.name for m in allm})==len(allm)
  table={m['path']:m for m in members}
  for t in allm:
   assert t.isfile() and not t.issym() and not t.islnk()
   raw=tf.extractfile(t).read()
   if t.name=='MEMBER-INDEX.json':assert raw==ledger;continue
   v=table[t.name];assert pin(raw)=={k:v[k]for k in ('bytes','sha256','git_blob_sha1')}
   assert t.mode==v['mode'] and t.uid==v['uid'] and t.gid==v['gid']
   current,_=stable(Path(v['original_path']));assert current==raw
   got.append(t.name)
 assert sorted(got)==sorted(table)
 original_archive=archive.read_bytes()
 (out/'member-index.json').write_bytes(ledger)
 report=dict(schema='heptatorch.source-only-archive-readback.v1',status='PASS_EVERY_SOURCE_ONLY_ORIGINAL_MEMBER',archive=pin(original_archive),member_index=pin(ledger),original_files=len(members),original_bytes=sum(x['bytes']for x in members),archive_members=len(members)+1,whole_member_content_and_modes_equal=True,original_inputs_remain_equal=True,source_only=True,cold_executed=False,native_executed=False,torch_executed=False)
 (out/'readback.json').write_bytes(jb(report));print(json.dumps(report,sort_keys=True))
if __name__=='__main__':main()
