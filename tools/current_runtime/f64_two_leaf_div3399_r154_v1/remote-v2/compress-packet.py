#!/usr/bin/env python3
import base64,gzip,hashlib,json
from pathlib import Path
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
p=Path("/dev/shm/heptatorch-ng6-f64div-r154-v1/h-v2/packet.json")
raw=p.read_bytes()
assert pin(raw)=={"bytes":1317925,"sha256":"194537816795cb9c75bf5f8fd00aa3cea69829530c34ef0e885d3e8b0a2d1761"}
g=gzip.compress(raw,compresslevel=9,mtime=0)
assert gzip.decompress(g)==raw
out=dict(schema="heptatorch.f64div3399.complete-packet-gzip.r154.v1",packet=pin(raw),gzip=pin(g),gzip_base64=base64.b64encode(g).decode())
encoded=(json.dumps(out,separators=(",",":"))+"\n").encode()
with p.with_name("h-packet-transport.json").open("xb") as f:f.write(encoded)
assert p.read_bytes()==raw and p.with_name("h-packet-transport.json").read_bytes()==encoded
print(encoded.decode(),end="")
