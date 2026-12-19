import hashlib,json
from pathlib import Path
f=Path("/home/qian-qi/.local/state/hepta-runtime-mac-worker/jobs/1a28c2fb240-774e-70ac/launch.json").read_bytes()
assert len(f)==820 and hashlib.sha256(f).hexdigest()=="4b71a524c87c3c1fade9c8d00adc316be902e4723ff18fa9a28053cbe3342050"
d=json.loads(f)
assert d["request_digest"]=="5d4e9f6e71351e74274506ed09aaf69e7199daf35294561274484df92ddd0264"
old="/tmp/HeptaTorch-adam-addcdiv-order3700-diagnostic-H-v1"
new="/tmp/HeptaTorch-adam-addcdiv-order3700-diagnostic-H-v2"
assert not Path(old).exists() and not Path(new).exists()
p=Path("/tmp/HeptaTorch-adam-addcdiv-order3700-parent-extract-v1.py")
b=p.read_bytes()
assert len(b)==2056 and hashlib.sha256(b).hexdigest()=="e54c5a5023c37a9997e88ebf61eac1fb0ceffda4b97765506667a097183af03a"
assert b.count(old.encode())==1
v=b.replace(old.encode(),new.encode())
assert v.replace(new.encode(),old.encode())==b
exec(compile(v,str(p),"exec"))
