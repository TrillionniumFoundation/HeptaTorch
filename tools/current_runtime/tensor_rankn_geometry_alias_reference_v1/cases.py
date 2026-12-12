"""Independent arbitrary-geometry detached aliases and release order from frozen rank-N inputs."""
from pathlib import Path
import hashlib,json,sys
HERE=Path(__file__).resolve().parent
SOURCE_SHA="d15062ba3324852b16ff6e6e5fd0dba0e68397144e93656c9e346e3afc0202c9"
def source():
 p=HERE/"source_cases.py";b=p.read_bytes()
 if hashlib.sha256(b).hexdigest()!=SOURCE_SHA:raise AssertionError("complete frozen1998 input generator")
 m=type(sys)("rankn_alias_source_cases");m.__file__=str(p);sys.modules[m.__name__]=m;exec(compile(b,str(p),"exec",dont_inherit=True,optimize=0),m.__dict__);return m
def digest(v):return hashlib.sha256((json.dumps(v,sort_keys=True,separators=(",",":"))+"\n").encode()).hexdigest()
def rows():
 original=source().rows()
 if len(original)!=1998 or digest(original)!="779601833fae941004785e70af4d3900b2ca192f0a8c4bc60d61804673c57233":raise AssertionError("whole original1998 corpus")
 original=list(original)
 for dt,(dn,w)in source().patterns().DTYPES.items():
  for rank in (5,64):
   for off in (0,(1<<30)//w):
    shape=[1]*rank;shape[-1]=0
    original.append(dict(index=None,family="zero-storage-"+str(rank),dtype=dt,dtype_name=dn,width=w,rank=rank,shape=shape,strides=[0]*rank,offset=off,physical_hex="",requires_grad=False))
 out=[]
 for spec in original:
  rank=spec["rank"];f=spec["family"]
  if rank not in (0,1,4,5,8,16,32,64):continue
  selected=f.startswith(("all-ranks-C-","holes-","broadcast-all-","singleton-mixed-"))
  selected=selected or(f.startswith("empty-selected-")and f.endswith("-"+str(rank-1)))
  selected=selected or(f.startswith("empty-offset-boundary-")and rank in(5,64)and spec["offset"]*spec["width"]==1<<30)
  selected=selected or f.startswith("zero-storage-")
  if not selected:continue
  elements=len(bytes.fromhex(spec["physical_hex"]))//spec["width"]
  for role in ("same-geometry","reverse-axes","whole-storage-line"):
   shape=list(spec["shape"]);strides=list(spec["strides"]);offset=spec["offset"]
   if role=="reverse-axes":shape.reverse();strides.reverse()
   elif role=="whole-storage-line":shape=[elements];strides=[1];offset=0
   for order in (("source","first","second"),("first","source","second"),("second","first","source")):
    x=dict(spec);x.update(index=len(out),source_case_index=spec["index"],alias_role=role,alias_shape=shape,alias_strides=strides,
     alias_offset=offset,storage_elements=elements,release_order=list(order));out.append(x)
 return out
