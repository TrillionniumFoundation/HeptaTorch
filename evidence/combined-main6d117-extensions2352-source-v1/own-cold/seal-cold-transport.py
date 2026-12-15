#!/usr/bin/env python3
"""Package only an already completed, original2352 cold archive."""
import base64,hashlib,json,stat,tarfile
from pathlib import Path
ROOT=Path(__file__).resolve().parent
EXEC=ROOT/'own-execution-v1'
OUT=ROOT/'cold-transport-v1'
def pin(raw):
 return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest(),
             git=hashlib.sha1(b'blob '+str(len(raw)).encode()+b'\0'+raw).hexdigest())
def signature(s):
 return [s.st_dev,s.st_ino,s.st_mode,s.st_size,s.st_mtime_ns,s.st_ctime_ns,s.st_nlink]
def read(path):
 before=path.lstat()
 assert stat.S_ISREG(before.st_mode) and before.st_nlink==1
 raw=path.read_bytes()
 assert len(raw)==before.st_size and signature(path.lstat())==signature(before)
 return raw,dict(**pin(raw),mode=stat.S_IMODE(before.st_mode),physical=signature(before))
def write(path,raw):
 with path.open('xb')as stream:stream.write(raw)
 got,meta=read(path);assert got==raw
 return meta
def main():
 assert not OUT.exists()
 manifest_raw,manifest_meta=read(EXEC/'own-cold-complete-manifest.json')
 manifest=json.loads(manifest_raw)
 archive_raw,archive_meta=read(EXEC/'own-cold-complete.tar.xz')
 assert archive_meta['bytes']==manifest['archive']['bytes']
 assert archive_meta['sha256']==manifest['archive']['sha256']
 assert archive_meta['git']==manifest['archive']['git_blob_sha1']
 assert archive_meta['physical']==manifest['archive']['physical']
 expected=manifest['members'];seen=[]
 with tarfile.open(EXEC/'own-cold-complete.tar.xz','r:xz')as tf:
  for item in tf:
   assert item.isreg() and item.name in expected and item.name not in seen
   raw=tf.extractfile(item).read();p=pin(raw);row=expected[item.name]
   assert p['bytes']==row['bytes'] and p['sha256']==row['sha256'] and p['git']==row['git_blob_sha1']
   assert item.mode==row['mode'] and item.size==row['bytes']
   seen.append(item.name)
 assert seen==sorted(expected)
 assert len(seen)==manifest['files'] and sum(x['bytes']for x in expected.values())==manifest['bytes']
 assert read(EXEC/'own-cold-complete.tar.xz')[1]==archive_meta
 assert read(EXEC/'own-cold-complete-manifest.json')[1]==manifest_meta
 OUT.mkdir()
 parts=[]
 for index,offset in enumerate(range(0,len(archive_raw),300000)):
  raw=archive_raw[offset:offset+300000]
  text=base64.b64encode(raw)
  assert len(text)<=400000 and base64.b64decode(text,validate=True)==raw
  name='archive-%03d.b64'%index
  meta=write(OUT/name,text)
  parts.append(dict(name=name,offset=offset,raw=pin(raw),text=meta))
 reconstructed=b''.join(base64.b64decode(read(OUT/x['name'])[0],validate=True)for x in parts)
 assert reconstructed==archive_raw
 value=dict(schema='heptatorch.combined2352.original-cold-archive-transport.v1',
  archive=archive_meta,original_manifest=manifest_meta,
  part_encoding='pure RFC4648 base64; independent raw300000B chunks',
  parts=parts,files=manifest['files'],uncompressed_regular_bytes=manifest['bytes'],
  every_original_archive_member_fully_verified=True,originals_unchanged=True,
  archive_reconstructed_exact=True,compiler_executed=False,product_executed=False,
  raw_git_pin_is_content_identity_not_individual_created_blob=True)
 raw=(json.dumps(value,sort_keys=True,indent=2)+'\n').encode()
 result=write(OUT/'index.json',raw)
 print(json.dumps(dict(index=result,archive=archive_meta,parts=len(parts),files=value['files'],
  uncompressed_regular_bytes=value['uncompressed_regular_bytes']),sort_keys=True))
if __name__=='__main__':main()
