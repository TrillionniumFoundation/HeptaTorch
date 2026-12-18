import sys,json,hashlib,gzip,stat
from pathlib import Path
p=json.load(sys.stdin);root=Path(p["root"]);out=root/"evidence-export-v1";out.mkdir(exist_ok=False)
def pin(b):return {"bytes":len(b),"sha256":hashlib.sha256(b).hexdigest()}
rows={}
for rel in p["files"]:
 f=root/rel;a=f.lstat();assert stat.S_ISREG(a.st_mode) and a.st_nlink==1
 b=f.read_bytes();z=f.lstat();assert all(getattr(a,k)==getattr(z,k) for k in ("st_dev","st_ino","st_mode","st_nlink","st_size","st_mtime_ns","st_ctime_ns"))
 data=json.loads(b);packed=gzip.compress(b,compresslevel=9,mtime=0);assert gzip.decompress(packed)==b
 name=rel.replace("/","__")+".gz"
 with (out/name).open("xb") as h:h.write(packed)
 assert (out/name).read_bytes()==packed and f.read_bytes()==b
 rows[rel]={"original":pin(b),"compressed":pin(packed),"export":name}
manifest={"schema":"heptatorch.actual-evidence.lossless-export.v1","files":rows,"original_bytes_unchanged":True,"gzip_roundtrip_equal":True}
(out/"manifest.json").write_text(json.dumps(manifest,sort_keys=True,indent=2)+"\n")
print(json.dumps(manifest,sort_keys=True),flush=True)
