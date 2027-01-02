#!/usr/bin/env python3
"""Restore one complete immutable zlib carrier, with strict whole-byte checks."""
import argparse,base64,hashlib,json,os,resource,signal,zlib
from pathlib import Path
resource.setrlimit(resource.RLIMIT_CPU,(10,10));resource.setrlimit(resource.RLIMIT_AS,(268435456,268435456));signal.alarm(15);os.nice(max(0,19-os.nice(0)))
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest(),git_blob_sha=hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest())
a=argparse.ArgumentParser();a.add_argument('--carrier',type=Path,required=True);a.add_argument('--output',type=Path,required=True);q=a.parse_args()
p=json.loads(q.carrier.read_bytes());z=base64.b64decode(p['base64'],validate=True);assert pin(z)==p['zlib']
d=zlib.decompressobj();raw=d.decompress(z)+d.flush();assert d.eof and not d.unused_data and not d.unconsumed_tail and pin(raw)==p['content']
with q.output.open('xb')as f:assert f.write(raw)==len(raw)
assert q.output.read_bytes()==raw
print(json.dumps(dict(status='PASS_COMPLETE_CARRIER_INVERSE',content=pin(raw))))
