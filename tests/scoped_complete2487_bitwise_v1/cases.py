"""Protocol-158 inputs: unchanged 149 recipes plus explicit layout cases."""
import hashlib
import importlib.util
import math
from pathlib import Path

BASE = Path(__file__).with_name("base_cases.py")
assert hashlib.sha256(BASE.read_bytes()).hexdigest() == "7d9569795528ffde7e83c814f98a81646dac258742497252bd388a26a481776a"
spec = importlib.util.spec_from_file_location("fixed_original_149_inputs", BASE)
base = importlib.util.module_from_spec(spec)
spec.loader.exec_module(base)
ACTIONS = {1: "bitwise_and", 2: "bitwise_or", 3: "bitwise_xor"}
MAX, MIN, MASK = base.MAX, base.MIN, base.MASK
GEOMETRY_MAX = base.GEOMETRY_MAX
digest, c_strides, geometry = base.digest, base.c_strides, base.geometry
base_shape, operand = base.base_shape, base.operand


def strided(shape, strides, phase=0, physical=None):
    count = math.prod(shape)
    offset = 1 if count else 5
    elements = offset+1+sum((n-1)*s for n, s in zip(shape, strides)) if count else 2
    if physical is None:
        pool = base.PATTERNS["wrap"]
        raw = b"".join((pool[(i+phase) % len(pool)] & ((1 << 32)-1)).to_bytes(4, "little") for i in range(elements))
    else:
        raw = bytes.fromhex(physical)
        assert len(raw) == elements*4
    return dict(dtype=7, width=4, shape=list(shape), strides=list(strides), offset=offset,
                storage_elements=elements, physical_hex=raw.hex(), layout="explicit-strides")


def dense_strides(shape, order):
    strides, current = [0]*len(shape), 1
    for axis in reversed(order):
        strides[axis] = current
        current *= max(shape[axis], 1)
    return strides


def pair(name, left, right, relation="independent", mode="extra-layout"):
    return dict(id="extra-"+name, rank=max(len(left["shape"]), len(right["shape"])), mode=mode,
                pattern="wrap", relation=relation, left=left, right=right)


def extras():
    rows = []
    shapes = [(2,3,2,4), (1,3,2,4), (2,1,2,4), (2,3,1,4), (2,3,2,1), (1,1,2,4),
              (1,3,1,4), (1,3,2,1), (2,1,1,4), (2,1,2,1), (2,3,1,1), (1,1,1,1)]
    for index, shape in enumerate(shapes):
        n, c, h, w = shape
        layouts = {"cl": [c*h*w, 1, c*w, c], "c": c_strides(shape)}
        for a, b in (("cl","cl"), ("cl","c"), ("c","cl"), ("c","c")):
            rows.append(pair(f"channels-{index:02d}-{a}-{b}", strided(shape, layouts[a]), strided(shape, layouts[b], 3)))
    for rank in (2,3,4,5,8,16,32,64):
        shape = base_shape(rank)
        normal, reverse = list(range(rank)), list(reversed(range(rank)))
        rotate = normal[1:]+normal[:1]
        for index, (a,b) in enumerate(((reverse,normal), (normal,reverse), (rotate,reverse))):
            rows.append(pair(f"dense-conflict-r{rank:02d}-{index}", strided(shape, dense_strides(shape,a)),
                             strided(shape, dense_strides(shape,b),3)))
    huge = (GEOMETRY_MAX, 1 << 60, (1 << 61)-1, 1 << 61, (1 << 62)+1, GEOMETRY_MAX-7)
    for rank in (4,8,64):
        shape = [1]*rank
        shape[0], shape[-2] = 2, 3
        for index, value in enumerate(huge):
            a, b = [value]*rank, [huge[(index+1) % len(huge)]]*rank
            a[0], a[-2], b[0], b[-2] = 1, 2, 3, 1
            left, right = strided(shape,a), strided(shape,b,3)
            rows.append(pair(f"huge-r{rank:02d}-{index}-conflict",left,right))
            rows.append(pair(f"huge-r{rank:02d}-{index}-scalar",left,strided([],[],3)))
            alias = strided(shape,b,physical=left["physical_hex"])
            rows.append(pair(f"huge-r{rank:02d}-{index}-alias",left,alias,"shared-storage"))
    for rank in (2,4,5,8,64):
        for axis in sorted({0,rank//2,rank-1}):
            empty, other = base_shape(rank), base_shape(rank)
            empty[axis], other[axis] = 0, 1
            a = dense_strides(empty,list(reversed(range(rank))))
            b = [s*2 for s in c_strides(other)]
            for i, size in enumerate(empty):
                if size == 1:
                    a[i] = GEOMETRY_MAX
            left, right = strided(empty,a), strided(other,b,3)
            rows += [pair(f"empty-r{rank:02d}-a{axis}-left",left,right), pair(f"empty-r{rank:02d}-a{axis}-right",right,left)]
    shape, cl = [2,2,2,2], [8,1,4,2]
    left = strided(shape,cl)
    rows += [pair("channels-same-handle",left,dict(left),"same-handle"),
             pair("channels-shared-identical",left,dict(left),"shared-storage"),
             pair("channels-shared-swapped",left,strided(shape,[8,4,1,2],physical=left["physical_hex"]),"shared-storage")]
    left = strided([2,1,3,4],[12,GEOMETRY_MAX,4,1])
    rows.append(pair("channels-singleton-ambiguity",left,dict(left),"shared-storage"))
    assert len(rows) == 158 and len({r["id"] for r in rows}) == len(rows)
    return rows


def cases():
    rows = base.cases()+extras()
    assert len(rows) == 2559 and len({r["id"] for r in rows}) == len(rows)
    return rows
