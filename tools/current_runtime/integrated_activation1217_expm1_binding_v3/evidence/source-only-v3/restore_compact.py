#!/usr/bin/env python3
"""Restore the explicitly catalogued compact source-only increment; no runtime qualification."""
import argparse,hashlib,json,os,stat,tarfile
from pathlib import Path,PurePosixPath
def sha(raw):return hashlib.sha256(raw).hexdigest()
def main():
 p=argparse.ArgumentParser();p.add_argument('--index',type=Path,required=True);p.add_argument('--parts-directory',type=Path,required=True);p.add_argument('--output',type=Path,required=True);a=p.parse_args()
 index=json.loads(a.index.read_bytes());assert index['schema']=='heptatorch.expm-common1217.compact-source-archive-index.v1'
 assert not a.output.exists(),'create-only output'
 chunks=[]
 for row in index['parts']:
  q=a.parts_directory/row['name'];s=q.lstat();assert stat.S_ISREG(s.st_mode) and s.st_nlink==1
  b=q.read_bytes();assert len(b)==row['bytes'] and sha(b)==row['sha256'];chunks.append(b)
 blob=b''.join(chunks);assert len(blob)==index['archive_bytes'] and sha(blob)==index['archive_sha256']
 import io
 with tarfile.open(fileobj=io.BytesIO(blob),mode='r:xz') as tf:
  members=tf.getmembers();assert [x.name for x in members]==index['tar_member_order']
  assert len({x.name for x in members})==len(members)
  for m in members:
   pos=PurePosixPath(m.name);assert m.isfile() and not pos.is_absolute() and '..' not in pos.parts and '\\\\' not in m.name
  mf=tf.extractfile(members[0]).read();assert members[0].name=='MANIFEST.json' and sha(mf)==index['member_manifest_sha256']
  catalog=json.loads(mf);assert [x['path'] for x in catalog['files']]==[x.name for x in members[1:]]
  a.output.mkdir(parents=True)
  count=0;total=0
  for m,row in zip(members[1:],catalog['files']):
   pos=PurePosixPath(m.name);assert m.isfile() and not pos.is_absolute() and '..' not in pos.parts and '\\' not in m.name
   assert m.size==row['bytes'] and m.mode==row['mode']
   raw=tf.extractfile(m).read();assert len(raw)==row['bytes'] and sha(raw)==row['sha256']
   target=a.output.joinpath(*pos.parts);target.parent.mkdir(parents=True,exist_ok=True)
   with target.open('xb') as f:f.write(raw)
   os.chmod(target,row['mode']);s=target.lstat();assert stat.S_ISREG(s.st_mode) and s.st_nlink==1 and stat.S_IMODE(s.st_mode)==row['mode']
   assert target.read_bytes()==raw;count+=1;total+=len(raw)
  result=dict(schema='heptatorch.expm-common1217.compact-source-restoration.v1',status='PASS_ALL_DECLARED_BYTES_AND_MODES',files=count,bytes=total,member_manifest_sha256=sha(mf),archive_sha256=index['archive_sha256'],native_qualification_transferred=False)
  print(json.dumps(result,sort_keys=True))
if __name__=='__main__':main()
