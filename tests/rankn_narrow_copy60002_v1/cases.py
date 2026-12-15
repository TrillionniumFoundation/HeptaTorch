"""Frozen independent narrow_copy recipes, without Torch or application execution."""
import hashlib
import itertools
import json
import math

WIRE = 60002
DTYPES = {0: (4, "torch.float32"), 1: (1, "torch.bool"), 2: (8, "torch.int64"),
          4: (8, "torch.float64"), 5: (2, "torch.float16"), 6: (2, "torch.bfloat16")}
FIELDS = ("dtype", "shape", "strides", "offset", "numel", "width", "storage_bytes", "physical_hex",
          "logical_hex", "version", "is_view", "requires_grad", "is_leaf", "grad_fn", "has_grad", "device", "layout")
RELEASE_ORDERS = ("source_then_output", "output_then_source")

def digest(value):
    return hashlib.sha256(json.dumps(value, sort_keys=True, separators=(",", ":"), allow_nan=False).encode()).hexdigest()

def canonical(shape):
    out = [0] * len(shape); stride = 1
    for index in range(len(shape)-1, -1, -1):
        out[index] = stride; stride *= max(shape[index], 1)
    return out

def contiguous(shape, strides):
    if math.prod(shape) <= 1:
        return True
    stride = 1
    for size, actual in zip(reversed(shape), reversed(strides)):
        if size != 1:
            if actual != stride:
                return False
            stride *= size
    return True

def logical(row):
    raw = bytes.fromhex(row["physical_hex"]); width = DTYPES[row["dtype"]][0]
    result = bytearray()
    if math.prod(row["shape"]):
        for coords in itertools.product(*(range(n) for n in row["shape"])):
            at = (row["offset"] + sum(a*b for a,b in zip(coords,row["strides"]))) * width
            assert 0 <= at <= len(raw)-width
            result += raw[at:at+width]
    return result.hex()

def snapshot(row, version):
    width, name = DTYPES[row["dtype"]]
    return dict(dtype=name, shape=row["shape"], strides=row["strides"], offset=row["offset"],
        numel=math.prod(row["shape"]), width=width, storage_bytes=len(bytes.fromhex(row["physical_hex"])),
        physical_hex=row["physical_hex"], logical_hex=logical(row), version=version, is_view=False,
        requires_grad=False, is_leaf=True, grad_fn=None, has_grad=False, device="cpu", layout="torch.strided")

def expected_output(sample):
    row = sample["input"]; rank = len(row["shape"]); axis = sample["dim"] % rank
    start = sample["start"] if sample["start"] >= 0 else sample["start"] + row["shape"][axis]
    shape = row["shape"][:]; shape[axis] = sample["length"]
    raw = bytes.fromhex(row["physical_hex"]); width = DTYPES[row["dtype"]][0]; copied = bytearray()
    normalize_bool = row["dtype"] == 1 and not contiguous(row["shape"], row["strides"])
    if math.prod(shape):
        for coords in itertools.product(*(range(n) for n in shape)):
            original = list(coords); original[axis] += start
            at = (row["offset"] + sum(a*b for a,b in zip(original,row["strides"]))) * width
            value = raw[at:at+width]; assert len(value) == width
            copied += bytes([int(value[0] != 0)]) if normalize_bool else value
    return dict(dtype=row["dtype"], shape=shape, strides=canonical(shape), offset=0,
                storage_elements=math.prod(shape), physical_hex=copied.hex())

def zeroed(row):
    value = dict(row); raw = bytearray.fromhex(row["physical_hex"]); width = DTYPES[row["dtype"]][0]
    if math.prod(row["shape"]):
        for coords in itertools.product(*(range(n) for n in row["shape"])):
            at = (row["offset"] + sum(a*b for a,b in zip(coords,row["strides"]))) * width
            raw[at:at+width] = bytes(width)
    value["physical_hex"] = raw.hex(); return value

def cases():
    g = [
        ("rank1-contiguous-negative-start", [7], [1], 2, 0, -5, 3),
        ("rank2-contiguous-middle", [3,4], [4,1], 2, 1, 1, 2),
        ("rank2-gapped", [3,4], [9,2], 2, 0, 1, 2),
        ("rank3-transposed", [3,2,4], [1,12,3], 2, -1, -3, 2),
        ("rank4-broadcast", [2,1,3,4], [0,17,0,1], 2, 2, 1, 2),
        ("rank5-singletons", [2,1,3,1,4], [12,0,4,17,1], 2, 0, 0, 1),
        ("rank5-empty-output", [2,1,3,1,4], [12,0,4,17,1], 2, 2, 3, 0),
        ("rank8-empty-source", [2,1,0,1,1,1,1,4], [4,4,4,4,4,4,4,1], 19, 2, 0, 0),
    ]
    for rank in (16,64):
        shape=[3]+[1]*(rank-2)+[4]
        g.append((f"rank{rank}-nonempty",shape,canonical(shape),2,-rank,-2,1))
    shape=[3]+[1]*62+[0]
    g += [("rank64-empty",shape,canonical(shape),19,-1,0,0),
          ("rank3-full-copy",[3,2,4],[8,4,1],2,0,0,3)]
    result=[]
    for label,shape,strides,offset,dim,start,length in g:
        for dtype,(width,_) in DTYPES.items():
            extent = offset+1+sum((n-1)*s for n,s in zip(shape,strides)) if math.prod(shape) else 0
            raw=bytes((0,2,255,1,128,0,17,65,0,254,3,127)[i%12] for i in range(extent*width))
            row=dict(dtype=dtype,shape=shape,strides=strides,offset=offset,storage_elements=extent,physical_hex=raw.hex())
            result.append(dict(id=f"{label}-dtype{dtype}",input=row,dim=dim,start=start,length=length))
    assert len(result)==72 and len({r["id"] for r in result})==72
    return result

def refusals(sample):
    rank=len(sample["input"]["shape"]); size=sample["input"]["shape"][0]
    return [dict(name="positive-dim",dim=rank,start=0,length=0,status=7),
            dict(name="negative-dim",dim=-rank-1,start=0,length=0,status=2),
            dict(name="start-before-length",dim=0,start=size+1,length=-1,status=2),
            dict(name="negative-length",dim=0,start=0,length=-1,status=7),
            dict(name="overlong",dim=0,start=size,length=1,status=7)]
