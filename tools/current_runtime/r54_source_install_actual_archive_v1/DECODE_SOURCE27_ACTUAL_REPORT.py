"""Decode the fully archived installation report without changing its original bytes."""
import base64
import hashlib
import json
import os
from pathlib import Path
import zlib

ROOT=Path('/tmp/heptatorch-unified-source27-install-actual-v1')
EXPECTED={'bytes':4407956,'sha256':'25def3a7a517545218c827ec0da516488db5a45386758dee2d70d821ceb1fd4f'}

def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def unique(pairs):
 d={}
 for k,v in pairs:
  if k in d:raise ValueError('duplicate JSON field')
  d[k]=v
 return d

def main():
 e=json.loads((ROOT/'REPORT.original.json.zlib-base64.json').read_bytes(),object_pairs_hook=unique)
 assert e['decoded']==EXPECTED and e['codec']=='zlib'
 b=base64.b64decode(e['data_base64'],validate=True)
 assert pin(b)=={k:e['compressed'][k]for k in('bytes','sha256')}
 d=zlib.decompressobj();raw=d.decompress(b,EXPECTED['bytes']+1)
 assert d.eof and not d.unused_data and not d.unconsumed_tail and pin(raw)==EXPECTED
 assert raw.decode('utf-8').encode('utf-8')==raw
 p=ROOT/'REPORT.json'
 if p.exists():assert p.read_bytes()==raw
 else:
  with p.open('xb')as f:f.write(raw);f.flush();os.fsync(f.fileno())
 assert p.read_bytes()==raw
 print(json.dumps(dict(path=str(p),**pin(raw),git_sha=hashlib.sha1(b'blob '+str(len(raw)).encode()+b'\0'+raw).hexdigest(),strict_single_stream=True,full_utf8_roundtrip=True)))

if __name__=='__main__':main()
