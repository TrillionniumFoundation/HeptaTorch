import hashlib,importlib.util,json,sys
from pathlib import Path
raw=sys.stdin.buffer.read();assert len(raw)==303028 and hashlib.sha256(raw).hexdigest()=="ff161480d297aafada2741ad3a2c40e42e52863e9fb684b66bb736d9de04525e"
C=json.loads(raw);R=Path(C["root"]);assert str(R)=="/data/heptatorch-ng6-sub36-native-r153-v2";R.mkdir(parents=True,exist_ok=False)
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
