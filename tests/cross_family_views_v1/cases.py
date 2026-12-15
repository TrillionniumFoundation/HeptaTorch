"""Frozen bounded mixed-provenance inputs; no native or Torch execution."""
import json,struct
from pathlib import Path
TOTAL=88
SUPPORTED=80
REFUSED=8
TOPOLOGIES=("217-220","220-217","alternating8","shared-leaf")
PATTERNS=("finite","overflow","subnormal-zero","rounding","ieee")
def canonical(x):return json.dumps(x,sort_keys=True,separators=(",",":"),allow_nan=False).encode()
def strides(shape):
    result=[0]*len(shape);step=1
    for i in range(len(shape)-1,-1,-1):result[i]=step;step*=shape[i]
    return result
def geometry(rank,count,offset):
    shape=[1]*(rank-1)+[count]
    return dict(shape=shape,strides=strides(shape),storage_offset_elements=offset)
def descriptor(dtype,shape,step,offset,words):
    return dict(dtype=dtype,shape=list(shape),strides=list(step),storage_offset_elements=offset,
        storage_elements=len(words),physical_hex=struct.pack("<"+"H"*len(words),*words).hex())
def pattern(dtype,name):
    choices={
      5:{"finite":[0x3c00,0xbc00,0x3800,0xb800],"overflow":[0x7bff,0xfbff,0x7bff,0xfbff],
         "subnormal-zero":[1,0x8001,0,0x8000],"rounding":[0x3555,0xb556,0x0400,0x8400],
         "ieee":[0x7c01,0xfe02,0x7c00,0xfc00]},
      6:{"finite":[0x3f80,0xbf80,0x3f00,0xbf00],"overflow":[0x7f7f,0xff7f,0x7f7f,0xff7f],
         "subnormal-zero":[1,0x8001,0,0x8000],"rounding":[0x3eab,0xbeac,0x0080,0x8080],
         "ieee":[0x7f81,0xffc2,0x7f80,0xff80]}}
    return choices[dtype][name]
def make(dtype,rank,topology,numeric,index,refusal=None):
    base_g=geometry(rank,64,0);one=0x3c00 if dtype==5 else 0x3f80
    base=descriptor(dtype,base_g["shape"],base_g["strides"],0,[one]*64)
    if topology=="217-220":families=[217,220];parents=[-1,0];geos=[(60,2),(48,4)]
    elif topology=="220-217":families=[220,217];parents=[-1,0];geos=[(60,2),(48,4)]
    elif topology=="alternating8":
        families=[217 if i%2==0 else 220 for i in range(8)]
        parents=list(range(-1,7));geos=[(64-2*(i+1),i+1)for i in range(8)]
    else:
        assert topology=="shared-leaf";families=[217,220,220,217];parents=[-1,-1,0,1]
        geos=[(60,2),(56,4),(48,4),(48,8)]
    views=[dict(geometry(rank,n,off),parent=parent,family=family)for(n,off),parent,family in zip(geos,parents,families)]
    roots=["v"+str(i)for i in range(len(views))if i not in parents]
    count=47 if refusal=="wrong_shape" else 48
    seed_g=geometry(rank,count,1);words=[pattern(dtype,numeric)[i%4]for i in range(count)]
    seed=descriptor(dtype,seed_g["shape"],seed_g["strides"],1,[0x3210,*words,0x1111])
    return dict(index=index,name=f"dtype{dtype}-rank{rank}-{topology}-{numeric}"+("-"+refusal if refusal else ""),
        implementation_domain="unsupported"if refusal else"supported",refusal=refusal,base=base,views=views,
        roots=roots,seed=seed,seed_alias=False,clear_grad=not refusal,numeric=numeric,topology=topology)
def rows():
    result=[]
    for dtype in(5,6):
        for rank in(5,64):
            for topology in TOPOLOGIES:
                for numeric in PATTERNS:result.append(make(dtype,rank,topology,numeric,len(result)))
    for dtype in(5,6):
        for rank in(5,64):
            for refusal in("wrong_shape","stale_view_version"):
                result.append(make(dtype,rank,"shared-leaf","finite",len(result),refusal))
    assert len(result)==TOTAL and sum(x["implementation_domain"]=="supported"for x in result)==SUPPORTED
    return result
def roles(spec):return["base",*("v"+str(i)for i in range(len(spec["views"]))),"seed"]
def ancestors(spec,role):
    result=[]
    while role!="base":
        result.append(role);index=int(role[1:]);parent=spec["views"][index]["parent"]
        role="base"if parent<0 else"v"+str(parent)
    return result+["base"]
def depth(spec,role):return len(ancestors(spec,role))-1
def root_role(spec):return spec["roots"][-1]
def plan(spec):
    first,last=spec["roots"][0],spec["roots"][-1]
    events=[dict(action="observe",label="before")]
    if spec["implementation_domain"]=="supported":
        events += [dict(action="backward",label="first-root",root=first),dict(action="backward",label="shared-leaf-accumulation",root=last),
                   dict(action="backward",label="repeat-first-root",root=first),dict(action="clear",label="clear-leaf-binding"),
                   dict(action="backward",label="fresh-gradient-after-clear",root=last)]
        events += [dict(action="release",label=role)for role in roles(spec)if role.startswith("v")and role not in spec["roots"]]
        events += [dict(action="backward",label="private-chain-backward",root=first),dict(action="release",label="base"),
                   dict(action="backward",label="private-leaf-backward",root=last)]
        if first!=last:
            events += [dict(action="release",label=first),dict(action="backward",label="surviving-branch-backward",root=last)]
        events += [dict(action="release",label=last),dict(action="release",label="seed"),
                   dict(action="release",label="grad0"),dict(action="release",label="grad1")]
    else:
        events += [dict(action="refused-backward",label="independent-native-domain-refusal",root=last)]
        events += [dict(action="release",label=role)for role in roles(spec)if role.startswith("v")and role not in spec["roots"]]
        events += [dict(action="release",label="base")]
        events += [dict(action="release",label=role)for role in spec["roots"]]
        events += [dict(action="release",label="seed"),dict(action="release-if-present",label="grad0")]
    return events
def load(path):
    raw=Path(path).read_bytes();lines=raw.splitlines(keepends=True);items=[json.loads(x)for x in lines]
    assert items==rows()and len(lines)==TOTAL and all(canonical(x)+b"\n"==line for x,line in zip(items,lines))
    return raw,items
