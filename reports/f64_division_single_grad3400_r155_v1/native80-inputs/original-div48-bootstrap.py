import hashlib,json,os,stat,sys,zlib
from pathlib import Path
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def read(p):
 p=Path(p);a=p.lstat();assert stat.S_ISREG(a.st_mode) and not p.is_symlink();b=p.read_bytes();z=p.lstat();assert all(getattr(a,k)==getattr(z,k) for k in ("st_dev","st_ino","st_mode","st_size","st_mtime_ns","st_ctime_ns"));return b
assert __debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode
g=read("/data/heptatorch-ng6-div48-native-input-r154-v1.json.gz");assert pin(g)=={"bytes":104977,"sha256":"a29bc411284db013a7276baf534c4cfcecb4dd5401f8d22949d930bb5030236e"}
expected={"bytes":453443,"sha256":"3dab80c50d9e81ff316ea99679fdc8a76f694a37994a8ffef6dd9eca4de82364"}
d=zlib.decompressobj(31);raw=d.decompress(g,expected["bytes"]+1);assert not d.unconsumed_tail;raw+=d.flush()
assert d.eof and not d.unused_data and not d.unconsumed_tail and pin(raw)==expected
C=json.loads(raw);R=Path(C["root"]);assert str(R)=="/data/heptatorch-ng6-div48-native-r154-v1";assert len(C["files"])==45;os.umask(0o022);R.mkdir(parents=True,exist_ok=False)
for name,row in C["files"].items():
 rel=Path(name);assert not rel.is_absolute() and ".." not in rel.parts and str(rel)==name
 b=row["text"].encode();assert pin(b)==dict(bytes=row["bytes"],sha256=row["sha256"]);q=R/rel;q.parent.mkdir(parents=True,exist_ok=True)
 with q.open("xb") as f:f.write(b)
 assert read(q)==b
 if name.endswith(".py"):compile(b,str(q),"exec",dont_inherit=True,optimize=0)
assert pin(read(R/"probe/source-index.json"))==C["source_manifest"]=={"bytes":6027,"sha256":"0959edd2c7df9073dd1d27056e6b5c9d0a887cd92644492df2a9a940c81b59bb"}
binding=(json.dumps(dict(path="/data/heptatorch-ng6-div48-native-input-r154-v1.json.gz",gzip=pin(g),packet=expected),sort_keys=True,indent=2)+"\n").encode()
for name,b in (("frozen-package.json",raw),("frozen-package.json.gz",g),("upload-binding.json",binding)):
 q=R/name
 with q.open("xb") as f:f.write(b)
 assert read(q)==b
os.execv("/usr/bin/python3.12",["/usr/bin/python3.12","-I","-S","-B",str(R/"controller.py"),"--root",str(R)])
