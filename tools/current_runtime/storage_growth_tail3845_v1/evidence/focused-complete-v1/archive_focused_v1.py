#!/usr/bin/env python3
"""Preserve complete original component sources, raw frames, and both driver histories."""
from pathlib import Path
import hashlib,json,stat,tarfile,io,os
W=Path(__file__).resolve().parent;OUT=W/'focused-complete-v1'
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def encode(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def ident(s):return[s.st_dev,s.st_ino,s.st_size,stat.S_IMODE(s.st_mode),s.st_nlink,s.st_mtime_ns,s.st_ctime_ns]
def main():
 OUT.mkdir(exist_ok=False)
 directories=['source-package','derived-v1','focused-native-v1','focused-native-v2','focused-native-observation-v1','focused-native-observation-v2']
 paths=sorted([p for n in directories for p in(W/n).rglob('*')if p.is_file()]+[W/n for n in['focused-source-v2.json','whole-source-check-v1.json','whole-source-check-v2.json']])
 assert len(paths)==len(set(paths))
 rows=[]
 with tarfile.open(OUT/'originals.tar.xz','w:xz',preset=3)as tf:
  for p in paths:
   s=p.lstat();assert stat.S_ISREG(s.st_mode)and s.st_nlink==1 and not p.is_symlink();b=p.read_bytes();assert ident(p.lstat())==ident(s)
   name=p.relative_to(W).as_posix();row=dict(path=name,mode=stat.S_IMODE(s.st_mode),physical_identity=ident(s),**pin(b));rows.append(row)
   t=tarfile.TarInfo(name);t.size=len(b);t.mode=row['mode'];t.mtime=s.st_mtime_ns//1000000000;tf.addfile(t,io.BytesIO(b))
 index=dict(schema='heptatorch.storagegrowth3845.focused.complete.v1',files=rows,files_count=len(rows),original_bytes=sum(r['bytes']for r in rows),qualification='430_COMPONENT_FRAMES_ONLY_NOT_WHOLE_RUNTIME',historical_driver_v1_failure_preserved=True)
 (OUT/'complete-index.json').write_bytes(encode(index))
 checked=[]
 with tarfile.open(OUT/'originals.tar.xz','r:xz')as tf:
  for t,r in zip(tf,rows,strict=True):
   assert t.isfile()and t.name==r['path']and t.mode==r['mode'];b=tf.extractfile(t).read();assert pin(b)=={k:r[k]for k in('bytes','sha256')};checked.append(t.name)
 for p,r in zip(paths,rows,strict=True):assert ident(p.lstat())==r['physical_identity'] and pin(p.read_bytes())=={k:r[k]for k in('bytes','sha256')}
 raw=(OUT/'originals.tar.xz').read_bytes();report=dict(status='PASS_COMPLETE_ORIGINALS_ARCHIVE_AND_WHOLE_READBACK',archive=pin(raw),index=pin((OUT/'complete-index.json').read_bytes()),files=len(rows),original_bytes=index['original_bytes'],complete_members_whole_bytes_and_modes_equal=True,all_input_identities_unchanged=True,compiler_executed=False,native_executed=False)
 (OUT/'report.json').write_bytes(encode(report));print(json.dumps(report,sort_keys=True))
if __name__=='__main__':main()
