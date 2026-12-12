#!/usr/bin/env python3
from pathlib import Path
import json,hashlib,collections,re,stat
B=Path("/home/qq/heptatorch-work/20261210-96be4b2d");D=B/"is-contiguous-native-draft-v1";Q=B/"HeptaTorch/tools/current_runtime/tensor_is_contiguous_memory_format";O=D/"fixed-reference-classification-v1"
sha=lambda r:hashlib.sha256(r).hexdigest()
def need(v,m):
 if not v:raise ValueError(m)
def enc(v):return(json.dumps(v,sort_keys=True,indent=2)+"\n").encode()
def read(p,pin=None):
 a=p.lstat();r=p.read_bytes();z=p.lstat();need(stat.S_ISREG(a.st_mode) and a.st_nlink==1 and(a.st_ino,a.st_size,a.st_mtime_ns,a.st_ctime_ns)==(z.st_ino,z.st_size,z.st_mtime_ns,z.st_ctime_ns) and(pin is None or sha(r)==pin),"immutable "+str(p));return r
def write(p,r):
 p.parent.mkdir(parents=True,exist_ok=True)
 with p.open("xb")as f:f.write(r)
 return dict(path=str(p),bytes=len(r),sha256=sha(r))
O.mkdir(parents=True,exist_ok=False)
r=read(D/"reference-v1/observations.jsonl","e791efc0511f993acf7a826f3be6e98d535911f4beae23fa829bf36be9aef703");rows=[json.loads(x)for x in r.splitlines()];need(len(rows)==2730,"all cases")
counts={};examples={};empty=[]
for x in rows:
 f=str(x["spec"]["memory_format"]);o=x["observations"][0];k=o["status"]+(":"+str(o["value"])if o["status"]=="SUCCESS"else":"+o["error_type"]+":"+o["message"])
 counts.setdefault(f,collections.Counter())[k]+=1;examples.setdefault(f,x)
 if x["spec"]["dtype"]==0 and not x["spec"]["requires_grad"] and x["spec"]["memory_format"]==2 and 0 in x["spec"]["shape"]:empty.append(x)
header=B/"parallel-v3/oracle/lib/python3.12/site-packages/torch/include/c10/core/TensorImpl.h";h=read(header);hcopy=write(Q/"upstream/TensorImpl.h",h)
lines=h.decode().splitlines();snippets=[]
for i,line in enumerate(lines):
 if "is_contiguous_default" in line or "compute_contiguous" in line or "is_contiguous(at::MemoryFormat" in line or "is_contiguous_custom" in line:snippets.append(dict(line=i+1,body="\n".join(lines[max(0,i-5):min(len(lines),i+55)])))
write(O/"tensor-impl-snippets.json",enc(snippets))
report=dict(status="PASS_COMPLETE_FIXED_REFERENCE_CLASSIFICATION_ONLY",reference=dict(path=str(D/"reference-v1/observations.jsonl"),bytes=len(r),sha256=sha(r)),cases=len(rows),counts={k:dict(v)for k,v in counts.items()},examples=examples,empty_channels_last=empty,upstream_tensor_impl=hcopy,no_source_or_native_executed=True)
out=write(O/"report.json",enc(report));print(json.dumps(dict(report=out,counts=report["counts"],header=hcopy),sort_keys=True),flush=True)
