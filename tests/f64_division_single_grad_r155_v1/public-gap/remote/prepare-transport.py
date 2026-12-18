import ast,base64,gzip,hashlib,json
from pathlib import Path
R=Path("/dev/shm/heptatorch-ng6-singlediv-public-gap-r155-v1")
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
raw=(R/"packet.json").read_bytes();assert pin(raw)=={"bytes":110731,"sha256":"4406899d34f8842b6e0051f113cc0be1e0122a59c1e9d928ec83831e5ddc9d04"}
C=json.loads(raw);assert len(C["files"])==5
for n,row in C["files"].items():
 b=(R/n).read_bytes();assert b==row["text"].encode() and pin(b)==dict(bytes=row["bytes"],sha256=row["sha256"])
 if n.endswith(".py"):ast.parse(b);compile(b,str(R/n),"exec",dont_inherit=True,optimize=0)
gz=gzip.compress(raw,mtime=0)
with (R/"packet.json.gz").open("xb") as f:f.write(gz)
assert (R/"packet.json.gz").read_bytes()==gz
print(json.dumps(dict(packet=pin(raw),gzip=pin(gz),data_base64=base64.b64encode(gz).decode(),python_AST_passed=True)))
