#!/usr/bin/env python3
"""Materialize the complete unchanged5324-file manifest before the original restore."""
import argparse,base64,gzip,hashlib,json,os
from pathlib import Path
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest(),blob=hashlib.sha1(('blob '+str(len(b))+'\0').encode()+b).hexdigest())
def need(v,m):
    if not v:raise AssertionError(m)
p=argparse.ArgumentParser(allow_abbrev=False);p.add_argument('--package',type=Path,required=True);a=p.parse_args()
b=(a.package/'packet.json').read_bytes();need(hashlib.sha256(b).hexdigest()=='583006a34a489c20c56c24407546e998d6ec8b8712cf66d336550bff098e263a','whole caller-fixed original packet')
packet=json.loads(b)
enc=(a.package/'files.json.gz.b64').read_bytes()
need(len(enc)==837681 and hashlib.sha256(enc).hexdigest()=='b2dafdc95707744d535e1beda8d101eff7bdd9740249071dc7b646dee3375a3e','whole original compressed manifest representation')
need(enc.endswith(b'\n') and b'\n' not in enc[:-1],'single terminal newline')
raw=gzip.decompress(base64.b64decode(enc[:-1],validate=True));need(pin(raw)==packet['files'],'complete original manifest bytes')
target=a.package/'files.json'
with target.open('xb') as f:f.write(raw)
target.chmod(0o644);need(target.read_bytes()==raw,'full original manifest readback')
print(json.dumps(dict(status='PASS_MATERIALIZED_COMPLETE_ORIGINAL5324_MANIFEST_ONLY',manifest=pin(raw),native_or_reference_reexecuted=False),sort_keys=True))
