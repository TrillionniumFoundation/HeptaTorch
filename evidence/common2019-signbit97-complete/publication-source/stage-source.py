import sys,json,ast,hashlib,os
from pathlib import Path
root=Path("/home/qian-qi/heptatorch-1b03-signbit97-publication-v1");root.mkdir(exist_ok=False);os.umask(0o077)
payload=json.loads(sys.stdin.buffer.read())
for name,text in payload.items():
 p=root/name;assert p.parent==root;p.open("x").write(text)
a=(root/"publisher.py").read_text();b=(root/"upstream-add-publisher.py").read_text();q=json.loads((root/"publisher-derivation.json").read_text())
assert hashlib.sha256(b.encode()).hexdigest()==q["upstream_add_publisher_sha256"]
for edit in reversed(q["edits"]):
 assert a.count(edit["next"])==edit["count"];a=a.replace(edit["next"],edit["old"])
assert a==b
for name in ("publisher.py","upstream-add-publisher.py"):ast.parse((root/name).read_text(),filename=name)
files={p.name:dict(bytes=p.stat().st_size,sha256=hashlib.sha256(p.read_bytes()).hexdigest())for p in root.iterdir()if p.is_file()}
r=dict(status="PASS_EXACT_PUBLICATION_NAMESPACE_INVERSE_AND_AST",files=files,publication_executed=False)
(root/"source-validation.json").write_text(json.dumps(r,sort_keys=True,indent=2)+"\n");print(json.dumps(r,sort_keys=True),flush=True)
