import hashlib,json,os,stat,sys,zlib
from pathlib import Path
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def read(p):
 p=Path(p);a=p.lstat();assert stat.S_ISREG(a.st_mode) and not p.is_symlink();b=p.read_bytes();z=p.lstat();assert all(getattr(a,k)==getattr(z,k) for k in ("st_dev","st_ino","st_mode","st_size","st_mtime_ns","st_ctime_ns"));return b
assert __debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode
raw=read("/data/heptatorch-ng6-singlelinear160-native-input-r156-v1.json");expected={"bytes":1074218,"sha256":"2f4c5ffed531f0232233068df9aa90335f0fd828280fc0006a1ae847a75b62b4"};assert pin(raw)==expected
C=json.loads(raw);R=Path(C["root"]);assert str(R)=="/data/heptatorch-ng6-singlelinear160-native-r156-v1";assert len(C["files"])==74;os.umask(0o022);R.mkdir(parents=True,exist_ok=False)
for name,row in C["files"].items():
 rel=Path(name);assert not rel.is_absolute() and ".." not in rel.parts and str(rel)==name
 b=row["text"].encode();assert pin(b)==dict(bytes=row["bytes"],sha256=row["sha256"]);q=R/rel;q.parent.mkdir(parents=True,exist_ok=True)
 with q.open("xb") as f:f.write(b)
 assert read(q)==b
 if name.endswith(".py"):compile(b,str(q),"exec",dont_inherit=True,optimize=0)
assert pin(read(R/"probe/source-index.json"))==C["source_manifest"]=={"bytes":9906,"sha256":"7edc79db2ef4af71ccaed1e67cd46573a28f5409c68dd887cc48b43f0607ad93"}
binding=(json.dumps(dict(path="/data/heptatorch-ng6-singlelinear160-native-input-r156-v1.json",encoding="utf-8-json",packet=expected),sort_keys=True,indent=2)+"\n").encode()
for name,b in (("frozen-package.json",raw),("upload-binding.json",binding)):
 q=R/name
 with q.open("xb") as f:f.write(b)
 assert read(q)==b
os.execv("/usr/bin/python3.12",["/usr/bin/python3.12","-I","-S","-B",str(R/"controller.py"),"--root",str(R)])
