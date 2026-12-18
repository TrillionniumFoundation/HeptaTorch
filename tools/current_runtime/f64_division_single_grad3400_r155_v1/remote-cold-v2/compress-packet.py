#!/usr/bin/env python3
import base64,gzip,hashlib,json
from pathlib import Path
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
p=Path("/dev/shm/heptatorch-ng6-singlediv3400-r155-v1/h-v2-packet.json")
raw=p.read_bytes()
assert pin(raw)=={"bytes":1384071,"sha256":"740127a49e6764b8aa693d9c31fbb0f2f027676a27642fa64327405e64f45819"}
g=gzip.compress(raw,compresslevel=9,mtime=0)
assert gzip.decompress(g)==raw
out=dict(schema="heptatorch.singlediv3400.complete-packet-gzip.r155.v2",packet=pin(raw),gzip=pin(g),gzip_base64=base64.b64encode(g).decode())
encoded=(json.dumps(out,separators=(",",":"))+"\n").encode()
with p.with_name("h-v2-packet-transport.json").open("xb") as f:f.write(encoded)
assert p.read_bytes()==raw and p.with_name("h-v2-packet-transport.json").read_bytes()==encoded
print(encoded.decode(),end="")
