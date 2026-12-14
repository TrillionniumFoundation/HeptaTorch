"""Frozen canonical population plus raw Bool byte/layout inputs; no execution model."""
import hashlib
import importlib.util
import math
from pathlib import Path

HERE = Path(__file__).resolve().parent
BASE_SHA = "8d7510707ab25166d6bf0cc141681484b80573ee44f8fd30e4cefb800d22c0e7"
assert hashlib.sha256((HERE/"base_cases.py").read_bytes()).hexdigest() == BASE_SHA
spec = importlib.util.spec_from_file_location("flip_rawbool_frozen_base",HERE/"base_cases.py")
base = importlib.util.module_from_spec(spec)
spec.loader.exec_module(base)
DTYPES,digest,operand = base.DTYPES,base.digest,base.operand


def raw_operand(shape,strides,offset=1,uniform=None):
    extent = offset+1+sum(max(0,n-1)*s for n,s in zip(shape,strides))+2
    raw = bytes([uniform]*extent) if uniform is not None else bytes((i*73+19)&255 for i in range(extent))
    return dict(dtype=1,width=1,shape=list(shape),strides=list(strides),offset=offset,
                storage_elements=extent,physical_hex=raw.hex())


def masks(rank):
    if rank == 0:
        return [[],[0],[-1]]
    if rank <= 4:
        return [[i-rank if mask%2 else i for i in range(rank) if mask&(1<<i)] for mask in range(1<<rank)]
    return [[],[0],[-1],list(range(rank)),[0,-1],list(range(0,rank,2)),list(range(1,rank,2))]


def geometries():
    return [
        ("scalar",[],[],1),
        ("dense2",[5,13],[13,1],2),
        ("vertical",[5,33],[33,1],1),
        ("transpose",[33,5],[1,33],2),
        ("holes",[4,17],[40,2],1),
        ("overlap",[4,17],[1,1],2),
        ("broadcast0",[4,17],[0,1],1),
        ("broadcast1",[4,17],[1,0],2),
        ("broadcastall",[4,17],[0,0],1),
        ("dense3",[2,3,17],[51,17,1],0),
        ("permute3",[3,17,2],[17,1,51],1),
        ("channelslast",[2,3,5,7],[105,1,21,3],2),
        ("singleton-zero",[1,3,1,5],[0,5,700,1],1),
        ("singleton-middle",[2,1,3],[3,0,1],2),
        ("singleton-permute",[2,1,3],[1,99,2],0),
        ("singleton-overlap",[1,2,1,2],[0,1,9,1],1),
        ("empty",[3,0,33],[33,33,1],0),
        ("rank8",[2,1,1,2,1,1,1,2],[128,0,1,7,8,1,0,1],1),
        ("rank64",[2]+[1]*62+[3],[3]+[0]*62+[1],0),
        ("rank64-last",[1]*63+[2],[1]*64,2),
    ]


def cases():
    result = base.cases()
    assert len(result) == 942 and base.digest(result) == "3ea58117ed62460733090379faf2e524f17b73ed1fcb80c69d450655c4b7a5eb"
    def add(label,shape,strides,dims,offset=1,uniform=None,view=False):
        result.append(dict(id="raw-"+label,input=raw_operand(shape,strides,offset,uniform),
                           retained_view=view,dims=list(dims)))
    lengths=(0,1,2,3,7,8,15,16,17,31,32,33,63,64,65,95,96,97,127,128,129,255,256,257,511,512,513,1023)
    for n in lengths:
        for stride in (0,1,2,3,7):
            for d,dims in enumerate(([],[0],[-1])):
                add(f"vector-{n}-stride-{stride}-dims-{d}",[n],[stride],dims)
    for label,shape,strides,offset in geometries():
        for pattern in (None,2,127,255):
            for d,dims in enumerate(masks(len(shape))):
                for view in ((False,True) if label in ("dense2","overlap","rank8","rank64") else (False,)):
                    add(f"{label}-p{pattern}-dims{d}-view{int(view)}",shape,strides,dims,offset,pattern,view)
    for byte in range(256):
        for label,shape,strides,dims in (
            ("scalar-empty",[],[],[]),("scalar-axis",[],[],[0]),
            ("vector",[257],[1],[0]),("vertical",[3,33],[33,1],[0]),
            ("horizontal",[3,33],[33,1],[1]),("transpose",[33,3],[1,33],[1])):
            add(f"allbytes-{byte}-{label}",shape,strides,dims,1,byte)
    state=0x6a09e667
    def draw(bound):
        nonlocal state
        state=(1664525*state+1013904223)&0xffffffff
        return (state>>8)%bound
    for number in range(1024):
        rank=draw(7)
        shape=[draw(5) for _ in range(rank)]
        kind=draw(4)
        if kind in (0,1):
            order=list(range(rank))
            for i in range(rank-1,0,-1):
                j=draw(i+1)
                order[i],order[j]=order[j],order[i]
            strides=[0]*rank
            stride=1
            for i in order:
                strides[i]=stride
                stride*=max(1,shape[i])
            if kind == 1:
                strides=[s*(1+draw(3)) if draw(4) else 0 for s in strides]
        else:
            strides=[draw(19) for _ in range(rank)]
        dims=[i-rank if number%2 else i for i in range(rank) if draw(2)]
        add(f"geometry-{number:04d}",shape,strides,dims,draw(4),None,rank>1 and number%7==0)
    assert len({row["id"] for row in result}) == len(result)
    return result


def coverage(rows):
    result=base.coverage(rows)
    result.update(canonical_bool_only=False,raw_bool_extension_cases=sum(row["id"].startswith("raw-") for row in rows),
                  original_942_cases_preserved=True,all_256_uniform_bool_bytes=True,
                  generated_geometry_cases=sum(row["id"].startswith("raw-geometry-") for row in rows))
    return result
