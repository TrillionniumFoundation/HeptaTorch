import hashlib,json,os,stat,sys,zlib
from pathlib import Path
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def read(p):
 p=Path(p);a=p.lstat();assert stat.S_ISREG(a.st_mode) and not p.is_symlink();b=p.read_bytes();z=p.lstat();assert all(getattr(a,k)==getattr(z,k) for k in ("st_dev","st_ino","st_mode","st_size","st_mtime_ns","st_ctime_ns"));return b
assert __debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode
g=read("/data/heptatorch-ng6-singlediv-public-gap-input-r155-v1.json.gz");assert pin(g)=={"bytes":6382,"sha256":"8459286ef3e030a91e5eccce47579d8cbf7400f4d89ce34afdfe953c5cf1ab53"}
expected={"bytes":110731,"sha256":"4406899d34f8842b6e0051f113cc0be1e0122a59c1e9d928ec83831e5ddc9d04"}
d=zlib.decompressobj(31);raw=d.decompress(g,expected["bytes"]+1);assert not d.unconsumed_tail;raw+=d.flush()
assert d.eof and not d.unused_data and not d.unconsumed_tail and pin(raw)==expected
C=json.loads(raw);R=Path(C["root"]);assert str(R)=="/data/heptatorch-ng6-singlediv-public-gap-r155-v1";assert len(C["files"])==5;os.umask(0o022);R.mkdir(parents=True,exist_ok=False)
for name,row in C["files"].items():
 rel=Path(name);assert not rel.is_absolute() and ".." not in rel.parts and str(rel)==name
 b=row["text"].encode();assert pin(b)==dict(bytes=row["bytes"],sha256=row["sha256"]);q=R/rel;q.parent.mkdir(parents=True,exist_ok=True)
 with q.open("xb") as f:f.write(b)
 assert read(q)==b
 if name.endswith(".py"):compile(b,str(q),"exec",dont_inherit=True,optimize=0)
assert pin(read(R/"source-index.json"))==C["source_manifest"]=={"bytes":711,"sha256":"5c5960b85fa618a329ffe43442b28e603a5b27578885b305cffb77faa8349e1f"}
binding=(json.dumps(dict(path="/data/heptatorch-ng6-singlediv-public-gap-input-r155-v1.json.gz",gzip=pin(g),packet=expected),sort_keys=True,indent=2)+"\n").encode()
for name,b in (("frozen-package.json",raw),("frozen-package.json.gz",g),("upload-binding.json",binding)):
 q=R/name
 with q.open("xb") as f:f.write(b)
 assert read(q)==b
os.execv("/usr/bin/python3.12",["/usr/bin/python3.12","-I","-S","-B",str(R/"probe.py"),"--config-sha256","444ba3801744dfd1befc2faef35d3f12a01e76ce8f7b1a3a7cba24ca14de8964"])
