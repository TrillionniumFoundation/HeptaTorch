#!/usr/bin/env python3
import base64,gzip,hashlib,json,stat
from pathlib import Path
R=Path("/dev/shm/heptatorch-ng6-f64div-r154-v1/paired-local-v1")
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def read(p):
 a=p.lstat();assert p.resolve()==p and not p.is_symlink() and stat.S_ISREG(a.st_mode) and a.st_nlink==1
 b=p.read_bytes();z=p.lstat();assert len(b)==a.st_size and all(getattr(a,k)==getattr(z,k) for k in ("st_dev","st_ino","st_mode","st_size","st_mtime_ns","st_ctime_ns"));return b
report=read(R/"report.json");assert pin(report)==dict(bytes=30907,sha256="4b5aa1a43420aa7a855a0e395019f4d28e8148fb97e9270808e84e50563ccc5d")
v=json.loads(report);assert v["status"]=="PASS_COMPLETE_PAIRED_COLD_BUILD" and v["complete_products_identical"] and v["product_count"]==94
paths=sorted(p for p in R.rglob("*") if p.is_file() and (p.suffix==".json" or p.name in ("runner.stdout","runner.stderr")))
assert 0<len(paths)<=512 and sum(p.stat().st_size for p in paths)<32*1024**2
rows={}
for p in paths:
 b=read(p);rows[p.relative_to(R).as_posix()]=dict(pin=pin(b),text=b.decode())
for n,r in rows.items():assert read(R/n)==r["text"].encode() and pin(read(R/n))==r["pin"]
assert paths==sorted(p for p in R.rglob("*") if p.is_file() and (p.suffix==".json" or p.name in ("runner.stdout","runner.stderr")))
packet=dict(schema="heptatorch.f64div3399.complete-existing-cold-metadata-copy.r154.v1",root=str(R),files=rows,all_inputs_reread=True,native_or_reference_reexecuted=False)
raw=(json.dumps(packet,sort_keys=True,separators=(",",":"),allow_nan=False)+"\n").encode();z=gzip.compress(raw,compresslevel=9,mtime=0)
assert gzip.decompress(z)==raw
print(json.dumps(dict(files=len(rows),raw=pin(raw),gzip=pin(z),data_base64=base64.b64encode(z).decode())))
