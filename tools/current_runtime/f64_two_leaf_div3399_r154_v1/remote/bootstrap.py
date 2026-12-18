import base64,hashlib,json,os,stat,sys,zlib
from pathlib import Path
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def read(p):
 p=Path(p);a=p.lstat();assert stat.S_ISREG(a.st_mode) and not p.is_symlink();b=p.read_bytes();z=p.lstat();assert all(getattr(a,k)==getattr(z,k) for k in ("st_dev","st_ino","st_mode","st_size","st_mtime_ns","st_ctime_ns"));return b
assert __debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode
raw=sys.stdin.buffer.read();assert pin(raw)==json.loads("{\"bytes\":406852,\"sha256\":\"c90e8a71f419900c1f2d497b6a66d4960bcfeecf622a67746b947cb2a470267e\"}")
T=json.loads(raw);assert T["packet"]==json.loads("{\"bytes\":1307750,\"sha256\":\"bdd911f7c9c54d69d71102b28f6a10ecdeb83a3625c70d42fe0f51aa1cd69149\"}")
g=base64.b64decode(T["gzip_base64"],validate=True);assert pin(g)==T["gzip"]
d=zlib.decompressobj(31);packet=d.decompress(g,T["packet"]["bytes"]+1);assert not d.unconsumed_tail;packet+=d.flush()
assert d.eof and not d.unused_data and not d.unconsumed_tail and pin(packet)==T["packet"]
D=json.loads(packet);R=Path(D["root"]);assert str(R)=="/data/heptatorch-ng6-f64div3399-h-cold-r154-v1";os.umask(0o022);R.mkdir(parents=True,exist_ok=False)
for name,row in D["files"].items():
 rel=Path(name);assert not rel.is_absolute() and ".." not in rel.parts and str(rel)==name
 value=row["text"].encode();assert pin(value)==row["pin"];q=R/rel;q.parent.mkdir(parents=True,exist_ok=True)
 with q.open("xb") as f:f.write(value)
 assert read(q)==value
for name,value in (("frozen-package.json",packet),("frozen-package.json.gz",g),("transport.json",raw)):
 q=R/name
 with q.open("xb") as f:f.write(value)
 assert read(q)==value
os.execv("/usr/bin/python3.12",["/usr/bin/python3.12","-I","-S","-B",str(R/"controller.py"),"--packet",str(R/"frozen-package.json"),"--packet-sha256",T["packet"]["sha256"]])
