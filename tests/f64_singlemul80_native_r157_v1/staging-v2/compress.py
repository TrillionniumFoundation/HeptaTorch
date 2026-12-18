import base64,gzip,hashlib,json,zlib
from pathlib import Path
R=Path("/dev/shm/heptatorch-ng6-singlemul80-materialize-r157-v1")
b=(R/"packet.json").read_bytes()
assert len(b)==1051017 and hashlib.sha256(b).hexdigest()=="a065a29a4b429fbd6b3c483b3c39754f52c15c5824342528e0be3b5aaf0f0207"
g=gzip.compress(b,compresslevel=9,mtime=0)
z=zlib.decompressobj(31);a=z.decompress(g,1051018);assert z.eof and not z.unused_data and not z.unconsumed_tail and z.flush()==b"" and a==b
with (R/"packet.json.gz").open("xb") as f:f.write(g)
with (R/"packet.json.gz.b64").open("xb") as f:f.write(base64.b64encode(g))
print(json.dumps(dict(raw=dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest()),gzip=dict(bytes=len(g),sha256=hashlib.sha256(g).hexdigest()))))
