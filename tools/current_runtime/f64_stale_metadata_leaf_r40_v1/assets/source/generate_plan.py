"""Fixed 48 metadata-boundary inputs; literal inputs only, no expected Tensor outputs."""
import math,struct
RANKS=(0,1,2,4,5,64)
SHAPES={0:(),1:(3,),2:(3,2),4:(1,3,1,2),5:(1,1,3,1,2),64:(1,)*62+(3,2)}
def literal(dtype,count):
    real=(1,-2,3,-4,5,-6)[:count]
    if dtype=="float32":return struct.pack("<"+"f"*count,*real).hex()
    if dtype=="float64":return struct.pack("<"+"d"*count,*real).hex()
    if dtype=="int64":return struct.pack("<"+"q"*count,*real).hex()
    if dtype=="bool":return bytes((1,0,1,0,1,0)[:count]).hex()
    values=[]
    for i,value in enumerate(real):values.extend((value,(i+1)*0.25))
    return struct.pack("<"+("f"if dtype=="complex64"else"d")*(2*count),*values).hex()
def transform(rank):
    if rank==0:return {"kind":"as_strided","shape":[],"strides":[]}
    if rank==1:return {"kind":"narrow","dim":0,"start":1,"length":2}
    return {"kind":"transpose","dims":{2:[0,1],4:[1,3],5:[0,4],64:[0,63]}[rank]}
def make_plan():
    result=[]
    def add(group,rank,dtype,requires,creation,mutation,retain):
        shape=SHAPES[rank];count=math.prod(shape)
        result.append({"id":"nograd-metadata-boundary-"+str(len(result)+1).zfill(4),
          "group":group,"rank":rank,"dtype":dtype,"requires_grad":requires,
          "shape":list(shape),"literal_hex":literal(dtype,count),"elements":count,
          "view":transform(rank),"creation":creation,"mutation":mutation,
          "retain_grad":retain,"fill_scalar":True if dtype=="bool"else 7})
    for rank in RANKS:
        for creation in("grad_enabled","no_grad"):
            for mutation in("none","base","view"):
                add("tracked_f64",rank,"float64",True,creation,mutation,creation=="no_grad")
    for rank in RANKS:add("untracked_f64",rank,"float64",False,"no_grad","base",False)
    for dtype in("float32","int64","bool","complex64","complex128"):
        add("typed_controls",2,dtype,False,"no_grad","base",False)
    add("typed_controls",2,"float32",True,"no_grad","base",True)
    assert len(result)==48 and len({row["id"]for row in result})==48
    assert max(row["elements"]for row in result)==6
    return result
