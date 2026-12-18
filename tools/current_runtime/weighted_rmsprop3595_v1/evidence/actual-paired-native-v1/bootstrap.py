import hashlib,importlib.util,json,os,sys
from pathlib import Path
C=json.load(sys.stdin);root=Path(C["root"]);root.mkdir(exist_ok=False);source=root/"source";source.mkdir();os.umask(0o022)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
assert root.is_absolute() and len(C["files"])==16
for row in C["files"]:
 name=Path(row["path"]);assert name.name==row["path"];raw=row["content"].encode();assert pin(raw)==row["pin"]
 p=source/name
 with p.open("xb") as f:f.write(raw)
 p.chmod(0o644);assert p.read_bytes()==raw
spec=importlib.util.spec_from_file_location("joint3595_complete_builder_inverses",source/"verify_build.py")
V=importlib.util.module_from_spec(spec);spec.loader.exec_module(V);V.main()
(root/"source-materialization.json").write_text(json.dumps({r["path"]:r["pin"] for r in C["files"]},sort_keys=True,indent=2)+"\n")
argv=[sys.executable,"-I","-S","-B",str(source/"resource_build.py")]
for name in ("parent","joint3471","weighted3483","builder","compiler","linker","supervisor","repository","output"):argv+=["--"+name,C[name]]
sys.stdout.flush()
os.execv(sys.executable,argv)
