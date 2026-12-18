import ast,hashlib,json,os,runpy,sys
from pathlib import Path
os.umask(0o022);p=json.load(sys.stdin);r=Path(p["root"]);r.mkdir(exist_ok=False)
raw=p["entry"].encode();assert len(raw)==p["pin"]["bytes"] and hashlib.sha256(raw).hexdigest()==p["pin"]["sha256"]
ast.parse(raw)
with (r/"reference-entry.py").open("xb") as f:f.write(raw)
with (r/"entry-source.json").open("x") as f:json.dump(p["pin"],f,sort_keys=True)
sys.argv=[str(r/"reference-entry.py")]
runpy.run_path(str(r/"reference-entry.py"),run_name="__main__")
