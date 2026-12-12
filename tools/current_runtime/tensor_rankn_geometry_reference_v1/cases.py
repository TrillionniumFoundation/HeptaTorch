"""Independent rank0..64 geometry facts; no candidate imports or predicted values."""
from pathlib import Path
import hashlib,json,sys
HERE=Path(__file__).resolve().parent
GEOMETRY_SHA="3a0824f7d27ad80ebd752db8bdf7951c798ca7d4137bebf46b597971bc65c663"
def patterns():
 p=HERE/"geometry_source.py";raw=p.read_bytes()
 if hashlib.sha256(raw).hexdigest()!=GEOMETRY_SHA:raise AssertionError("complete frozen six-dtype raw patterns")
 m=type(sys)("rankn_fixed_raw_patterns");m.__file__=str(p);sys.modules[m.__name__]=m;exec(compile(raw,str(p),"exec",dont_inherit=True,optimize=0),m.__dict__);return m
def digest(v):return hashlib.sha256((json.dumps(v,sort_keys=True,separators=(",",":"))+"\n").encode()).hexdigest()
def strides(shape,order=None):
 out=[0]*len(shape);step=1
 for axis in (list(reversed(range(len(shape))))if order is None else order):
  out[axis]=step;step*=max(shape[axis],1)
 return out
def base_shape(rank):
 if rank==0:return []
 if rank==1:return [7]
 if rank==2:return [2,3]
 s=[1]*rank;s[0]=2;s[rank//2]=3;s[-1]=4;return s
def geometries():
 out=[]
 def add(f,s,t,o=2):out.append((f,list(s),list(t),o))
 for rank in range(65):
  s=base_shape(rank);add("all-ranks-C-"+str(rank),s,strides(s))
 for rank in (1,2,3,4,5,6,8,16,32,63,64):
  s=base_shape(rank);c=strides(s)
  add("dense-F-"+str(rank),s,strides(s,list(range(rank))))
  add("dense-cyclic-"+str(rank),s,strides(s,list(range(1,rank))+[0]))
  add("holes-"+str(rank),s,[2*x for x in c],1)
  add("overlap-"+str(rank),s,[1 if n>1 else 65535 for n in s])
  b=c[:];b[0]=0;add("broadcast-leading-"+str(rank),s,b)
  add("broadcast-all-"+str(rank),s,[0]*rank)
  add("singleton-mixed-"+str(rank),[1]*rank,[(0,7,65535,(1<<63)-1)[i%4]for i in range(rank)])
  add("empty-all-"+str(rank),[0]*rank,[(1<<63)-1]*rank)
  for axis in sorted({0,rank//2,rank-1}):
   e=s[:];e[axis]=0;add("empty-selected-"+str(rank)+"-"+str(axis),e,c)
  e=[1]*rank;e[0]=0
  if rank>1:e[-1]=262144
  add("empty-max-dim-"+str(rank),e,[65535]*rank)
 for rank in (5,8,16,32,64):
  s=base_shape(rank)
  for axis in range(rank):
   e=s[:];e[axis]=0;add("empty-every-axis-"+str(rank)+"-"+str(axis),e,strides(s))
 return out
def rows():
 p=patterns();out=[]
 def add(dt,f,shape,st,off,limited_backing=False):
  name,w=p.DTYPES[dt];n=1
  for x in shape:n*=x
  if not(0<=len(shape)<=64 and all(0<=x<=262144 for x in shape)and n<=16777216):raise AssertionError("declared geometric domain")
  if not(all(0<=x<=(1<<63)-1 for x in st)and 0<=off*w<=1<<30):raise AssertionError("declared stride/offset domain")
  count=8 if n==0 else off+1+sum((x-1)*y for x,y in zip(shape,st))+3
  if count>4096:raise AssertionError("bounded fixed backing")
  pattern=p.PATTERNS[dt];raw=b"".join(pattern[i%len(pattern)].to_bytes(w,"little")for i in range(count))
  out.append(dict(index=len(out),family=f,dtype=dt,dtype_name=name,width=w,rank=len(shape),shape=shape,strides=st,offset=off,physical_hex=raw.hex(),requires_grad=False))
 for dt,(_,w)in p.DTYPES.items():
  for f,s,t,o in geometries():add(dt,f,s,t,o)
  for rank in (1,4,5,8,16,32,64):
   s=[1]*rank;s[rank//2]=0;t=[(1<<63)-1 if i%2 else 0 for i in range(rank)]
   for off in ((1<<30)//w-1,(1<<30)//w):
    add(dt,"empty-offset-boundary-"+str(rank)+"-"+str(off),s,t,off,True)
 return out
