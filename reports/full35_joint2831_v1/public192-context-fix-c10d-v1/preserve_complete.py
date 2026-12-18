#!/usr/bin/env python3
"""Archive every source-control original and independently read every member."""
import hashlib,io,json,lzma,stat,tarfile
from pathlib import Path
ROOT=Path('/tmp/heptatorch-public192-context-fix-c10d-v1')
OUT=Path('/tmp/heptatorch-public192-context-fix-checkpoint-c10d-v1')
NAME='HeptaTorch_JointPublic192_ContextRepair_CompleteSourceControls_v1.tar.xz'
def sha(raw):return hashlib.sha256(raw).hexdigest()
def encoded(v):return (json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def row(p):
 s=p.lstat();assert not p.is_symlink()
 fields=('st_dev','st_ino','st_mode','st_size','st_mtime_ns','st_ctime_ns','st_nlink')
 r=dict(mode=stat.S_IMODE(s.st_mode),physical={k:getattr(s,k) for k in fields})
 if stat.S_ISDIR(s.st_mode):r.update(kind='directory')
 else:
  assert stat.S_ISREG(s.st_mode) and s.st_nlink==1
  with p.open('rb') as f:h=hashlib.file_digest(f,'sha256').hexdigest()
  r.update(kind='file',bytes=s.st_size,sha256=h)
 assert all(getattr(p.lstat(),k)==v for k,v in r['physical'].items())
 return r
def main():
 OUT.mkdir(exist_ok=False)
 paths=sorted(ROOT.rglob('*'),key=lambda p:p.relative_to(ROOT).as_posix())
 before={p.relative_to(ROOT).as_posix():row(p) for p in paths}
 assert sha((ROOT/'original-run50199727778-complete.log').read_bytes())=='239380f07500cebefbeed0bb4e5a21bad0cfd7a575a9b22638a3890076f65209'
 manifest=dict(schema='complete-public192-context-repair-originals.v1',original_root=str(ROOT),entries=before,
  files=sum(r['kind']=='file' for r in before.values()),directories=sum(r['kind']=='directory' for r in before.values()),
  original_bytes=sum(r.get('bytes',0) for r in before.values()),native_executed=False,Torch_executed=False,
  qualification_transferred=False,new_joint_attempt_started=False)
 raw=encoded(manifest);(OUT/'complete-manifest.json').write_bytes(raw)
 target=OUT/NAME
 with lzma.open(target,'wb',preset=6,check=lzma.CHECK_CRC64) as z:
  with tarfile.open(fileobj=z,mode='w|',format=tarfile.PAX_FORMAT) as t:
   for name,r in before.items():
    i=tarfile.TarInfo('originals/'+name);i.mode=r['mode'];i.mtime=r['physical']['st_mtime_ns']//1000000000
    if r['kind']=='directory':i.type=tarfile.DIRTYPE;t.addfile(i)
    else:
     i.size=r['bytes']
     with (ROOT/name).open('rb') as f:t.addfile(i,f)
   i=tarfile.TarInfo('complete-manifest.json');i.mode=0o644;i.size=len(raw);t.addfile(i,io.BytesIO(raw))
 assert before=={p.relative_to(ROOT).as_posix():row(p) for p in paths}
 decoder=lzma.LZMADecompressor(format=lzma.FORMAT_XZ);data=decoder.decompress(target.read_bytes())
 assert decoder.eof and not decoder.unused_data and decoder.check==lzma.CHECK_CRC64
 verified=[]
 with tarfile.open(fileobj=io.BytesIO(data),mode='r:') as t:
  members=t.getmembers();assert len(members)==len(before)+1 and len({m.name for m in members})==len(members)
  for m in members:
   if m.name=='complete-manifest.json':
    assert m.isfile() and m.mode==0o644 and t.extractfile(m).read()==raw;continue
   assert m.name.startswith('originals/');name=m.name[len('originals/'):];r=before[name]
   assert m.mode==r['mode'] and not m.issym() and not m.islnk()
   if r['kind']=='directory':assert m.isdir()
   else:
    assert m.isfile();x=t.extractfile(m).read()
    assert len(x)==r['bytes'] and sha(x)==r['sha256'] and x==(ROOT/name).read_bytes()
   verified.append(name)
 assert set(verified)==set(before)
 report=dict(status='PASS_ALL_COMPLETE_PUBLIC192_SOURCE_ORIGINALS_READBACK',archive_path=str(target),
  archive_bytes=target.stat().st_size,archive_sha256=sha(target.read_bytes()),full_tar_bytes=len(data),full_tar_sha256=sha(data),
  manifest_bytes=len(raw),manifest_sha256=sha(raw),files=manifest['files'],directories=manifest['directories'],
  members=len(before)+1,original_bytes=manifest['original_bytes'],all_original_inputs_unchanged=True,
  all_member_bytes_SHA_modes_and_EOF_verified=True,xz_crc64_and_EOF_verified=True,
  native_executed=False,Torch_executed=False,new_joint_attempt_started=False)
 (OUT/'complete-readback.json').write_bytes(encoded(report));print(json.dumps(report,sort_keys=True))
if __name__=='__main__':main()
