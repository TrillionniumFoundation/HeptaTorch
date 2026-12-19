#!/usr/bin/env python3
"""Losslessly package complete consumer sources and actual source-gate reports."""
import argparse,base64,gzip,hashlib,json,stat
from pathlib import Path
def pin(raw):return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def encoded(value):return (json.dumps(value,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def main():
 p=argparse.ArgumentParser(allow_abbrev=False)
 for n in ('sources','gates','output'):p.add_argument('--'+n,required=True,type=Path)
 a=p.parse_args();assert not a.output.exists();blobs={};files={};groups={}
 for label,root in (('sources',a.sources),('actual-source-gates',a.gates)):
  names=[]
  for f in sorted(root.rglob('*')):
   assert not f.is_symlink()
   if not f.is_file():continue
   s=f.stat();assert stat.S_IMODE(s.st_mode)==0o644 and s.st_nlink==1
   raw=f.read_bytes();z=f.stat();assert all(getattr(s,k)==getattr(z,k) for k in ('st_dev','st_ino','st_size','st_mode','st_mtime_ns','st_ctime_ns'))
   identity=pin(raw);name=label+'/'+f.relative_to(root).as_posix();files[name]=dict(identity,mode=0o644)
   sha=identity['sha256'];text=raw.decode();assert sha not in blobs or blobs[sha]==text;blobs[sha]=text;names.append(name)
  groups[label]=names
 assert len([n for n in files if n.startswith('sources/f32/')])==172
 assert len([n for n in files if n.startswith('sources/f64/')])==185
 for variant in ('f32','f64'):
  report=json.loads((a.gates/variant/'report.json').read_bytes());assert report['status']=='PASS_COMPLETE3708_CONSUMER_SOURCES_AND_ALL_ORIGINAL_GATES'
 doc=dict(schema='heptatorch.complete-utf8-source-bundle.v1',files=files,blobs=blobs,groups=groups,original_physical_inodes_claimed=False,original_observers_executed=False)
 raw=encoded(doc);packed=gzip.compress(raw,compresslevel=9,mtime=0);a.output.mkdir(parents=True,exist_ok=False)
 (a.output/'complete-consumers.json.gz').write_bytes(packed);rows=[]
 for ordinal,start in enumerate(range(0,len(packed),45000)):
  part=packed[start:start+45000];text=base64.b64encode(part)+b'\n';name=f'part-{ordinal:04d}.b64'
  (a.output/name).write_bytes(text);rows.append(dict(path=name,offset=start,decoded=pin(part),encoded=pin(text)))
 index=dict(schema='heptatorch.complete-utf8-source-bundle-transport.v1',archive=pin(packed),uncompressed=pin(raw),files=files,groups=groups,chunks=rows,unique_whole_blobs=len(blobs))
 (a.output/'index.json').write_bytes(encoded(index));print(json.dumps(dict(archive=pin(packed),raw=pin(raw),files=len(files),source_files=357,unique_whole_blobs=len(blobs),chunks=len(rows),index=pin(encoded(index))),sort_keys=True))
if __name__=='__main__':main()
