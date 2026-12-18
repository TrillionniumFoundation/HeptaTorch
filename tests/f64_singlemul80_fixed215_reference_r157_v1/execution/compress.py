#!/usr/bin/env python3
import base64,gzip,hashlib,json
from pathlib import Path
p=Path("/dev/shm/heptatorch-ng6-singlemul3400-r157-v1/reference-input/packet.json")
raw=p.read_bytes()
assert len(raw)==816121 and hashlib.sha256(raw).hexdigest()=="4fdfd2ee008014525414472d6f43958475af6abc7dee9529368f7c4a20b61397"
g=gzip.compress(raw,compresslevel=9,mtime=0)
assert gzip.decompress(g)==raw
for name,b in (("packet.json.gz",g),("packet.json.gz.b64",(base64.b64encode(g).decode()+"\n").encode())):
 q=p.parent/name
 with q.open("xb") as f:f.write(b)
 assert q.read_bytes()==b
print(json.dumps({name:dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest()) for name,b in (("packet",raw),("gzip",g),("base64",(base64.b64encode(g).decode()+"\n").encode()))}))
