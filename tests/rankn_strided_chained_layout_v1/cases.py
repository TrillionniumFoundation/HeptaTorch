#!/usr/bin/env python3
"""Fixed chained AsStrided fixtures; no Tensor output or gradient model."""
import hashlib
import json
import math
import struct
SCHEMA='heptatorch.rankn-strided-chained-layout.population.v1'
RANKS=tuple(range(5,65))
CROSS_RANKS=(5,6,8,16,32,64)
RETAIN_GRAPH=(True,True,False,False)
WORDS=(0,0x80000000,0x3f800000,0xbf800000,0x3e800000,0xbe800000,0x4b800000,0xcb800000,0x33800000,0xb3800000,0x00800000,0x80800000,0x007fffff,0x807fffff,0x3f000001,0xbf000001,0x3fc00000,0xbfc00000,0x40000000,0xc0000000)
PROFILES=["transpose","gapped","zero-row","zero-column","both-zero","positive-overlap","conservative-overlap","offset-shift","empty-intermediate","empty-output","multi-zero-axis","skew-overlap"]
def canonical(value):
    return json.dumps(value,sort_keys=True,separators=(',',':'),allow_nan=False).encode()
def digest(value):
    return hashlib.sha256(canonical(value)).hexdigest()
def contiguous_strides(shape):
    out=[0]*len(shape); stride=1
    for axis in range(len(shape)-1,-1,-1):
        out[axis]=stride; stride*=max(shape[axis],1)
    return out
def geometry(shape,strides,offset,storage):
    assert 5<=len(shape)<=64 and len(shape)==len(strides)
    assert all(type(x) is int and x>=0 for x in shape+strides+[offset,storage])
    if math.prod(shape): assert offset+sum((n-1)*s for n,s in zip(shape,strides))<storage
    return dict(dtype=0,shape=list(shape),strides=list(strides),offset=offset,storage_elements=storage)
def tensor(shape,strides,offset,storage,phase):
    out=geometry(shape,strides,offset,storage)
    out['physical_hex']=b''.join(struct.pack('<I',WORDS[(i*7+phase)%len(WORDS)]) for i in range(storage)).hex()
    return out
def padded(tail,rank):
    return [1]*(rank-len(tail))+list(tail)
def intermediate(tail,rank,offset,storage,variant):
    shape=padded(tail,rank); strides=contiguous_strides(shape)
    for axis in range(rank-len(tail)): strides[axis]=0 if variant else 19+axis
    return geometry(shape,strides,offset,storage)
def layout(profile):
    table={
      "transpose":((3,2),(1,3),3,(2,3),(3,1),3),
      "gapped":((2,3),(6,2),3,(2,3),(3,1),3),
      "zero-row":((3,3),(0,1),4,(2,3),(3,1),3),
      "zero-column":((3,3),(1,0),4,(3,3),(1,1),3),
      "both-zero":((2,3),(0,0),5,(2,3),(0,0),5),
      "positive-overlap":((3,3),(1,1),3,(3,2),(2,1),3),
      "conservative-overlap":((3,2),(2,3),2,(3,3),(1,1),3),
      "offset-shift":((2,3),(5,1),5,(2,3),(3,1),1),
      "empty-intermediate":((0,3),(0,0),46,(2,3),(3,1),2),
      "empty-output":((3,3),(1,1),3,(0,3),(3,1),47),
      "multi-zero-axis":((2,3,2),(0,1,0),3,(2,3,2),(3,1,0),2),
      "skew-overlap":((2,3),(2,1),4,(3,3),(1,1),2)}
    return table[profile]
def view(tail,strides,offset,rank,variant):
    shape=padded(tail,rank)
    prefix=[0 if variant else 23+axis for axis in range(rank-len(tail))]
    return geometry(shape,prefix+list(strides),offset,40)
def make(label,root_rank,middle_rank,output_rank,depth,profile,variant,family):
    assert profile in PROFILES and variant in (0,1) and 2<=depth<=8
    shape=padded((4,6),root_rank);strides=contiguous_strides(shape)
    if variant:strides[0]=0
    leaf=tensor(shape,strides,3,40,3+5*variant)
    tail,middle_strides,offset,last_tail,last_strides,last_offset=layout(profile)
    views=[]
    for index in range(depth-1):
        selected_offset=offset+(index%3 if math.prod(tail) else index)
        selected_rank=middle_rank if index%2==0 else root_rank
        views.append(view(tail,middle_strides,selected_offset,selected_rank,variant))
    views.append(view(last_tail,last_strides,last_offset,output_rank,variant))
    final_shape=views[-1]["shape"]
    seeds=[tensor(final_shape,contiguous_strides(final_shape),0,math.prod(final_shape),5*variant+3*step) for step in range(4)]
    return dict(id=label,schema=SCHEMA,family=family,profile=profile,variant=variant,leaf=leaf,views=views,seeds=seeds,
        retain_graph=list(RETAIN_GRAPH),clear_gradient_after_backward=1,create_graph=False,
        retain_view_gradients=False,contiguous_intermediate_inputs=False,chain_depth=depth,
        mutation={"kind":"detached-root-fill-after-construction","value":9} if variant else None)
def cases():
    rows=[]
    for rank in RANKS:
        for profile in PROFILES:
            for variant in range(2):
                rows.append(make(f"rank{rank:02d}-{profile}-v{variant}",rank,rank,rank,2,profile,variant,"all-60-ranks"))
    for left in CROSS_RANKS:
        for right in CROSS_RANKS:
            for profile in ("gapped","positive-overlap","multi-zero-axis"):
                rows.append(make(f"cross{left:02d}-{right:02d}-{profile}",left,right,left,2,profile,(left+right)%2,"cross-rank"))
    for rank in (5,64):
        for depth in (3,4,8):
            for profile in PROFILES:
                for variant in range(2):
                    rows.append(make(f"deep{depth}-rank{rank:02d}-{profile}-v{variant}",rank,rank,rank,depth,profile,variant,"deep-chain"))
    assert len(rows)==1692 and len({r["id"] for r in rows})==1692
    assert all(math.prod(r["leaf"]["shape"])<=256 and all(math.prod(g["shape"])<=256 for g in r["views"][:-1]) and math.prod(r["views"][-1]["shape"])<=4096 for r in rows)
    return rows
def coverage(rows):
    return dict(cases=len(rows),backward_calls=sum(len(r["seeds"]) for r in rows),view_constructions=sum(len(r["views"]) for r in rows),
        chain_depths=sorted({r["chain_depth"] for r in rows}),leaf_ranks=sorted({len(r["leaf"]["shape"]) for r in rows}),
        view_ranks=sorted({len(g["shape"]) for r in rows for g in r["views"]}),
        families={f:sum(r["family"]==f for r in rows) for f in sorted({r["family"] for r in rows})},
        profiles={f:sum(r["profile"]==f for r in rows) for f in PROFILES},
        detached_shared_version_mutations=sum(r["mutation"] is not None for r in rows),
        intermediate_grad_retention=False,contiguous_intermediate_inputs=False,
        numerical_expected_values_computed=False,actual_torch_executed=False,native_executed=False)
if __name__=="__main__":
    rows=cases();print(json.dumps(dict(schema=SCHEMA,population_sha256=digest(rows),**coverage(rows)),sort_keys=True))
