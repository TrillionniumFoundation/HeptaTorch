#!/usr/bin/env python3
"""Restore the complete eight local-model Owner artifacts into a new directory."""
from pathlib import Path
import base64,hashlib,json,sys,zlib
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest(),git_blob_sha1=hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest())
def main():
 assert len(sys.argv)==3
 capsule=Path(sys.argv[1]);out=Path(sys.argv[2]);data=json.loads(capsule.read_bytes())
 assert data['schema']=='heptatorch.vjp166.complete-model-owner-transport.v1'
 assert len(data['files'])==8 and len({x['path']for x in data['files']})==8 and not out.exists()
 decoded=[]
 for row in data['files']:
  assert Path(row['path']).name==row['path']and row['path'].endswith('.bin')
  compressed=base64.b64decode(row['compressed_base64'],validate=True);assert pin(compressed)==row['compressed']
  d=zlib.decompressobj();raw=d.decompress(compressed,row['raw']['bytes']+1)
  assert len(raw)==row['raw']['bytes']and d.eof and not d.unused_data and not d.unconsumed_tail and pin(raw)==row['raw']
  decoded.append((row['path'],raw))
 out.mkdir(mode=0o700)
 for name,raw in decoded:
  path=out/name
  with path.open('xb')as f:f.write(raw)
  assert path.read_bytes()==raw
 print(json.dumps(dict(status='PASS_COMPLETE_OWNER_TRANSPORT_ONLY',files=len(decoded),bytes=sum(len(b)for _,b in decoded),input=pin(capsule.read_bytes())),sort_keys=True))
if __name__=='__main__':main()
