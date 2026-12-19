#!/usr/bin/env python3
import argparse,hashlib,json,pathlib,stat
def pin(b):return {'bytes':len(b),'sha256':hashlib.sha256(b).hexdigest()}
a=argparse.ArgumentParser();a.add_argument('--directory',type=pathlib.Path,required=True);a.add_argument('--output',type=pathlib.Path,required=True);x=a.parse_args()
index=json.loads((x.directory/'reference-parts.json').read_bytes());expected={'bytes':3855760,'sha256':'3d5a157d40be7ff254deb25357ec32739befc9a37d719c6333dd7abc7231e6ad'};assert index['archive']==expected and len(index['parts'])==8
chunks=[];at=0
for item in index['parts']:
 p=x.directory/item['path'];s=p.lstat();assert stat.S_ISREG(s.st_mode) and not p.is_symlink() and s.st_nlink==1 and item['offset']==at
 b=p.read_bytes();assert pin(b)=={k:item[k]for k in ('bytes','sha256')};chunks.append(b);at+=len(b)
b=b''.join(chunks);assert pin(b)==expected
with x.output.open('xb')as f:f.write(b)
assert pin(x.output.read_bytes())==expected;print(json.dumps({'status':'PASS_COMPLETE_REFERENCE_REASSEMBLY','archive':expected,'parts':8}))
