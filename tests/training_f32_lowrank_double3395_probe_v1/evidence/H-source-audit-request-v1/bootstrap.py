import ast,hashlib,json,runpy,sys
from pathlib import Path
p=json.load(sys.stdin);r=Path(p["root"]);r.mkdir(exist_ok=False);s=r/"source";s.mkdir()
for name,v in p["files"].items():
 q=s/name;assert q.parent==s and hashlib.sha256(v["text"].encode()).hexdigest()==v["sha256"] and len(v["text"].encode())==v["bytes"]
 with q.open("xb") as f:f.write(v["text"].encode())
 if name.endswith(".py"):ast.parse(q.read_bytes())
sys.argv=[str(s/"source_audit.py"),"--source","/tmp/HeptaTorch-f32-double3395-native-H-v1/build/composed/aggregate.hepta","--native","/tmp/HeptaTorch-f32-double3395-native-H-v1/build/native-first/heptatorch","--output",str(r/"readback")]
runpy.run_path(str(s/"source_audit.py"),run_name="__main__")
