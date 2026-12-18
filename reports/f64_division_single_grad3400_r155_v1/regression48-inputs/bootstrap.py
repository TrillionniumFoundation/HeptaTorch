import hashlib,json,os,stat,sys,zlib
from pathlib import Path
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def read(p):
 p=Path(p);a=p.lstat();assert stat.S_ISREG(a.st_mode) and not p.is_symlink();b=p.read_bytes();z=p.lstat();assert all(getattr(a,k)==getattr(z,k) for k in ("st_dev","st_ino","st_mode","st_size","st_mtime_ns","st_ctime_ns"));return b
assert __debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode
raw=read("/data/heptatorch-ng6-div48-regression3400-native-input-r155-v1.json");expected={"bytes":532643,"sha256":"9871f79f83b86efdf2701ced7bee87a9775f9733018159ca9c77489ed56654ea"};assert pin(raw)==expected
C=json.loads(raw);R=Path(C["root"]);assert str(R)=="/data/heptatorch-ng6-div48-regression3400-native-r155-v1";assert len(C["files"])==51;os.umask(0o022);R.mkdir(parents=True,exist_ok=False)
for name,row in C["files"].items():
 rel=Path(name);assert not rel.is_absolute() and ".." not in rel.parts and str(rel)==name
 b=row["text"].encode();assert pin(b)==dict(bytes=row["bytes"],sha256=row["sha256"]);q=R/rel;q.parent.mkdir(parents=True,exist_ok=True)
 with q.open("xb") as f:f.write(b)
 assert read(q)==b
 if name.endswith(".py"):compile(b,str(q),"exec",dont_inherit=True,optimize=0)
assert pin(read(R/"probe/source-index.json"))==C["source_manifest"]=={"bytes":7076,"sha256":"e52543f08b89dc3acc67334bf33f3a61728efb8d2deb2c6cdb68eed3a63f4052"}
binding=(json.dumps(dict(path="/data/heptatorch-ng6-div48-regression3400-native-input-r155-v1.json",encoding="utf-8-json",packet=expected),sort_keys=True,indent=2)+"\n").encode()
for name,b in (("frozen-package.json",raw),("upload-binding.json",binding)):
 q=R/name
 with q.open("xb") as f:f.write(b)
 assert read(q)==b
os.execv("/usr/bin/python3.12",["/usr/bin/python3.12","-I","-S","-B",str(R/"controller.py"),"--root",str(R)])
