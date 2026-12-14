#!/usr/bin/env python3
"""Independent, deterministic raw16 input corpus for bounded typed leaf backward."""
import copy,itertools,json,math,struct
from pathlib import Path

def canonical(value):return json.dumps(value,sort_keys=True,separators=(",",":"),allow_nan=False).encode()
def strides(shape):
    result=[0]*len(shape);n=1
    for i in range(len(shape)-1,-1,-1):result[i]=n;n*=shape[i]
    return result
def descriptor(dtype,shape,step,offset,words):
    return dict(dtype=dtype,shape=list(shape),strides=list(step),storage_offset_elements=offset,
                storage_elements=len(words),physical_hex=b"".join(struct.pack("<H",x)for x in words).hex())
def patterns(dtype):
    if dtype==5:return [[0x3c00,0xbc00,0x3555,0xb555],[0x7bff,0xfbff,0x7bfe,0xfbfe],[1,0x8001,0x3ff,0x83ff],[0x8000,0,0x8000,0],[0x3555,0x3556,1,0x8001]]
    return [[0x3f80,0xbf80,0x3eab,0xbeab],[0x7f7f,0xff7f,0x7f7e,0xff7e],[1,0x8001,0x7f,0x807f],[0x8000,0,0x8000,0],[0x3eab,0x3eac,1,0x8001]]
def make(dtype,rank,index):
    mode=rank%4
    count=4 if mode in (1,3) else 2
    base_shape=[1]*(rank-1)+[count]
    base_offset=1 if mode in (1,2) else 0
    base_words=([0x1234]+[0x3c00 if dtype==5 else 0x3f80]*count+[0x4321])if base_offset else [0x3c00 if dtype==5 else 0x3f80]*count
    base=descriptor(dtype,base_shape,strides(base_shape),base_offset,base_words)
    view_shape=[1]*(rank-2)+[2,2] if mode==3 else [1]*(rank-1)+[2]
    view_stride=strides(view_shape)
    if mode==1:view_stride[-1]=2
    if mode==3:view_stride[-2:]=[1,2]
    if rank==64:view_stride[0]=(1<<63)-1
    view=dict(shape=view_shape,strides=view_stride,storage_offset_elements=base_offset)
    seed_stride=strides(view_shape)
    seed_count=math.prod(view_shape)
    words=patterns(dtype)[rank%5][:seed_count]
    if mode==2:seed_stride[-1]=0
    if rank==64:seed_stride[0]=(1<<63)-1
    seed=descriptor(dtype,view_shape,seed_stride,1,[0x3210]+words+[0x1111])
    return dict(index=index,name=f"dtype{dtype}-rank{rank}-layout{mode}-pattern{rank%5}",implementation_domain="supported",
                base=base,view=view,seed=seed,seed_alias=False,clear_grad=rank%3==0,
                release_order="base_then_view" if rank%2==0 else "view_then_base",private_leaf_backward=rank%2==0,
                repeats=3,refusal=None)
def rows():
    result=[]
    for dtype in (5,6):
        for rank in range(5,65):result.append(make(dtype,rank,len(result)))
    for dtype in (5,6):
        for refusal in ("root_leaf","seed_alias","overlap_view","empty_view","wrong_shape","infinite_seed","nan_seed","stale_view_version"):
            r=make(dtype,5,len(result));r.update(name=f"dtype{dtype}-{refusal}",implementation_domain="unsupported",
                refusal=refusal,clear_grad=False,private_leaf_backward=False)
            if refusal=="root_leaf":
                r["seed"]=descriptor(dtype,r["base"]["shape"],r["base"]["strides"],0,[0x3c00 if dtype==5 else 0x3f80]*4)
            elif refusal=="seed_alias":
                r["seed_alias"]=True
                r["seed"]=descriptor(dtype,r["view"]["shape"],r["view"]["strides"],r["view"]["storage_offset_elements"],
                                     list(struct.unpack("<"+"H"*r["base"]["storage_elements"],bytes.fromhex(r["base"]["physical_hex"]))))
            elif refusal=="overlap_view":r["view"]["strides"][-1]=0
            elif refusal=="empty_view":
                r["view"]["shape"][-1]=0;r["seed"]["shape"][-1]=0
            elif refusal=="wrong_shape":
                r["seed"]=descriptor(dtype,[1]*4+[3],[3,3,3,3,1],0,[0x3c00 if dtype==5 else 0x3f80]*3)
            elif refusal in ("infinite_seed","nan_seed"):
                words=list(struct.unpack("<"+"H"*r["seed"]["storage_elements"],bytes.fromhex(r["seed"]["physical_hex"])))
                words[r["seed"]["storage_offset_elements"]]=(0x7c00 if dtype==5 else 0x7f80)+(1 if refusal=="nan_seed" else 0)
                r["seed"]["physical_hex"]=b"".join(struct.pack("<H",x)for x in words).hex()
            result.append(r)
    assert len(result)==136 and sum(x["implementation_domain"]=="supported" for x in result)==120
    return result
def load(path):
    raw=Path(path).read_bytes();lines=raw.splitlines(keepends=True);items=[json.loads(x)for x in lines]
    assert len(items)==136 and all(canonical(x)+b"\n"==line for x,line in zip(items,lines))
    assert items==rows()
    return raw,items
if __name__=="__main__":
    p=Path(__file__).resolve().parent/"recipes.jsonl"
    with p.open("xb")as f:f.write(b"".join(canonical(x)+b"\n"for x in rows()))
