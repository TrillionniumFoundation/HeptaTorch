"""Independent finite select_backward recipes and literal scatter/copy model."""
import hashlib,itertools,json,math
WIRE=60003
DTYPES={0:(4,"torch.float32"),1:(1,"torch.bool"),2:(8,"torch.int64"),4:(8,"torch.float64"),5:(2,"torch.float16"),6:(2,"torch.bfloat16")}
FIELDS=("dtype","shape","strides","offset","numel","width","storage_bytes","physical_hex","logical_hex","version","is_view","requires_grad","is_leaf","grad_fn","has_grad","device","layout")
RELEASE_ORDERS=("source_then_output","output_then_source")
def digest(v):return hashlib.sha256(json.dumps(v,sort_keys=True,separators=(",",":"),allow_nan=False).encode()).hexdigest()
def canonical(shape):
    result=[0]*len(shape);stride=1
    for i in range(len(shape)-1,-1,-1):result[i]=stride;stride*=max(shape[i],1)
    return result
def logical(row):
    raw=bytes.fromhex(row["physical_hex"]);width=DTYPES[row["dtype"]][0];out=bytearray()
    if math.prod(row["shape"]):
        for coords in itertools.product(*(range(n) for n in row["shape"])):
            at=(row["offset"]+sum(a*b for a,b in zip(coords,row["strides"])))*width
            assert 0<=at<=len(raw)-width
            out+=raw[at:at+width]
    return out.hex()
def snapshot(row,version):
    width,name=DTYPES[row["dtype"]]
    return dict(dtype=name,shape=row["shape"],strides=row["strides"],offset=row["offset"],numel=math.prod(row["shape"]),width=width,storage_bytes=len(bytes.fromhex(row["physical_hex"])),physical_hex=row["physical_hex"],logical_hex=logical(row),version=version,is_view=False,requires_grad=False,is_leaf=True,grad_fn=None,has_grad=False,device="cpu",layout="torch.strided")
def zeroed(row):
    out=dict(row);raw=bytearray.fromhex(row["physical_hex"]);width=DTYPES[row["dtype"]][0]
    if math.prod(row["shape"]):
        for coords in itertools.product(*(range(n) for n in row["shape"])):
            at=(row["offset"]+sum(a*b for a,b in zip(coords,row["strides"])))*width
            raw[at:at+width]=bytes(width)
    out["physical_hex"]=raw.hex();return out
def expected_output(sample):
    row=sample["input"];shape=sample["input_sizes"];axis=sample["dim"]%len(shape)
    selected=sample["index"]%shape[axis];target=shape[:axis]+shape[axis+1:]
    width=DTYPES[row["dtype"]][0];raw=bytes.fromhex(row["physical_hex"])
    output=bytearray(math.prod(shape)*width);out_strides=canonical(shape)
    if math.prod(target):
        for coords in itertools.product(*(range(n) for n in target)):
            aligned=coords[len(target)-len(row["shape"]):]
            source_coords=[0 if n==1 else c for n,c in zip(row["shape"],aligned)]
            src=(row["offset"]+sum(c*s for c,s in zip(source_coords,row["strides"])))*width
            assert 0<=src<=len(raw)-width
            dst_coords=list(coords);dst_coords.insert(axis,selected)
            dst=sum(c*s for c,s in zip(dst_coords,out_strides))*width
            value=raw[src:src+width]
            output[dst:dst+width]=bytes([int(value[0]!=0)]) if row["dtype"]==1 else value
    return dict(dtype=row["dtype"],shape=shape,strides=out_strides,offset=0,storage_elements=math.prod(shape),physical_hex=output.hex())
def cases():
    g=[
      ("rank1-scalar-negative-index",[5],[],[],2,0,-2),
      ("rank2-gapped-gradient",[3,4],[3],[2],1,1,1),
      ("rank2-leading-select",[3,4],[4],[1],2,0,-1),
      ("rank3-transposed-gradient",[2,3,4],[2,4],[1,2],1,1,1),
      ("rank3-broadcast-gradient",[2,3,4],[4],[0],2,1,-2),
      ("rank3-singleton-gradient",[2,3,4],[1,4],[17,2],2,1,0),
      ("rank5-singleton-layout",[2,1,3,1,4],[2,1,1,4],[4,0,17,1],1,2,1),
      ("rank8-empty-gradient",[2,1,0,1,1,1,1,4],[1,0,1,1,1,1,4],canonical([1,0,1,1,1,1,4]),19,0,1),
      ("rank8-empty-output-scalar-gradient",[2,1,0,1,1,1,1,4],[],[],1,7,0),
      ("rank16-negative-axis",[3]+[1]*14+[4],[1]*14+[4],canonical([1]*14+[4]),2,-16,-2),
      ("rank64-negative-axis",[3]+[1]*62+[4],[3]+[1]*62,[2]+[0]*62,2,-1,-4),
      ("rank64-empty",[3]+[1]*62+[0],[1]*62+[0],canonical([1]*62+[0]),19,0,-3)]
    out=[]
    for name,shape,grad_shape,strides,offset,dim,index in g:
        for dtype,(width,_) in DTYPES.items():
            extent=offset+1+sum((n-1)*s for n,s in zip(grad_shape,strides)) if math.prod(grad_shape) else 0
            raw=bytes((0,2,255,1,128,0,17,65,0,254,3,127)[i%12] for i in range(extent*width))
            row=dict(dtype=dtype,shape=grad_shape,strides=strides,offset=offset,storage_elements=extent,physical_hex=raw.hex())
            out.append(dict(id=f"{name}-dtype{dtype}",input=row,input_sizes=shape,dim=dim,index=index))
    assert len(out)==72 and len({x["id"] for x in out})==72
    return out
def refusals(sample):
    shape=sample["input_sizes"];rank=len(shape);axis=sample["dim"]%rank;size=shape[axis]
    def r(name,status,**changes):return dict(sample,**{"name":name,"status":status,**changes})
    zero=shape[:];zero[axis]=0;negative=shape[:];negative[0]=-1
    result=[r("positive-axis",2,dim=rank),r("negative-axis",2,dim=-rank-1),
      r("positive-index",2,index=size),r("negative-index",2,index=-size-1),
      r("selected-empty-axis",2,input_sizes=zero,index=0),r("negative-shape",7,input_sizes=negative),
      r("rank-zero",7,input_sizes=[]),r("rank65",7,input_sizes=[1]*65),
      r("version2",7,version=2),r("action2",7,action=2),
      r("shape-before-floor",7,malformed_shape="before-floor"),
      r("shape-too-short",7,malformed_shape="short")]
    if sample["input"]["shape"]:result.append(r("gradient-rank-exceeds-target",7,input_sizes=[1],dim=0,index=0))
    return result
def counts(sample):
    n=len(refusals(sample))
    # Eight successful frames; N errors; one late error; one stale error.
    # Eight unconditional Owner captures plus two for each error.
    return dict(frames=10+n,owners=12+2*n,snapshots=8,fields=136,refusals=n,late_rollback=1,stale_refusal=1)

