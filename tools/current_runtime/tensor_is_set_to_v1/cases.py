"""Independent dual-Tensor query cases; every expected bool comes from fixed Torch."""
from pathlib import Path
import hashlib,importlib.util,json,sys
HERE=Path(__file__).resolve().parent
GEOMETRY_SHA="3a0824f7d27ad80ebd752db8bdf7951c798ca7d4137bebf46b597971bc65c663"
def geometry():
 p=HERE/"geometry_source.py";raw=p.read_bytes()
 if hashlib.sha256(raw).hexdigest()!=GEOMETRY_SHA:raise AssertionError("complete original geometry corpus")
 name="is_set_to_original_geometry"
 m=type(sys)(name);m.__file__=str(p);sys.modules[name]=m;exec(compile(raw,str(p),"exec",dont_inherit=True,optimize=0),m.__dict__)
 return m
def digest(value):return hashlib.sha256((json.dumps(value,sort_keys=True,separators=(",",":"))+"\n").encode()).hexdigest()
def rows():
 g=geometry();out=[]
 def add(dtype,family,shape,strides,offset,requires,role,*,other_dtype=None,base_as_view=False):
  name,width=g.DTYPES[dtype];other_dtype=dtype if other_dtype is None else other_dtype;other_name,other_width=g.DTYPES[other_dtype]
  other_shape=list(shape);other_strides=list(strides);other_offset=offset
  if role=="offset_other":other_offset=offset+1 if offset<(1<<63)-1 else offset-1
  if role=="geometry_other":
   if not shape:other_shape=[1];other_strides=[1]
   else:other_strides[-1]+=1
  def span(sh,st,off):
   return 4 if base_as_view else off+1+(0 if 0 in sh else sum((n-1)*s for n,s in zip(sh,st)))
  count=max(span(shape,strides,offset),span(other_shape,other_strides,other_offset))+3
  def words(dt,w):return b"".join(g.PATTERNS[dt][i%len(g.PATTERNS[dt])].to_bytes(w,"little")for i in range(count)).hex()
  out.append(dict(index=len(out),family=family,dtype=dtype,dtype_name=name,width=width,shape=list(shape),strides=list(strides),offset=offset,
   requires_grad=requires,role=role,physical_hex=words(dtype,width),other_shape=other_shape,other_strides=other_strides,other_offset=other_offset,
   other_dtype=other_dtype,other_dtype_name=other_name,other_width=other_width,other_physical_hex=words(other_dtype,other_width),base_as_view=base_as_view))
 for dtype in g.DTYPES:
  for family,shape,strides,offset in g.GEOMETRIES:
   for requires in ([False,True]if dtype==0 else[False]):
    for role in ("self","detach","view_same","independent_equal","clone_preserve","contiguous_C","offset_other","geometry_other"):
     add(dtype,family,shape,strides,offset,requires,role)
    if len(shape)==4:add(dtype,family,shape,strides,offset,requires,"contiguous_CL")
    if dtype==0:add(dtype,family,shape,strides,offset,requires,"data_alias_fill")
 for dtype in g.DTYPES:
  for other in g.DTYPES:
   for family,shape,strides,offset in (("cross-scalar",[],[],1),("cross-matrix",[2,3],[1,2],1),("cross-empty",[0,3],[9,2],1)):
    add(dtype,family,shape,strides,offset,False,"independent_other_dtype",other_dtype=other)
 for offset in ((1<<27),(1<<27)+1,(1<<60),(1<<61),(1<<62),(1<<63)-1):
  for family,shape,strides in (("large-empty-line",[0],[7]),("large-empty-singleton",[1,0],[65535,3]),("large-empty-rank4",[2,0,3,1],[99,7,2,65535])):
   for role in ("self","view_same","independent_equal","offset_other","geometry_other"):
    add(4,family,shape,strides,offset,False,role,base_as_view=True)
 return out
