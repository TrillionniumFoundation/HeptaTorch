import hashlib,json,os,sys
from pathlib import Path
raw=sys.stdin.buffer.read()
assert len(raw)==721746 and hashlib.sha256(raw).hexdigest()=="b55e9088de9b2845ec755e9cb14316343d524328d6b00fec290ee44e1a9f7c05"
D=json.loads(raw);R=Path(D["root"]);os.umask(0o022);R.mkdir(parents=True,exist_ok=False)
for name,row in D["files"].items():
 rel=Path(name);assert not rel.is_absolute() and ".." not in rel.parts and str(rel)==name
 value=row["text"].encode();assert len(value)==row["pin"]["bytes"] and hashlib.sha256(value).hexdigest()==row["pin"]["sha256"]
 p=R/rel;p.parent.mkdir(parents=True,exist_ok=True)
 with p.open("xb") as f:f.write(value)
 assert p.read_bytes()==value
p=R/"frozen-package.json"
with p.open("xb") as f:f.write(raw)
assert p.read_bytes()==raw
os.execv("/usr/bin/python3.12",["/usr/bin/python3.12","-I","-S","-B",str(R/"controller.py"),"--packet",str(p),"--packet-sha256","b55e9088de9b2845ec755e9cb14316343d524328d6b00fec290ee44e1a9f7c05"])
