import hashlib,json,os,pathlib,runpy,sys
p=json.load(sys.stdin);root=pathlib.Path(p["root"]);root.mkdir(parents=True,exist_ok=False);os.umask(0o022)
for row in p["files"]:
 rel=pathlib.PurePosixPath(row["path"]);assert not rel.is_absolute() and ".." not in rel.parts
 raw=row["content"].encode();assert len(raw)==row["bytes"] and hashlib.sha256(raw).hexdigest()==row["sha256"]
 dst=root/str(rel);dst.parent.mkdir(parents=True,exist_ok=True)
 with dst.open("xb") as f:f.write(raw);f.flush();os.fsync(f.fileno())
 dst.chmod(0o644);assert dst.read_bytes()==raw

pkg=root/pathlib.PurePosixPath(p["script"]).parent
inv=json.loads((pkg/"source33-inverse.json").read_bytes());original=(pkg/"basis-source33-controller-v1.py").read_bytes();derived=(root/p["script"]).read_bytes()
assert len(original)==inv["original"]["bytes"] and hashlib.sha256(original).hexdigest()==inv["original"]["sha256"]
assert len(derived)==inv["derived"]["bytes"] and hashlib.sha256(derived).hexdigest()==inv["derived"]["sha256"]
x=original.decode()
for edit in inv["edits"]:
 assert x.count(edit["original"])==1;x=x.replace(edit["original"],edit["derived"])
assert x.encode()==derived
for edit in reversed(inv["edits"]):
 assert x.count(edit["derived"])==1;x=x.replace(edit["derived"],edit["original"])
assert x.encode()==original
import ast
for source in (original,derived):ast.parse(source)
runpy.run_path(str(root/p["script"]),run_name="__main__")
