"""Independent Python-integer oracle for the unchanged1437 input recipes.

This is not the missing historical Torch observation stream. No native or HIA
result, function body, or sampled output is used to construct these expectations.
"""
import itertools
import math
MASK=(1<<64)-1

def c_strides(shape):
    result=[0]*len(shape);step=1
    for axis in range(len(shape)-1,-1,-1):
        result[axis]=step;step*=max(1,shape[axis])
    return result

def contiguous(shape,strides):
    if math.prod(shape)==0:return True
    scale=1
    for size,stride in zip(reversed(shape),reversed(strides)):
        if size!=1:
            if stride!=scale:return False
            scale*=size
    return True

def channels_last(shape,strides):
    if len(shape)!=4:return False
    scale=1
    for axis in (1,3,2,0):
        if shape[axis]!=1:
            if strides[axis]!=scale:return False
            scale*=shape[axis]
    return True

def logical(geometry):
    physical=bytes.fromhex(geometry["physical_hex"]);words=[]
    for coordinates in itertools.product(*(range(x)for x in geometry["shape"])):
        offset=8*(geometry["offset"]+sum(x*s for x,s in zip(coordinates,geometry["strides"])))
        assert 0<=offset<=len(physical)-8
        words.append(int.from_bytes(physical[offset:offset+8],"little"))
    assert len(words)==geometry["numel"]
    return words

def snapshot(geometry,words,output=False):
    shape=list(geometry["shape"])
    strides=c_strides(shape)if output else list(geometry["strides"])
    raw=b"".join(x.to_bytes(8,"little")for x in words)
    physical=raw if output else bytes.fromhex(geometry["physical_hex"])
    return dict(shape=shape,strides=strides,numel=math.prod(shape),
        storage_offset=0 if output else 8*geometry["offset"],storage_bytes=len(physical),
        version=0,requires_grad=0,is_leaf=True,grad_fn=None,
        physical_hex=physical.hex(),logical_hex=raw.hex(),
        contiguous=contiguous(shape,strides),channels_last=channels_last(shape,strides),
        dtype="torch.int64",element_width=8,is_view=False,base_is_none=True)

def prefix_product(geometry,dimension,words):
    shape=geometry["shape"];rank=len(shape);extent=max(rank,1)
    assert -extent<=dimension<extent
    if rank==0:return list(words)
    axis=dimension%rank
    inner=math.prod(shape[axis+1:]);axis_length=shape[axis]
    outer=math.prod(shape[:axis]);result=[0]*len(words)
    for lane in range(outer):
        for offset in range(inner):
            accumulator=1
            for k in range(axis_length):
                index=(lane*axis_length+k)*inner+offset
                # Python arbitrary-precision integers; modulo is the specified
                # signed64 representation, without floating-point conversions.
                accumulator=(accumulator*words[index])&MASK
                result[index]=accumulator
    return result

def row(spec,words=None,before=None):
    geometry=spec["geometry"]
    if words is None:words=logical(geometry)
    if before is None:before=snapshot(geometry,words)
    result=dict(spec=spec,before=before,input_after=before,
        oracle="independent_exact_integer_modulo_2pow64_not_historical_Torch")
    axis=spec["dim"]["value"];extent=max(geometry["rank"],1)
    if not(-extent<=axis<extent):
        result.update(status="REJECTED",error_type="IndexError",
            message="Independent signed-axis domain predicate; not an observed Torch exception.")
    else:
        result.update(status="SUCCESS",output=snapshot(geometry,prefix_product(geometry,axis,words),True),
            same_tensor=False,same_storage=False)
    return result

def source_check(recipes):
    rows=recipes.rows()
    assert len(rows)==21422 and recipes.digest(rows)=="478214f1c42265269c755f244bfdd05690ce846808f9a666951a38f376ae3244"
    successes=sum(-max(x["geometry"]["rank"],1)<=x["dim"]["value"]<max(x["geometry"]["rank"],1)for x in rows)
    assert successes==14758 and len(rows)-successes==6664
    # Independent unbounded direct products validate the modular scan on fixed
    # scalar, strided, transposed, empty, and sign/overflow examples.
    checked=0
    for g in recipes.geometries():
        if g["numel"]>32:continue
        values=logical(g);shape=g["shape"];rank=len(shape)
        for d in recipes.dimensions(rank):
            axis=d["value"];extent=max(rank,1)
            if not(-extent<=axis<extent):continue
            got=prefix_product(g,axis,values)
            if rank==0:
                expected=values
            else:
                selected=axis%rank;inner=math.prod(shape[selected+1:]);width=shape[selected]
                expected=[0]*len(values)
                for lane in range(math.prod(shape[:selected])):
                    for offset in range(inner):
                        line=[values[(lane*width+k)*inner+offset]for k in range(width)]
                        for k in range(width):
                            expected[(lane*width+k)*inner+offset]=math.prod(line[:k+1])&MASK
            assert got==expected;checked+=1
    return dict(cases=21422,geometries=1666,success=14758,rejected=6664,
        direct_unbounded_prefix_cases=checked,historical_fixed_Torch_reference_missing=True,
        HIA_executed=False,native_executed=False,Torch_executed=False)
