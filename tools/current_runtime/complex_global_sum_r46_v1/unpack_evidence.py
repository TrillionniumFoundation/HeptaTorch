import argparse,base64,hashlib,json,os,stat,sys,zlib
from pathlib import Path
p=argparse.ArgumentParser(description="Extract all retained observations and receipts with exact file verification")
p.add_argument("--output",required=True);p.add_argument("--inputs-sha256",required=True);a=p.parse_args()
R=Path(__file__).absolute().parent;O=Path(a.output).absolute()
def need(v,m):
 if not v:raise AssertionError(m)
def pin(b):return{"bytes":len(b),"sha256":hashlib.sha256(b).hexdigest()}
def read(p):
 need(not any(x.is_symlink()for x in(p,*p.parents)),"direct path")
 with os.fdopen(os.open(p,os.O_RDONLY|os.O_NOFOLLOW),"rb")as f:
  s=os.fstat(f.fileno());need(stat.S_ISREG(s.st_mode)and s.st_nlink==1,"regular file");b=f.read();need(all(getattr(os.fstat(f.fileno()),k)==getattr(s,k)for k in("st_dev","st_ino","st_mode","st_nlink","st_uid","st_gid","st_size","st_mtime_ns","st_ctime_ns")),"stable read")
 return b
ib=read(R/"INPUTS.json");need(pin(ib)["sha256"]==a.inputs_sha256,"complete package index")
I=json.loads(ib)
for name,v in I["files"].items():need(pin(read(R/name))==v,"complete package input "+name)
M=json.loads(read(R/"evidence/MANIFEST.json"));joined=b"".join(base64.b64decode(read(R/name),validate=True)for name in M["parts"])
need(pin(joined)==M["compressed"],"all compressed bytes");d=zlib.decompressobj();raw=d.decompress(joined,M["uncompressed"]["bytes"]+1)
need(d.eof and not d.unconsumed_tail and not d.unused_data and pin(raw)==M["uncompressed"],"exact bounded archive")
A=json.loads(raw);need(A["schema"]=="heptatorch.retained-files.v1","archive schema");need(not O.exists(),"fresh output");O.mkdir(parents=True)
for name,item in A["files"].items():
 q=Path(name);need(not q.is_absolute()and all(x not in(".","..")for x in q.parts),"safe relative path")
 b=base64.b64decode(item["data"],validate=True);need(pin(b)==item["pin"],"asset bytes")
 dst=O/q;dst.parent.mkdir(parents=True,exist_ok=True)
 with dst.open("xb")as f:f.write(b);f.flush();os.fsync(f.fileno())
 need(read(dst)==b,"complete output readback")
want={n:x["pin"]for n,x in A["files"].items()};got={str(x.relative_to(O)):pin(read(x))for x in O.rglob("*")if x.is_file()}
need(got==want and len(want)==M["file_count"],"complete archive membership")
print(json.dumps({"status":"PASS_RETAINED_EVIDENCE_EXTRACTED","files":len(want),"bytes":sum(x["bytes"]for x in want.values()),"archive":M["uncompressed"]},sort_keys=True))
