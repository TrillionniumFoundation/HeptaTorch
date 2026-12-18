import hashlib,json,os,stat,sys
from pathlib import Path
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def read(p):
 p=Path(p);a=p.lstat();assert stat.S_ISREG(a.st_mode) and not p.is_symlink();b=p.read_bytes();z=p.lstat();assert all(getattr(a,k)==getattr(z,k) for k in ("st_dev","st_ino","st_mode","st_size","st_mtime_ns","st_ctime_ns"));return b
raw=sys.stdin.buffer.read();assert pin(raw)==json.loads("{\"bytes\":107631,\"sha256\":\"f03343bee17e717d63901e2897b3f347df65b32b08e028778d0ed997dab60d66\"}")
T=json.loads(raw);base=read(T["base_packet_path"]);assert pin(base)==T["base_packet_pin"];D=json.loads(base)
D.update(T["top_updates"]);D["files"].update(T["file_updates"]);packet=(json.dumps(D,indent=2,ensure_ascii=False)+"\n").encode();assert pin(packet)==T["new_packet_pin"]
R=Path(D["root"]);assert str(R)=="/data/heptatorch-ng6-sub3398-shared-h-cold-r153-v2";os.umask(0o022);R.mkdir(parents=True,exist_ok=False)
for name,row in D["files"].items():
 rel=Path(name);assert not rel.is_absolute() and ".." not in rel.parts and str(rel)==name
 value=row["text"].encode();assert pin(value)==row["pin"];p=R/rel;p.parent.mkdir(parents=True,exist_ok=True)
 with p.open("xb") as f:f.write(value)
 assert read(p)==value
p=R/"frozen-package.json"
with p.open("xb") as f:f.write(packet)
assert read(p)==packet and read(T["base_packet_path"])==base
with (R/"transport-derivation.json").open("xb") as f:f.write(raw)
os.execv("/usr/bin/python3.12",["/usr/bin/python3.12","-I","-S","-B",str(R/"controller.py"),"--packet",str(p),"--packet-sha256",T["new_packet_pin"]["sha256"]])
