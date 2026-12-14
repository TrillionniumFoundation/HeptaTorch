"""Fixed rank-N ReLU recipes and a separate integer/exponent oracle."""
import hashlib
import importlib.util
import itertools
import json
import math
from pathlib import Path

HERE=Path(__file__).resolve().parent
BASE_PATH=HERE/"inputs.py"
BASE_SHA256="0e569248f67bc0293e118e495723fbd0a2cd0138b0f4bb13b5145514d316ddf2"
assert hashlib.sha256(BASE_PATH.read_bytes()).hexdigest()==BASE_SHA256
spec=importlib.util.spec_from_file_location("half_unary_raw_inputs",BASE_PATH)
base=importlib.util.module_from_spec(spec);spec.loader.exec_module(base)
ACTIONS={1:"relu"}
OPCODES={0:186,4:187,5:188,6:189}

def digest(value):
    return hashlib.sha256(json.dumps(value,sort_keys=True,separators=(",",":")).encode()).hexdigest()

def vector_span(recipe,output_strides):
    dimensions=sorted((step,axis) for axis,step in enumerate(output_strides) if recipe["shape"][axis]>1)
    span,inner=1,None
    for step,axis in dimensions:
        if inner is None:
            inner=recipe["strides"][axis]
            if inner not in (0,1):return 0
        if step!=span or recipe["strides"][axis]!=span*inner:break
        span*=recipe["shape"][axis]
    return span

def unary(dtype,action,word,scalar):
    assert action==1
    width=base.DTYPES[dtype][0]
    sign,magnitude=divmod(word,2**(8*width-1))
    fraction_bits,exponent_bits={0:(23,8),4:(52,11),5:(10,5),6:(7,8)}[dtype]
    exponent,fraction=divmod(magnitude,2**fraction_bits)
    nan=exponent==2**exponent_bits-1 and fraction!=0
    if nan:
        if dtype==6 and not scalar:return 65535
        if dtype==5 and not scalar:return word//1024*1024+fraction%512+512
        return word
    return 0 if sign and magnitude else word

def expected(recipe,action,output_strides=None):
    width=base.DTYPES[recipe["dtype"]][0]
    result=dict(dtype=base.DTYPES[recipe["dtype"]][1],width=width,shape=list(recipe["shape"]),numel=math.prod(recipe["shape"]))
    if output_strides is None:return result
    assert len(output_strides)==len(recipe["shape"])
    span=vector_span(recipe,output_strides);raw=bytes.fromhex(recipe["physical_hex"]);logical=bytearray()
    for coordinate in (() if result["numel"]==0 else itertools.product(*(range(n) for n in recipe["shape"]))):
        source=recipe["offset"]+sum(n*s for n,s in zip(coordinate,recipe["strides"]))
        output=sum(n*s for n,s in zip(coordinate,output_strides))
        word=int.from_bytes(raw[width*source:width*(source+1)],"little")
        scalar=not(span and output%span<(span//32)*32)
        logical.extend(unary(recipe["dtype"],action,word,scalar).to_bytes(width,"little"))
    result["logical_hex"]=logical.hex()
    return result

def cases():
    originals=base.cases()
    assert len(originals)==1140
    recipes=[(row["id"],row["input"]) for row in originals]
    for dtype in (5,6):
        label="f16" if dtype==5 else "bf16"
        for first in range(0,65536,1024):
            words=tuple(range(first,first+1024))
            recipe=base.operand(dtype,[1024],phase=0,words=words)
            recipe["offset"]=0;recipe["storage_elements"]=1024
            recipe["physical_hex"]=b"".join(word.to_bytes(2,"little") for word in words).hex()
            recipes.append((f"{label}-all16-{first:05d}",recipe))
        for number,stride in enumerate(((1<<61)-1,1<<61,(1<<62)-1,1<<62,(1<<62)+1,(1<<63)-1,0,1)):
            recipes.append((f"{label}-empty-width-order-{number}",base.operand(dtype,[2,0,3],[stride,1,1],phase=1)))
        recipe=base.operand(dtype,[65536],[2],words=(0,))
        raw=bytearray.fromhex(recipe["physical_hex"])
        for word in range(65536):
            at=2*(recipe["offset"]+2*word);raw[at:at+2]=word.to_bytes(2,"little")
        recipe["physical_hex"]=raw.hex()
        recipes.append((label+"-all16-strided-scalar",recipe))
        nan_words=(0x7c01,0xfc01,0x7e34,0xfe34) if dtype==5 else (0x7f81,0xff81,0x7fd2,0xffd2)
        for count in (15,16,17,31,32,33,47,48,49,63,64,65,95,96,97):
            geometries=(([count],[0]),([3,count],[count,1]),([count,3],[1,count]),
                        ([3,count],[count+2,1]),([count,3],[1,count+2]),
                        ([3,count],[0,1]),([count,3],[1,0]),([3,count],[1,0]),([count,3],[0,1]))
            for number,(shape,strides) in enumerate(geometries):
                recipes.append((f"{label}-boundary-{count}-{number}",base.operand(dtype,shape,strides,words=nan_words)))
        for rank in (4,8,16,32,64):
            for count in (31,32,33,64,65):
                shape=[1]*rank;shape[0]=2;shape[-1]=count
                broadcast=base.contiguous(shape);broadcast[0]=0
                for label2,strides in (("c",base.contiguous(shape)),
                    ("reverse",base.dense(shape,list(reversed(range(rank))))),("broadcast",broadcast)):
                    recipes.append((f"{label}-highrank-{rank}-{count}-{label2}",base.operand(dtype,shape,strides,words=nan_words)))
    rows=[dict(id=name,dtype=recipe["dtype"],input=recipe,
               expected={str(action):expected(recipe,action) for action in ACTIONS}) for name,recipe in recipes]
    assert len(rows)==1706 and len({row["id"] for row in rows})==1706
    assert {len(row["input"]["shape"]) for row in rows}==set(range(65))
    for dtype in (5,6):
        exhaustive=[row for row in rows if row["dtype"]==dtype and "-all16-" in row["id"] and "scalar" not in row["id"]]
        words=[]
        for row in exhaustive:
            raw=bytes.fromhex(row["input"]["physical_hex"])
            words.extend(int.from_bytes(raw[at:at+2],"little") for at in range(0,2048,2))
        assert words==list(range(65536))
        scalar=next(row["input"] for row in rows if row["dtype"]==dtype and row["id"].endswith("-strided-scalar"))
        raw=bytes.fromhex(scalar["physical_hex"])
        assert [int.from_bytes(raw[2*at:2*(at+1)],"little") for at in base.addresses(scalar)]==list(range(65536))
    return rows
