import hashlib,json,os,sys
from pathlib import Path
p=json.loads(sys.stdin.buffer.read());root=Path("/data/heptatorch-root-f64-matmul-unary-input216-reference-v1")
for name in ("packet.json","controller.py"):
 b=p[name].encode();want=p["pins"][name];assert len(b)==want["bytes"] and hashlib.sha256(b).hexdigest()==want["sha256"]
 dest=Path(str(root)+"."+name)
 with dest.open("xb") as f:f.write(b)
 assert dest.read_bytes()==b
os.execv(sys.executable,[sys.executable,"-I","-S","-B",str(root)+".controller.py"])
