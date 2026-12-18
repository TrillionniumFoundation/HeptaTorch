#!/usr/bin/env python3
import base64,gzip,hashlib,json
from pathlib import Path
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
p=Path("/dev/shm/heptatorch-ng6-singlediv3400-r155-v1/reference-h-packet.json")
raw=p.read_bytes()
assert pin(raw)=={"bytes":532286,"sha256":"647cf8da96dddbd4ea1f3f94803889024f4d6840f1003e81b234f1ec389e6ea0"}
g=gzip.compress(raw,compresslevel=9,mtime=0)
assert gzip.decompress(g)==raw
out=dict(schema="heptatorch.singlediv80.reference-packet-gzip.r155.v1",packet=pin(raw),gzip=pin(g),gzip_base64=base64.b64encode(g).decode())
encoded=(json.dumps(out,separators=(",",":"))+"\n").encode()
with p.with_name("reference-h-packet-transport.json").open("xb") as f:f.write(encoded)
assert p.read_bytes()==raw and p.with_name("reference-h-packet-transport.json").read_bytes()==encoded
print(encoded.decode(),end="")
