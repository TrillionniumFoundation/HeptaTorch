"""Independent triangular-input population. Does not import Torch or native code."""
import hashlib
import json
import math

DTYPES = {0: ("float32", 4), 1: ("bool", 1), 2: ("int64", 8),
          4: ("float64", 8), 5: ("float16", 2), 6: ("bfloat16", 2)}
WORDS = {
    0: (0, 0x80000000, 0x3f800000, 0xbf800000, 1, 0x007fffff, 0x00800000,
        0x7f7fffff, 0x7f800000, 0xff800000, 0x7fc01234, 0x7f801234, 0xffc05678),
    1: (0, 1, 1, 0, 1, 0, 0),
    2: (0, 1, (1 << 63)-1, 1 << 63, (1 << 64)-1, (1 << 53)+1, 17, 91),
    4: (0, 1 << 63, 0x3ff0000000000000, 0xbff0000000000000, 1,
        0x000fffffffffffff, 0x0010000000000000, 0x7fefffffffffffff,
        0x7ff0000000000000, 0xfff0000000000000, 0x7ff8000000001234,
        0x7ff0000000001234, 0xfff8000000005678),
    5: (0, 0x8000, 0x3c00, 0xbc00, 1, 0x03ff, 0x0400, 0x7bff,
        0x7c00, 0xfc00, 0x7e35, 0x7c35, 0xfe76),
    6: (0, 0x8000, 0x3f80, 0xbf80, 1, 0x007f, 0x0080, 0x7f7f,
        0x7f80, 0xff80, 0x7fd5, 0x7f95, 0xffe6),
}
POPULATION_REVISION = "rankn-triangle-r1"
# Frozen from all inputs before either Torch or native execution.
FROZEN_POPULATION_SHA256 = "a7d8fd4dc4251343feb7a4890d30cbb37a8e8211b59877722db4f7fb80b45acc"

def canonical(value):
    return json.dumps(value, sort_keys=True, separators=(",", ":"), allow_nan=False)

def digest(value):
    return hashlib.sha256(canonical(value).encode()).hexdigest()

def contiguous(shape):
    strides, step = [], 1
    for extent in reversed(shape):
        strides.append(step)
        step *= max(1, extent)
    return strides[::-1]

def operand(dtype, shape, strides=None, offset=0, phase=0, storage_elements=None):
    shape = list(shape)
    strides = contiguous(shape) if strides is None else list(strides)
    if len(shape) != len(strides) or any(n < 0 for n in shape) or any(s < 0 for s in strides):
        raise ValueError("nonnegative explicit input geometry")
    count = math.prod(shape)
    minimum = offset+1+sum((n-1)*s for n,s in zip(shape,strides)) if count else offset
    storage_elements = minimum+2 if storage_elements is None else storage_elements
    if not (0 <= offset <= storage_elements and storage_elements >= minimum):
        raise ValueError("complete input Storage")
    width = DTYPES[dtype][1]
    words = WORDS[dtype]
    raw = b"".join(words[(i+phase)%len(words)].to_bytes(width,"little")
                   for i in range(storage_elements))
    return dict(dtype=dtype,shape=shape,strides=strides,offset=offset,
                width=width,storage_elements=storage_elements,physical_hex=raw.hex())

def layouts():
    return [
        ("dense-wide",[3,5],[5,1],0,None),
        ("dense-tall",[5,3],[3,1],2,None),
        ("square",[4,4],[4,1],1,None),
        ("transpose",[3,5],[1,3],1,None),
        ("holes",[3,5],[13,2],2,None),
        ("zero-row",[3,5],[0,1],3,None),
        ("zero-column",[3,5],[1,0],2,None),
        ("all-zero-strides",[3,5],[0,0],1,None),
        ("overlap",[3,5],[1,1],2,None),
        ("singleton-row",[1,7],[97,2],1,None),
        ("singleton-column",[7,1],[2,97],1,None),
        ("singleton-matrix",[1,1],[(1<<63)-1,(1<<63)-1],0,1),
        ("empty-row",[0,5],[5,1],0,0),
        ("empty-column",[5,0],[1,1],2,4),
        ("empty-both",[0,0],[11,7],3,5),
        ("empty-batch",[0,3,5],[31,5,1],2,6),
        ("dense-batch",[2,3,5],[15,5,1],2,None),
        ("transpose-batch",[2,3,5],[15,1,3],1,None),
        ("permuted-batch",[2,3,5],[1,10,2],2,None),
        ("broadcast-batch",[4,3,5],[0,5,1],1,None),
        ("channels-last",[2,3,4,5],[60,1,15,3],2,None),
        ("overlapping-batch",[2,3,5],[1,1,1],1,None),
        ("singleton-extreme-stride",[1,3,5],[(1<<63)-1,5,1],1,None),
        ("huge-empty-middle",[262144,0,262144],[262144,262144,1],0,0),
        ("huge-empty-leading",[0,262144,262144],[68719476736,262144,1],0,0),
        ("tail31",[2,31],[31,1],1,None),
        ("tail32",[2,32],[32,1],1,None),
        ("tail33",[2,33],[33,1],1,None),
        ("tail65",[2,65],[65,1],1,None),
    ]

def cases():
    rows = []
    def add(label, source, action, diagonal, retained_view=False, category="geometry"):
        rows.append(dict(id=f"d{source['dtype']}-{label}-a{action}-k{diagonal}",
            category=category,input=source,action=action,diagonal=diagonal,
            retained_view=retained_view))
    for dtype in DTYPES:
        for index,(label,shape,strides,offset,storage) in enumerate(layouts()):
            source=operand(dtype,shape,strides,offset,index,storage)
            nr,nc=shape[-2:]
            diagonals=sorted({-(1<<63),-(1<<31),-nr-1,-nr,-1,0,1,nc-1,nc,nc+1,(1<<31)-1,(1<<63)-1})
            retained=label in ("transpose","holes","all-zero-strides","permuted-batch","broadcast-batch")
            for action in (1,2):
                for diagonal in diagonals:
                    add(label,source,action,diagonal,retained)
        for rank in range(2,65):
            shape=[1]*(rank-2)+[3,5]
            if rank>2:shape[0]=2
            strides=contiguous(shape)
            if rank%3==0:strides[-2:]=[1,3]
            elif rank%3==1:strides[-2]=0
            source=operand(dtype,shape,strides,1,rank)
            for action in (1,2):
                add(f"rank{rank}",source,action,(-1,0,1)[rank%3],
                    rank in (8,32,64),"ranks")
        for label,shape in (("rank0",[]),("rank1-empty",[0]),("rank1",[5])):
            source=operand(dtype,shape)
            for action in (1,2):
                for diagonal in (-(1<<63),0,(1<<63)-1):
                    add(label,source,action,diagonal,False,"rank-errors")
    # Raw noncanonical Bool is a separate observed representation population.
    # Its expected selected bytes are never inferred from Python truth values.
    patterns=(0,1,2,127,128,255,3,254)
    for label,shape,strides in (("rawbool-dense",[3,5],[5,1]),
                               ("rawbool-transpose",[3,5],[1,3]),
                               ("rawbool-broadcast",[3,5],[0,1]),
                               ("rawbool-tail33",[2,33],[33,1])):
        for phase in (0,1,3):
            source=operand(1,shape,strides,1,phase)
            source["physical_hex"]=bytes(patterns[(i+phase)%len(patterns)]
                for i in range(source["storage_elements"])).hex()
            for action in (1,2):
                for diagonal in (-(1<<63),-1,0,1,(1<<63)-1):
                    add(label+f"-p{phase}",source,action,diagonal,True,"raw-bool")
    if len({r["id"] for r in rows})!=len(rows):
        raise ValueError("unique independent case identities")
    if FROZEN_POPULATION_SHA256 is not None and digest(rows)!=FROZEN_POPULATION_SHA256:
        raise ValueError("frozen independent population changed")
    return rows

def coverage(rows):
    return dict(cases=len(rows),population_revision=POPULATION_REVISION,
        dtype_ids=sorted({r["input"]["dtype"] for r in rows}),
        ranks=sorted({len(r["input"]["shape"]) for r in rows}),
        actions=sorted({r["action"] for r in rows}),
        categories={k:sum(r["category"]==k for r in rows)
                    for k in ("geometry","ranks","rank-errors","raw-bool")},
        empty_sources=sum(math.prod(r["input"]["shape"])==0 for r in rows),
        retained_view_inputs=sum(r["retained_view"] for r in rows),
        signed_minimum_diagonals=sum(r["diagonal"]==-(1<<63) for r in rows),
        signed_maximum_diagonals=sum(r["diagonal"]==(1<<63)-1 for r in rows),
        signaling_nan_bits_included=True,noncanonical_bool_observed=True)
