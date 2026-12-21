"""Fixed new first-order F32 cumsum population; no historical AD result is imported."""
import math
import struct

SCHEMA="heptatorch.cumsum-ad-f32.public-population.v1"

def bits(value):return struct.pack("<f",value).hex()

def cases():
    rows=[]
    shapes=[[],[4],[2,3],[2,2,3],[1,2,2,3]]
    for shape in shapes:
        rank=len(shape)
        for axis in range(max(1,rank)):
            for dim in (axis,axis-max(1,rank)):
                count=math.prod(shape)
                words=[bits((i%7-3)*0.25) for i in range(count)]
                seed=[bits((1 if i%2 else -1)*(i%3+1)*0.5) for i in range(count)]
                rows.append(dict(name="rank%d-dim%d"%(rank,dim),shape=shape,dim=dim,
                    input_words=words,seed_words=seed,tracked=True,mode="single",release_intermediate=False))
    for name,shape,dim,mode,tracked,release in (
        ("positive-and-negative-zero", [4],0,"single",True,False),
        ("scalar-negative-zero",[],0,"single",True,False),
        ("nested-release", [2,3],-1,"nested",True,True),
        ("shared-branch", [2,3],0,"branch",True,False),
        ("untracked", [2,3],1,"single",False,False),
        ("empty-vector",[0],0,"single",True,False),
        ("empty-matrix",[2,0],-1,"single",True,False),
        ("empty-rank4",[1,2,0,3],2,"single",True,False)):
        count=math.prod(shape)
        words=[("00000000","00000080","0000803f","000080bf")[i%4] for i in range(count)]
        if name=="scalar-negative-zero":words=["00000080"]
        seed=[("00000080","00000000","000000bf","0000003f")[i%4] for i in range(count)]
        rows.append(dict(name=name,shape=shape,dim=dim,input_words=words,seed_words=seed,
                         tracked=tracked,mode=mode,release_intermediate=release))
    for index,row in enumerate(rows):row["index"]=index
    validate(rows)
    return rows

def validate(rows):
    assert type(rows) is list and len(rows)==30
    assert len({r["name"] for r in rows})==len(rows)
    for i,r in enumerate(rows):
        assert set(r)=={"index","name","shape","dim","input_words","seed_words","tracked","mode","release_intermediate"}
        assert type(r["index"]) is int and r["index"]==i and type(r["name"]) is str
        assert type(r["shape"]) is list and len(r["shape"])<=4
        assert all(type(x) is int and 0<=x<=262144 for x in r["shape"])
        assert type(r["dim"]) is int and -max(1,len(r["shape"]))<=r["dim"]<max(1,len(r["shape"]))
        assert type(r["tracked"]) is bool and type(r["release_intermediate"]) is bool
        assert r["mode"] in ("single","nested","branch")
        assert not r["release_intermediate"] or r["mode"]=="nested"
        for key in ("input_words","seed_words"):
            assert type(r[key]) is list and len(r[key])==math.prod(r["shape"])
            assert all(type(x) is str and len(x)==8 and bytes.fromhex(x).hex()==x for x in r[key])
    return dict(cases=len(rows),tracked=sum(r["tracked"] for r in rows),
        input_words=sum(len(r["input_words"]) for r in rows),
        seed_words=sum(len(r["seed_words"]) for r in rows),
        cumsum_calls=sum(2 if r["mode"] in ("nested","branch") else 1 for r in rows),
        backward_calls=sum(3 if r["tracked"] else 0 for r in rows),
        signed_zero_cases=2,empty_cases=3,rank_population=sorted({len(r["shape"]) for r in rows}),
        comparison="exact binary32 words, including zero sign; no tolerance widening")

def values(words):return [struct.unpack("<f",bytes.fromhex(word))[0] for word in words]
