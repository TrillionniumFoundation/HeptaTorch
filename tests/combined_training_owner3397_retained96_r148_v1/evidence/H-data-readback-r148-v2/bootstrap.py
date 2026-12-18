import hashlib,json,os,stat,sys
from pathlib import Path
raw=sys.stdin.buffer.read(1048577)
assert len(raw)<=1048576
payload=json.loads(raw)
assert payload["schema"]=="heptatorch.retained96.data-only-archive-launch.r148.v2"
stage=Path("/data/heptatorch-combined3397-retained96-data-request-r148-v2")
assert not stage.exists()
assert set(payload["files"])=={"archive.py","config.json"}
for name,row in payload["files"].items():
    data=row["content"].encode()
    assert len(data)==row["bytes"] and hashlib.sha256(data).hexdigest()==row["sha256"]
stage.mkdir()
for name,row in payload["files"].items():
    path=stage/name
    data=row["content"].encode()
    with path.open("xb") as stream: stream.write(data)
    assert path.read_bytes()==data and stat.S_ISREG(path.lstat().st_mode) and path.lstat().st_nlink==1
os.execv("/usr/bin/python3",["/usr/bin/python3","-I","-S","-B",str(stage/"archive.py"),"--config",str(stage/"config.json")])
