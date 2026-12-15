#!/usr/bin/env python3
"""Fixed148 inputs for real bounded op44 chains:132 supported and16 declared refusals."""
import copy,json,math,struct
from pathlib import Path
TOTAL=148
SUPPORTED=132
REFUSED=16
def canonical(value):return json.dumps(value,sort_keys=True,separators=(",",":"),allow_nan=False).encode()
def strides(shape):
    out=[0]*len(shape);n=1
    for i in range(len(shape)-1,-1,-1):out[i]=n;n*=shape[i]
    return out
def geometry(rank,count,offset):
    shape=[1]*(rank-1)+[count];step=strides(shape)
    if rank==64:step[0]=(1<<63)-1
    return dict(shape=shape,strides=step,storage_offset_elements=offset)
def descriptor(dtype,shape,step,offset,words):
    return dict(dtype=dtype,shape=list(shape),strides=list(step),storage_offset_elements=offset,
                storage_elements=len(words),physical_hex=b"".join(struct.pack("<H",x)for x in words).hex())
def patterns(dtype):
    return ([[0x3c00,0xbc00],[0x7bff,0xfbff],[1,0x8001],[0x8000,0],[0x3555,0xb556]] if dtype==5 else
            [[0x3f80,0xbf80],[0x7f7f,0xff7f],[1,0x8001],[0x8000,0],[0x3eab,0xbeac]])
def make(dtype,rank,index,depth=3,depth_case=False):
    n=2*depth+2 if depth_case else 8
    b=geometry(rank,n,0);one=0x3c00 if dtype==5 else 0x3f80
    base=descriptor(dtype,b["shape"],b["strides"],0,[one]*n)
    views=[]
    for j in range(depth):
        r=5+(rank-5+j)%60
        count=n-2*(j+1);g=geometry(r,count,j+1)
        # Several complete dimensions have extent>1; all remain C contiguous.
        if count%2==0 and j%2==0:
            g["shape"][-2:]=[2,count//2];g["strides"]=strides(g["shape"])
            if r==64:g["strides"][0]=(1<<63)-1
        views.append(g)
    last=views[-1];pattern=patterns(dtype)[rank%5];count=math.prod(last["shape"])
    words=[pattern[j%2]for j in range(count)]
    seed=descriptor(dtype,last["shape"],strides(last["shape"]),1,[0x3210]+words+[0x1111])
    return dict(index=index,name=f"dtype{dtype}-rank{rank}-depth{depth}-{'depth' if depth_case else 'rank'}",
        implementation_domain="supported",base=base,views=views,seed=seed,seed_alias=False,
        clear_grad=rank%3==0,base_first=rank%2==0,reverse_intermediate_release=rank%4>=2,
        repeats=3,refusal=None)
def rows():
    out=[]
    for dtype in(5,6):
        for rank in range(5,65):out.append(make(dtype,rank,len(out)))
        for depth in(1,2,4,8,32,64):out.append(make(dtype,5+(depth%60),len(out),depth,True))
    for dtype in(5,6):
        for refusal in("root_leaf","seed_alias","wrong_shape","infinite_seed","nan_seed","stale_view_version","retain_graph_false","wrong_dtype"):
            r=make(dtype,5,len(out));r.update(name=f"dtype{dtype}-{refusal}",implementation_domain="unsupported",refusal=refusal,clear_grad=False)
            if refusal=="root_leaf":r["seed"]=copy.deepcopy(r["base"])
            elif refusal=="seed_alias":
                r["seed_alias"]=True;r["seed"]=dict(copy.deepcopy(r["base"]),**r["views"][-1])
            elif refusal=="wrong_shape":
                g=geometry(5,3,0);r["seed"]=descriptor(dtype,g["shape"],g["strides"],0,[0x3c00 if dtype==5 else 0x3f80]*3)
            elif refusal in("infinite_seed","nan_seed"):
                raw=bytearray.fromhex(r["seed"]["physical_hex"]);word=(0x7c00 if dtype==5 else 0x7f80)+int(refusal=="nan_seed")
                struct.pack_into("<H",raw,2*r["seed"]["storage_offset_elements"],word);r["seed"]["physical_hex"]=raw.hex()
            elif refusal=="wrong_dtype":
                other=11-dtype;g=r["seed"];r["seed"]=descriptor(other,g["shape"],g["strides"],1,[0x3210]+patterns(other)[0]+[0x1111])
            out.append(r)
    assert len(out)==TOTAL and sum(x["implementation_domain"]=="supported"for x in out)==SUPPORTED
    return out
def roles(spec):return ["base",*("v"+str(i)for i in range(len(spec["views"]))),"seed"]
def root_role(spec):return "v"+str(len(spec["views"])-1)
def plan(spec):
    actions=[("observe","before")]
    if spec["implementation_domain"]=="supported":
        actions += [("backward","backward"+str(i))for i in range(1,4)]
        if spec["clear_grad"]:actions += [("clear","cleared"),("backward","backward4")]
        middle=["v"+str(i)for i in range(len(spec["views"])-1)]
        if spec["reverse_intermediate_release"]:middle.reverse()
        if spec["base_first"]:actions += [("release","base"),("backward","private-leaf-backward")]
        actions += [("release",n)for n in middle]
        actions += [("backward","private-chain-backward")]
        if not spec["base_first"]:actions += [("release","base"),("backward","private-leaf-backward")]
    else:
        actions += [("refused-backward","torch-native-domain-refusal")]
        actions += [("release",n)for n in roles(spec)if n.startswith("v")and n!=root_role(spec)]
        actions += [("release","base")]
    actions += [("release",root_role(spec)),("release","seed")]
    if spec["implementation_domain"]=="supported":
        if spec["clear_grad"]:actions += [("release","grad1")]
        actions += [("release","grad0")]
    else:actions += [("release-if-present","grad0")]
    return actions
def load(path):
    raw=Path(path).read_bytes();lines=raw.splitlines(keepends=True);items=[json.loads(x)for x in lines]
    assert items==rows()and all(canonical(x)+b"\n"==line for x,line in zip(items,lines))
    return raw,items
if __name__=="__main__":
    p=Path(__file__).resolve().parent/"recipes.jsonl"
    with p.open("xb")as stream:stream.write(b"".join(canonical(x)+b"\n"for x in rows()))
