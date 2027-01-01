import ast,hashlib,json,os,sys
from pathlib import Path
root=Path("/tmp/heptatorch-where-bool-half-float-v1");raw=sys.stdin.buffer.read();p=json.loads(raw);b=p["body"].encode();assert len(b)==p["bytes"] and hashlib.sha256(b).hexdigest()==p["sha256"];ast.parse(b)
dest=root/"controls/CHECK_HALF_TENSOR_FLOAT_SCALAR_BOUNDARY.v1.py"
with dest.open("xb") as f:assert f.write(b)==len(b)
assert dest.read_bytes()==b
runner=root/"controls/RUN_ONE.py";r=runner.read_bytes();assert len(r)==2388 and hashlib.sha256(r).hexdigest()=="135f3c3a6a26f1eec10111b009c5269ace8cf5db696be1b633750d632d7e6032"
os.execv(sys.executable,[sys.executable,"-I","-S","-B",str(runner),"--label","half-tensor-float-scalar-boundary-v1","--script",dest.name])
