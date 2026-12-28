import hashlib,json,os,sys
from pathlib import Path
p=Path(sys.argv[1]);r=p.read_bytes();assert hashlib.sha256(r).hexdigest()==sys.argv[2]
t=json.loads(r);b=t["entry"]["whole_utf8"].encode();assert len(b)==t["entry"]["bytes"] and hashlib.sha256(b).hexdigest()==t["entry"]["sha256"]
e=p.parent/"r47-owner-guard-root-entry-v1.py"
with e.open("xb")as f:f.write(b);f.flush();os.fsync(f.fileno())
assert e.read_bytes()==b
os.execv(sys.executable,[sys.executable,"-I","-S","-B",str(e),str(p),sys.argv[2]])
