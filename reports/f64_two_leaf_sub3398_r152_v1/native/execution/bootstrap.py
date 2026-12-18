import hashlib,importlib.util,json,sys
from pathlib import Path
raw=sys.stdin.buffer.read();assert len(raw)==302777 and hashlib.sha256(raw).hexdigest()=="ffa186da183683a218fb7d3f8d4791dc69618e4e13eea4ec6db1d246603173c5"
C=json.loads(raw);R=Path(C["root"]);assert str(R)=="/data/heptatorch-ng6-sub36-native-r152-v1";R.mkdir(parents=True,exist_ok=False)
for name,row in C["files"].items():
 p=R/name;assert not Path(name).is_absolute() and ".." not in Path(name).parts
 b=row["text"].encode();assert len(b)==row["bytes"] and hashlib.sha256(b).hexdigest()==row["sha256"]
 p.parent.mkdir(parents=True,exist_ok=True)
 with p.open("xb") as f:f.write(b)
 assert p.read_bytes()==b
 if name.endswith(".py"):compile(b,str(p),"exec",dont_inherit=True,optimize=0)
assert hashlib.sha256((R/"probe/source-index.json").read_bytes()).hexdigest()==C["source_manifest"]["sha256"]
sys.argv=[str(R/"controller.py"),"--root",str(R)]
s=importlib.util.spec_from_file_location("sub36_frozen_native_controller",R/"controller.py");m=importlib.util.module_from_spec(s);s.loader.exec_module(m);raise SystemExit(m.main())
