import hashlib,json,sys
from pathlib import Path
p=json.load(sys.stdin);r=Path(p["root"]);r.mkdir(parents=True,exist_ok=False)
for name,text in p["files"].items():
 b=text.encode();assert len(b)==p["pins"][name]["bytes"] and hashlib.sha256(b).hexdigest()==p["pins"][name]["sha256"];q=r/name;q.write_bytes(b)
sys.argv=[str(r/"stage.py")];exec(compile((r/"stage.py").read_bytes(),str(r/"stage.py"),"exec",dont_inherit=True,optimize=0),{"__name__":"__main__","__file__":str(r/"stage.py")})
