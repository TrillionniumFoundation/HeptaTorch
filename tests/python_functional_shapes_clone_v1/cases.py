"""Fixed shape-function cases shared by independent native and Torch runners."""
import math
FUNCTIONS=("as_strided","flatten","permute","reshape","squeeze","t","transpose","unsqueeze")
DTYPES=("float32","float64","int64","bool")
BASE={
 "as_strided":((2,3),{"size":[2,2],"stride":[3,1],"storage_offset":1}),
 "flatten":((2,1,3),{}),"permute":((2,3),{"dims":[1,0]}),
 "reshape":((2,3),{"shape":[3,2]}),"squeeze":((2,1,3),{"dim":[1]}),
 "t":((2,3),{}),"transpose":((2,3),{"dim0":-2,"dim1":-1}),
 "unsqueeze":((2,3),{"dim":-1}),
}
def cases():
 rows=[]
 def add(label,dtype,op,shape,kwargs,**extra):
  rows.append(dict(id=label,dtype=dtype,op=op,shape=list(shape),kwargs=kwargs,
                   keyword_input=len(rows)%2==0,**extra))
 for dtype in DTYPES:
  for op in FUNCTIONS:
   shape,kw=BASE[op];add(dtype+"_"+op,dtype,op,shape,kw)
  for op in("reshape","flatten"):
   add(dtype+"_noncontiguous_"+op,dtype,op,(2,3),
       {"shape":[-1]}if op=="reshape"else{},prepare_transpose=True)
 for dtype in("float32","float64"):
  for op,kw in(("flatten",{}),("t",{}),("permute",{"dims":[]}),
               ("squeeze",{}),("unsqueeze",{"dim":-1})):
   add(dtype+"_scalar_"+op,dtype,op,(),kw)
  for op,shape,kw in(
    ("flatten",(0,1,3,0),{"start_dim":1,"end_dim":2}),
    ("reshape",(0,3),{"shape":[3,0]}),
    ("transpose",(0,3),{"dim0":0,"dim1":1})):
   add(dtype+"_empty_"+op,dtype,op,shape,kw)
  for op in("reshape","flatten","permute","as_strided"):
   shape,kw=BASE[op]
   if op=="as_strided":kw={"size":[2,2],"stride":[1,1],"storage_offset":1}
   add(dtype+"_gradient_"+op,dtype,op,shape,kw,gradient=True)
  add(dtype+"_flatten_identity",dtype,"flatten",(2,3),
      {"start_dim":-1,"end_dim":-1},require_identity=True)
  for op,kw in(("permute",{"dims":[4,2,0,3,1]}),
               ("squeeze",{"dim":[0,2,4]}),("unsqueeze",{"dim":-1})):
   add(dtype+"_rank5_"+op,dtype,op,(1,2,1,3,1),kw)
 assert len(rows)==72 and len({r["id"]for r in rows})==72
 return rows
def values(dtype,shape):
 n=math.prod(shape)
 if dtype=="int64":return[(1<<60)+3+i if i%2==0 else -(1<<60)-3-i for i in range(n)]
 if dtype=="bool":return[i%2==1 for i in range(n)]
 base=[-0.0,1.25,-2.5,3.0,4.75,-6.125]
 return[base[i%len(base)]for i in range(n)]
def seed_values(n):
 base=[2.0**-30,1.0+2.0**-40,-3.25,4.5,5.75,-6.125]
 return[base[i%len(base)]for i in range(n)]
def apply(module,tensor,spec):
 function=getattr(module,spec["op"])
 if spec.get("keyword_input"):return function(input=tensor,**spec["kwargs"])
 return function(tensor,**spec["kwargs"])
def probes():
 out=[]
 for op in FUNCTIONS:
  shape,kw=BASE[op];out.append(dict(id="non_tensor_"+op,op=op,kwargs=kw,shape=list(shape),bad_input=True))
 out += [
  dict(id="reshape_integer_shape",op="reshape",kwargs={"shape":6}),
  dict(id="permute_integer_dims",op="permute",kwargs={"dims":0}),
  dict(id="as_strided_integer_size",op="as_strided",kwargs={"size":6,"stride":[1]}),
  dict(id="as_strided_integer_stride",op="as_strided",kwargs={"size":[6],"stride":1}),
  dict(id="squeeze_explicit_none",op="squeeze",kwargs={"dim":None}),
  dict(id="flatten_boolean_axis",op="flatten",kwargs={"start_dim":True}),
  dict(id="unsqueeze_boolean_axis",op="unsqueeze",kwargs={"dim":True}),
  dict(id="transpose_boolean_axis",op="transpose",kwargs={"dim0":True,"dim1":0}),
  dict(id="reshape_range_shape",op="reshape",kwargs={"shape":"RANGE"}),
  dict(id="permute_range_dims",op="permute",kwargs={"dims":"RANGE"}),
 ]
 for p in out:p.setdefault("shape",[2,3]);p["keyword_input"]=True
 return out
