import hashlib,json,os,sys
from pathlib import Path
raw=sys.stdin.buffer.read(1048577)
assert len(raw)<=1048576
p=json.loads(raw)
assert p["schema"]=="heptatorch.retained96.two-report-readback-bootstrap.r151.v1"
assert set(p["files"])=={"copy.py","config.json"}
root=Path("/data/heptatorch-retained96-two-report-copy-request-r151-v1")
assert not root.exists()
for name,row in p["files"].items():
    data=row["text"].encode()
    assert len(data)==row["bytes"] and hashlib.sha256(data).hexdigest()==row["sha256"]
root.mkdir()
for name,row in p["files"].items():
    path=root/name
    with path.open("xb") as f:f.write(row["text"].encode())
    assert path.read_bytes()==row["text"].encode()
os.execv("/usr/bin/python3",["/usr/bin/python3","-I","-S","-B",str(root/"copy.py"),"--config",str(root/"config.json")])
