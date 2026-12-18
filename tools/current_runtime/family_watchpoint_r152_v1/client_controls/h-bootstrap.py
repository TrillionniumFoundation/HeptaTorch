import hashlib,json,sys
from pathlib import Path
p=json.load(sys.stdin);r=Path(p["root"]);r.mkdir(parents=True,exist_ok=False)
for name,text in p["files"].items():
 b=text.encode();assert len(b)==p["pins"][name]["bytes"] and hashlib.sha256(b).hexdigest()==p["pins"][name]["sha256"];(r/name).write_bytes(b)
sys.argv=[str(r/"selftest.py")];exec(compile((r/"selftest.py").read_bytes(),str(r/"selftest.py"),"exec",dont_inherit=True,optimize=0),{"__name__":"__main__","__file__":str(r/"selftest.py")})
