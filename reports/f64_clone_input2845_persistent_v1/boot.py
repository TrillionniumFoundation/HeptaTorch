import hashlib,json,os,sys
from pathlib import Path
p=json.loads(sys.stdin.buffer.read());r=Path("/data/heptatorch-root-f64clone-input2845-persistent-v1");r.mkdir()
for name in ("packet.json","controller.py"):
 b=p[name].encode();want=p["pins"][name];assert len(b)==want["bytes"] and hashlib.sha256(b).hexdigest()==want["sha256"]
 with (r/name).open("xb") as f:f.write(b)
 assert (r/name).read_bytes()==b
os.execv(sys.executable,[sys.executable,"-I","-S","-B",str(r/"controller.py")])
