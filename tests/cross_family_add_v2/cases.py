"""Complete fixed terminal Add inputs; source labels are not numerical oracles."""
import json,struct
from pathlib import Path
TOTAL=92
SUPPORTED=64
REFUSED=28
TOPOLOGIES=("two-leaves","shared-leaf","common-tail8","duplicate-parent")
PATTERNS=("finite","rounding","subnormal-zero","scaled")
REFUSALS=("wrong_shape","stale_left","nonfinite_seed","merge_overflow","late_second_leaf_overflow","retain_false","forward_overflow")
def canonical(x):return json.dumps(x,sort_keys=True,separators=(",",":"),allow_nan=False).encode()
def strides(shape):
    result=[0]*len(shape);step=1
    for i in range(len(shape)-1,-1,-1):result[i]=step;step*=shape[i]
    return result
def geometry(rank,count,offset):
    shape=[1]*(rank-1)+[count]
    return dict(shape=shape,strides=strides(shape),storage_offset_elements=offset)
def descriptor(dtype,rank,count,offset,words):
    return dict(dtype=dtype,**geometry(rank,count,offset),storage_elements=len(words),
                physical_hex=struct.pack("<"+"H"*len(words),*words).hex())
def pattern(dtype,name):
    values={
      5:{"finite":[0x3c00,0xbc00,0x3800,0xb800],"rounding":[0x3555,0xb556,0x0400,0x8400],
         "subnormal-zero":[1,0x8001,0,0x8000],"scaled":[0x6400,0xe400,0x6000,0xe000],
         "max":[0x7bff]*4,"nonfinite":[0x7e01,0x7c00,0xfc00,0]},
      6:{"finite":[0x3f80,0xbf80,0x3f00,0xbf00],"rounding":[0x3eab,0xbeac,0x0080,0x8080],
         "subnormal-zero":[1,0x8001,0,0x8000],"scaled":[0x4380,0xc380,0x4300,0xc300],
         "max":[0x7f7f]*4,"nonfinite":[0x7fc1,0x7f80,0xff80,0]}}
    return values[dtype][name]
def make(dtype,rank,topology,numeric,index,refusal=None):
    if refusal in("late_second_leaf_overflow","forward_overflow"):topology="two-leaves"
    if refusal=="merge_overflow":topology="shared-leaf"
    one=0x3c00 if dtype==5 else 0x3f80
    counts=[12,14]if topology=="two-leaves"else[32 if topology=="common-tail8"else 12]
    leaves=[descriptor(dtype,rank,n,0,([pattern(dtype,"max")[0]]if refusal=="forward_overflow"else[one])*n)for n in counts]
    entries=[]
    def add(parent,family,count,offset):
        name="v"+str(len(entries));entries.append(dict(role=name,parent=parent,family=family,**geometry(rank,count,offset)));return name
    if topology in("two-leaves","shared-leaf"):
        a=add("leaf0",217,10,1);left=add(a,220,4,3)
        b=add("leaf1"if topology=="two-leaves"else"leaf0",220,12 if topology=="two-leaves"else 10,1)
        right=add(b,217,4,5)
    elif topology=="common-tail8":
        parent="leaf0"
        for i in range(6):parent=add(parent,217 if i%2==0 else 220,30-2*i,1+i)
        a=add(parent,217,12,7);left=add(a,220,4,8)
        b=add(parent,220,10,8);right=add(b,217,4,10)
    else:
        assert topology=="duplicate-parent"
        a=add("leaf0",217,10,1);left=right=add(a,220,4,3)
    count=3 if refusal=="wrong_shape"else 4
    seed_pattern="max"if refusal in("merge_overflow","late_second_leaf_overflow")else"nonfinite"if refusal=="nonfinite_seed"else numeric
    words=[pattern(dtype,seed_pattern)[i%4]for i in range(count)]
    seed=descriptor(dtype,rank,count,1,[0x3210,*words,0x1111])
    return dict(index=index,name=f"dtype{dtype}-rank{rank}-{topology}-{numeric}"+("-"+refusal if refusal else""),
        dtype=dtype,rank=rank,topology=topology,numeric=numeric,leaves=leaves,views=entries,left=left,right=right,
        seed=seed,refusal=refusal,implementation_domain="supported"if refusal is None else"unsupported",
        retain_graph=refusal!="retain_false")
def rows():
    result=[]
    for dtype in(5,6):
        for rank in(5,64):
            for topology in TOPOLOGIES:
                for numeric in PATTERNS:result.append(make(dtype,rank,topology,numeric,len(result)))
    for dtype in(5,6):
        for rank in(5,64):
            for refusal in REFUSALS:result.append(make(dtype,rank,"shared-leaf","finite",len(result),refusal))
    assert len(result)==TOTAL and sum(x["implementation_domain"]=="supported"for x in result)==SUPPORTED
    return result
def leaf_roles(spec):return["leaf"+str(i)for i in range(len(spec["leaves"]))]
def source_roles(spec):return leaf_roles(spec)+[x["role"]for x in spec["views"]]
def ancestors(spec,role):
    views={x["role"]:x for x in spec["views"]};result=[]
    while role in views:result.append(role);role=views[role]["parent"]
    assert role in leaf_roles(spec);return result+[role]
def leaf_of(spec,role):return ancestors(spec,role)[-1]
def gradient_role(round_number,leaf):return"grad"+str(round_number)+"_"+leaf
def plan(spec):
    events=[dict(action="observe",label="before")]
    if spec["implementation_domain"]=="supported":
        events += [dict(action="backward",label="Add-first",root="sum",retain_graph=True),
                   dict(action="backward",label="Add-repeat",root="sum",retain_graph=True),
                   dict(action="backward",label="left-view-interleaved",root=spec["left"],retain_graph=True),
                   dict(action="backward",label="right-view-interleaved",root=spec["right"],retain_graph=True),
                   dict(action="clear",label="clear-all-leaf-bindings"),
                   dict(action="backward",label="Add-fresh-after-clear",root="sum",retain_graph=True)]
        events += [dict(action="release",label=x["role"])for x in spec["views"]]
        events += [dict(action="backward",label="Add-private-intermediates",root="sum",retain_graph=True)]
        events += [dict(action="release",label=n)for n in leaf_roles(spec)]
        events += [dict(action="backward",label="Add-private-leaves",root="sum",retain_graph=True),
                   dict(action="release",label="sum"),dict(action="release",label="seed")]
        events += [dict(action="release",label=gradient_role(i,n))for i in(0,1)for n in leaf_roles(spec)]
    else:
        if spec["refusal"]=="late_second_leaf_overflow":
            events += [dict(action="backward",label="prime-right-finite-gradient",root=spec["right"],retain_graph=True)]
        events += [dict(action="refused-create"if spec["refusal"]=="forward_overflow"else"refused-backward",
                        label="declared-native-boundary",root="sum",retain_graph=spec["retain_graph"])]
        events += [dict(action="release",label=x["role"])for x in spec["views"]]
        events += [dict(action="release",label=n)for n in leaf_roles(spec)]
        events += [dict(action="release-if-present",label="sum"),dict(action="release",label="seed")]
        events += [dict(action="release-if-present",label=gradient_role(0,n))for n in leaf_roles(spec)]
    return events
def load(path):
    raw=Path(path).read_bytes();lines=raw.splitlines(keepends=True);items=[json.loads(x)for x in lines]
    assert items==rows()and len(lines)==TOTAL and all(canonical(x)+b"\n"==line for x,line in zip(items,lines))
    return raw,items
