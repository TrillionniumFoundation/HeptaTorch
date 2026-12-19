#!/usr/bin/env python3
from pathlib import Path
import argparse,base64,hashlib,json,zlib
GZIP=dict(bytes=342952,sha256='b0d09efa035d00b696bbc17590a58f4e7c90568ba8cddcae47436205eca92853')
RAW=dict(bytes=1372790,sha256='be0eee96b8e69b0bfdb5dd6796b6654e31e3e5aa625de80b9bfb29be47bee1db')
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def main():
 p=argparse.ArgumentParser(allow_abbrev=False);p.add_argument('--input',type=Path,required=True);p.add_argument('--output',type=Path,required=True);a=p.parse_args()
 text=a.input.read_bytes();assert b'\n'not in text and b'\r'not in text
 b=base64.b64decode(text,validate=True);assert pin(b)==GZIP
 d=zlib.decompressobj(31);raw=d.decompress(b,RAW['bytes']+1);raw+=d.flush();assert d.eof and not d.unused_data and not d.unconsumed_tail and pin(raw)==RAW
 rows=json.loads(raw)['files'];assert len(rows)==71 and len({r['path']for r in rows})==71
 for r in rows:
  rb=base64.b64decode(r['base64'],validate=True);assert pin(rb)=={k:r[k]for k in('bytes','sha256')}and hashlib.sha1(b'blob '+str(len(rb)).encode()+b'\0'+rb).hexdigest()==r['git_blob']
 with a.output.open('xb')as f:f.write(b)
 a.output.chmod(0o644);assert a.output.read_bytes()==b
 print(json.dumps(dict(status='PASS_COMPLETE71_FROZEN_SOURCE_BUNDLE_RESTORATION',archive=GZIP,raw=RAW,files=71,native_executed=False,Torch_executed=False),sort_keys=True))
if __name__=='__main__':main()

