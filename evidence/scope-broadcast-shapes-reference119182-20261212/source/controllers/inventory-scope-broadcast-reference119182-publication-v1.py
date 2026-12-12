#!/usr/bin/env python3
"""Read-only inventory of completed broadcast-shape evidence; no numerical execution."""
from pathlib import Path
import hashlib,json,os,stat
B=Path("/home/qq/heptatorch-work/20261210-96be4b2d");O=B/"publication-scope-broadcast-shapes-reference119182-v1/inventory-v1"
ROOTS=[B/"HeptaTorch/tools/current_runtime/tensor_rankn_broadcast_shapes_reference_v1",B/"rankn-broadcast-shapes-reference-source-preparation-v1",B/"rankn-broadcast-shapes-fixed-reference-v1",B/"rankn-broadcast-shapes-official-comparison-v1",B/"rankn-checked-broadcast-shape-model-v1"]
EXPLICIT=[B/"continuation-inputs"/n for n in [
"prepare-rankn-broadcast-shapes-reference-v1-material.json","prepare-rankn-broadcast-shapes-reference-v1.py","prepare-rankn-broadcast-shapes-reference-v2.py","prepare-rankn-broadcast-shapes-reference-v2-derivation.json","launch-broadcast-shapes-fixed119182-v1-intent.json","launch-rankn-fixed-reference-v1-intent.json","compare-rankn-broadcast-shapes-official-v1.py","rankn-checked-broadcast-shape-v1.hepta","model-rankn-checked-broadcast-shape-v1.py","model-rankn-checked-broadcast-shape-v1-derivation.json","scope-broadcast-shape-independent-review-v1.json","scope-rankn-broadcast-offset-independent-review-v1.json"]]
def need(v,m):
 if not v:raise AssertionError(m)
def record(p):
 s=p.lstat();need(stat.S_ISREG(s.st_mode) and s.st_nlink==1,"ordinary single file "+str(p))
 for q in (p,*p.parents):need(not q.is_symlink(),"no symlink "+str(q))
 h=hashlib.sha256();g=hashlib.sha1();g.update(("blob "+str(s.st_size)+"\0").encode())
 with p.open("rb") as f:
  while True:
   v=f.read(1048576)
   if not v:break
   h.update(v);g.update(v)
 z=p.stat();fields=lambda x:(x.st_dev,x.st_ino,x.st_mode,x.st_nlink,x.st_size,x.st_mtime_ns,x.st_ctime_ns)
 need(fields(s)==fields(z),"stable original "+str(p))
 return dict(path=str(p),bytes=s.st_size,mode=stat.S_IMODE(s.st_mode),sha256=h.hexdigest(),git_blob_sha1=g.hexdigest())
need(not O.exists(),"new inventory only");O.mkdir(parents=True)
paths=set(EXPLICIT);groups={}
for root in ROOTS:
 need(root.is_dir(),"complete root "+str(root));members=[]
 for d,ds,fs in os.walk(root,followlinks=False):
  for name in ds:need(not (Path(d)/name).is_symlink(),"no linked directory")
  for name in fs:members.append(Path(d)/name)
 paths.update(members);groups[str(root)]=[str(p)for p in sorted(members)]
rows=[record(p)for p in sorted(paths)]
meta={}
for p in paths:
 if p.name in ("source-input-manifest.json","input-inventory.json"):
  x=json.loads(p.read_bytes());keys=list(x) if isinstance(x,dict)else None
  meta[str(p)]=dict(type=type(x).__name__,length=len(x),keys=keys[:12] if keys else None,sample=(dict(list(x.items())[:2])if isinstance(x,dict)else x[:2]))
v=dict(schema="heptatorch.scope-broadcast-publication-inventory.v1",status="PASS_READ_ONLY_ORIGINAL_INVENTORY_ONLY",roots=groups,files=rows,members=len(rows),original_bytes=sum(r["bytes"]for r in rows),manifest_structures=meta,available_bytes=os.statvfs(B).f_bavail*os.statvfs(B).f_frsize,Torch_executed=False,HIA_executed=False,native_executed=False)
raw=(json.dumps(v,sort_keys=True,indent=2)+"\n").encode()
with(O/"inventory.json").open("xb")as f:f.write(raw)
print(json.dumps(dict(status=v["status"],members=v["members"],original_bytes=v["original_bytes"],available_bytes=v["available_bytes"],path=str(O/"inventory.json"),bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest(),manifests=meta),sort_keys=True),flush=True)
