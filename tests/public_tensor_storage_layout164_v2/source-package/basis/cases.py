"""Literal ordinary Tensor layouts for the versioned metadata interface."""
import math
WIDTH={0:4,1:1,2:8,4:8,5:2,6:2}
RANKS=(0,1,2,4,5,8,16,32,64)
def population():
    out=[]
    for dtype,width in WIDTH.items():
        for rank in RANKS:
            for layout in ("dense","offset_holes","empty_with_storage"):
                if rank==0 and layout=="empty_with_storage":continue
                shape=[1]*rank
                if rank:shape[-1]=0 if layout=="empty_with_storage" else 2
                if rank>=2 and layout!="empty_with_storage":shape[0]=2
                strides=[0]*rank;step=2 if layout=="offset_holes" else 1
                for i in reversed(range(rank)):
                    strides[i]=step;step*=max(1,shape[i])
                offset=3 if layout=="offset_holes" else 0
                count=math.prod(shape)
                span=1+sum((d-1)*s for d,s in zip(shape,strides)) if count else 0
                storage=offset+span+3 if layout=="offset_holes" else (7 if not count else count)
                raw=b"".join((i%2).to_bytes(width,"little") for i in range(storage))
                out.append(dict(index=len(out),name="dtype%d-rank%d-%s"%(dtype,rank,layout),dtype=dtype,width=width,
                    rank=rank,shape=shape,strides=strides,offset=offset,storage_elements=storage,
                    storage_hex=raw.hex(),layout=layout,requires_grad=False))
    if len(out)!=156:raise ValueError("complete156 population")
    return out
def logical_bytes(case,shape=None,strides=None):
    shape=case["shape"] if shape is None else shape
    strides=case["strides"] if strides is None else strides
    raw=bytes.fromhex(case["storage_hex"]);width=case["width"];count=math.prod(shape);out=bytearray()
    for linear in range(count):
        rem=linear;physical=case["offset"]
        for d,s in reversed(list(zip(shape,strides))):
            physical+=(rem%d)*s;rem//=d
        out.extend(raw[physical*width:(physical+1)*width])
    return bytes(out)
