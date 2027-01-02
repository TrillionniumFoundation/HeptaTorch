#!/usr/bin/env python3
"""Recreate all declared checkpoint bytes; never execute recovered programs."""
import argparse,base64,hashlib,io,json,os,stat,zipfile
from pathlib import Path,PurePosixPath
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest(),git_blob_sha=hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest())
def same(b,x):return all(pin(b)[k]==x[k]for k in('bytes','sha256','git_blob_sha'))
def pairs(rows):
 out={}
 for k,v in rows:
  if k in out:raise ValueError('duplicate JSON key')
  out[k]=v
 return out
def parse(b):return json.loads(b,object_pairs_hook=pairs)
def main():
 a=argparse.ArgumentParser(allow_abbrev=False);a.add_argument('--capsule',type=Path,required=True);a.add_argument('--output',type=Path,required=True);q=a.parse_args();q.output.mkdir(parents=True,exist_ok=False)
 index=parse((q.capsule/'INDEX.json').read_bytes());assert index['archive']['bytes']<=16*1024*1024 and index['original_bytes']<=128*1024*1024
 data=[];offset=0
 for x in index['parts']:
  p=PurePosixPath(x['path']);assert not p.is_absolute()and '..'not in p.parts
  raw=(q.capsule/x['path']).read_bytes();assert same(raw,x);row=parse(raw);b=base64.b64decode(row['base64'],validate=True);assert row['offset']==offset and same(b,row['content'])and same(b,x['decoded']);data.append(b);offset+=len(b)
 raw=b''.join(data);assert same(raw,index['archive']);z=zipfile.ZipFile(io.BytesIO(raw));infos=z.infolist();names=[x.filename for x in infos];assert len(names)==len(set(names))==index['members']
 mb=z.read('MANIFEST.json');assert same(mb,index['manifest']);manifest=parse(mb);assert len(manifest['files'])==index['original_files'] and set(names)=={'MANIFEST.json'}|{'originals/'+n for n in manifest['files']}
 for rel,x in manifest['files'].items():
  p=PurePosixPath(rel);assert not p.is_absolute()and '..'not in p.parts and '\\'not in rel
  name='originals/'+rel;info=z.getinfo(name);assert not stat.S_ISLNK(info.external_attr>>16);b=z.read(name);assert same(b,x)and info.CRC==x['crc32'];target=q.output/'originals'/rel;target.parent.mkdir(parents=True,exist_ok=True)
  with target.open('xb')as f:assert f.write(b)==len(b)
  assert target.read_bytes()==b
 (q.output/'MANIFEST.json').write_bytes(mb)
 print(json.dumps(dict(status='PASS_COMPLETE_CHECKPOINT_BYTES_ONLY',files=len(manifest['files']),bytes=sum(x['bytes']for x in manifest['files'].values()),archive=pin(raw),no_recovered_program_executed=True,old_physical_versions_not_recreated=True),sort_keys=True))
if __name__=='__main__':main()
