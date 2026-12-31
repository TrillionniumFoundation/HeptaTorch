#!/usr/bin/env python3
"""Restore one explicitly lossless UTF-8 evidence envelope, create-only."""
import argparse,base64,hashlib,json,zlib
from pathlib import Path
def need(v,m):
 if not v:raise AssertionError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest(),git_blob_sha1=hashlib.sha1(b"blob "+str(len(b)).encode()+b"\0"+b).hexdigest())
p=argparse.ArgumentParser();p.add_argument("--envelope",required=True,type=Path);p.add_argument("--output",required=True,type=Path);a=p.parse_args()
need(not a.output.exists() and not a.output.is_symlink(),"fresh output required")
E=json.loads(a.envelope.read_bytes());need(E["schema"]=="exact-original-bytes.zlib-base64.v1","explicit encoding")
packed=base64.b64decode(E["data_base64"],validate=True);need(base64.b64encode(packed).decode()==E["data_base64"] and pin(packed)==E["compressed"],"whole compressed identity")
d=zlib.decompressobj();raw=d.decompress(packed,E["original"]["bytes"]+1)
need(d.eof and not d.unused_data and not d.unconsumed_tail and pin(raw)==E["original"],"exact single-stream original bytes")
raw.decode("utf-8")
with a.output.open("xb") as f:f.write(raw)
need(a.output.read_bytes()==raw,"whole output readback")
print(json.dumps({"status":"PASS_RESTORED_EXACT_ORIGINAL_BYTES","output":str(a.output),**pin(raw)},sort_keys=True))
