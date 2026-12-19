import hashlib,json,os,sys
from pathlib import Path
d=json.loads(sys.stdin.read());raw=d["source"].encode();assert {"bytes":len(raw),"sha256":hashlib.sha256(raw).hexdigest()}==d["pin"]
os.umask(0o022);r=Path("/tmp/HeptaTorch-capacity-refinement3838-archiver-source-H-v1");r.mkdir(parents=True,exist_ok=False);p=r/"archive_complete.py";p.write_bytes(raw);p.chmod(0o644);assert p.read_bytes()==raw
os.execv(sys.executable,[sys.executable,"-I","-S","-B",str(p)])
