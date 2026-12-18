import base64,hashlib,json,os,stat,sys,zlib
from pathlib import Path
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def read(p):
 p=Path(p);a=p.lstat();assert stat.S_ISREG(a.st_mode) and not p.is_symlink();b=p.read_bytes();z=p.lstat();assert all(getattr(a,k)==getattr(z,k) for k in ("st_dev","st_ino","st_mode","st_size","st_mtime_ns","st_ctime_ns"));return b
assert __debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode
g=read("/data/heptatorch-ng6-singlelinear3400-input-r156-v1.json.gz");assert pin(g)==json.loads("{\"bytes\":335399,\"sha256\":\"21865fc58f1b2aafe41396160bc559961647107f2361fab7f3ec79a37545827e\"}")
T=dict(packet=json.loads("{\"bytes\":1576840,\"sha256\":\"cf22ec2ad781810a429ea2392803afdbb3cd616bf3b92ae7b211f62eb4e6ac8f\"}"))
raw=(json.dumps(dict(path="/data/heptatorch-ng6-singlelinear3400-input-r156-v1.json.gz",gzip=pin(g),packet=T["packet"]),sort_keys=True,indent=2)+"\n").encode()
d=zlib.decompressobj(31);packet=d.decompress(g,T["packet"]["bytes"]+1);assert not d.unconsumed_tail;packet+=d.flush()
assert d.eof and not d.unused_data and not d.unconsumed_tail and pin(packet)==T["packet"]
D=json.loads(packet);R=Path(D["root"]);assert str(R)=="/data/heptatorch-ng6-singlelinear3400-h-cold-r156-v1";os.umask(0o022);R.mkdir(parents=True,exist_ok=False)
for name,row in D["files"].items():
 rel=Path(name);assert not rel.is_absolute() and ".." not in rel.parts and str(rel)==name
 value=row["text"].encode();assert pin(value)==row["pin"];q=R/rel;q.parent.mkdir(parents=True,exist_ok=True)
 with q.open("xb") as f:f.write(value)
 assert read(q)==value
for name,value in (("frozen-package.json",packet),("frozen-package.json.gz",g),("upload-binding.json",raw)):
 q=R/name
 with q.open("xb") as f:f.write(value)
 assert read(q)==value
os.execv("/usr/bin/python3.12",["/usr/bin/python3.12","-I","-S","-B",str(R/"controller.py"),"--packet",str(R/"frozen-package.json"),"--packet-sha256",T["packet"]["sha256"]])
