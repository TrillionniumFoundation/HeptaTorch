import gzip,hashlib,json,re,stat
from pathlib import Path
path=Path("/tmp/HeptaTorch-rmsprop-public3532-H-v1/build-observed-v1/build/source/aggregate.hepta")
a=path.lstat();assert stat.S_ISREG(a.st_mode) and a.st_nlink==1 and not path.is_symlink()
raw=path.read_bytes();z=path.lstat()
assert len(raw)==11464199 and hashlib.sha256(raw).hexdigest()=="1b6aac54a8684a847a8f016b2459632114e269b09335e8edb0738f6243d07420"
assert all(getattr(a,k)==getattr(z,k) for k in ("st_dev","st_ino","st_mode","st_nlink","st_size","st_mtime_ns","st_ctime_ns"))
matches=list(re.finditer(rb"^fn ([A-Za-z_][A-Za-z0-9_]*)\([^\n]*\n.*?^end\n",raw,re.M|re.S))
functions={m[1].decode():m[0].decode() for m in matches};assert len(functions)==len(matches)==3532
names=sorted(n for n in functions if "default" in n or n=="owned_adam_new_step")
selected={n:functions[n] for n in names if ("default" in n and not n.startswith("owned_")) or n=="owned_adam_new_step"}
roots=set(selected);callers={}
for n,b in functions.items():
 calls=set(re.findall(r'"function"\s*:\s*"([A-Za-z_][A-Za-z0-9_]*)"',b))
 if calls&roots:callers[n]=dict(calls=sorted(calls&roots),body=b)
assert len(selected)+len(callers)<=200
report=dict(schema="heptatorch.normal-public-default-dtype.source-review.v1",source=dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest()),names=names,complete_functions=selected,complete_callers=callers,normal_source_read_only=True,native_executed=False,Torch_executed=False)
data=(json.dumps(report,sort_keys=True,indent=2)+"\n").encode();packed=gzip.compress(data,compresslevel=9,mtime=0);assert gzip.decompress(packed)==data
root=Path("/tmp/HeptaTorch-rmsprop-default-dtype-source-review-v1");root.mkdir(exist_ok=False)
for name,b in (("report.json",data),("report.json.gz",packed)):
 with (root/name).open("xb") as f:f.write(b)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
print(json.dumps(dict(selected=list(selected),callers=list(callers),names=names,report=pin(data),gzip=pin(packed))),flush=True)
