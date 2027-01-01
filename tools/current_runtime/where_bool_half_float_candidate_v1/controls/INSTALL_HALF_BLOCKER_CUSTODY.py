import ast,hashlib,json,os,sys
from pathlib import Path
root=Path("/tmp/heptatorch-where-bool-half-float-v1")
data=json.loads(sys.stdin.buffer.read());assert set(data)=={"SEAL_HALF_PROVIDER_BLOCKER.py","EXPORT_HALF_PROVIDER_BLOCKER.py"}
for name,item in data.items():
 b=item["body"].encode();assert len(b)==item["bytes"] and hashlib.sha256(b).hexdigest()==item["sha256"];ast.parse(b)
 with (root/"controls"/name).open("xb") as f:assert f.write(b)==len(b)
 assert(root/"controls"/name).read_bytes()==b
os.execv(sys.executable,[sys.executable,"-I","-S","-B",str(root/"controls/SEAL_HALF_PROVIDER_BLOCKER.py")])
