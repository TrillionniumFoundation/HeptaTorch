"""Deterministic physical cat/stack inputs; no native code is an oracle."""
import hashlib
import itertools
import json
import math
import struct

DTYPES = {0: "float32", 1: "bool", 2: "int64", 4: "float64", 5: "float16", 6: "bfloat16"}
WIDTHS = {0: 4, 1: 1, 2: 8, 4: 8, 5: 2, 6: 2}
MAX = (1 << 63) - 1
MASK = (1 << 64) - 1
WORDS = {
    0: (0, 0x80000000, 0x3f800000, 0xbf800000, 0x7f800000, 0xff800000,
        0x7fc00021, 0xffc00034, 0x7f800001, 1, 0x80000001, 0x7f7fffff),
    1: (0, 1, 2, 255, 128, 0, 1, 3),
    2: (0, 1, MAX, 1 << 63, MASK, (1 << 53) + 1, (1 << 60) + 3, MASK - (1 << 60)),
    4: (0, 1 << 63, 0x3ff0000000000000, 0xbff0000000000000,
        0x7ff0000000000000, 0xfff0000000000000, 0x7ff8000000000021,
        0xfff8000000000034, 0x7ff0000000000001, 1, 0x8000000000000001, 0x7fefffffffffffff),
    5: (0, 0x8000, 0x3c00, 0xbc00, 0x7c00, 0xfc00, 0x7e21, 0xfe34, 0x7c01, 1, 0x8001, 0x7bff),
    6: (0, 0x8000, 0x3f80, 0xbf80, 0x7f80, 0xff80, 0x7fc1, 0xffc3, 0x7f81, 1, 0x8001, 0x7f7f),
}


def digest(value):
    return hashlib.sha256(json.dumps(value, sort_keys=True, separators=(",", ":")).encode()).hexdigest()


def c_strides(shape):
    result, step = [0] * len(shape), 1
    for axis in reversed(range(len(shape))):
        result[axis] = step
        step *= max(1, shape[axis])
    return result


def source(dtype, shape, layout="dense", phase=0):
    shape = list(shape)
    strides, offset = c_strides(shape), 0
    if layout == "gapped":
        strides, offset = [3 * s for s in strides], 2
    elif layout == "permuted":
        order = list(range(len(shape)))
        if len(order) >= 2:
            order[0], order[-1] = order[-1], order[0]
        step = 1
        for axis in reversed(order):
            strides[axis] = step
            step *= max(1, shape[axis])
        offset = 1
    elif layout == "zero":
        if shape:
            strides[-1] = 0
        offset = 1
    elif layout == "overlap":
        strides, offset = [1] * len(shape), 2
    elif layout == "singleton-max-stride":
        assert all(n == 1 for n in shape)
        strides, offset = [MAX] * len(shape), 1
    else:
        assert layout == "dense"
    if math.prod(shape):
        count = offset + 1 + sum((n - 1) * s for n, s in zip(shape, strides))
    else:
        count, offset = 3, 7
    width, pool = WIDTHS[dtype], WORDS[dtype]
    raw = b"".join(pool[(i + phase) % len(pool)].to_bytes(width, "little") for i in range(count))
    return dict(dtype=dtype, width=width, shape=shape, strides=strides, offset=offset,
                storage_elements=count, physical_hex=raw.hex(), layout=layout)


def index(values, layout="dense", shape=None):
    values = list(values)
    if shape is None:
        shape = [] if layout == "scalar" else [len(values)]
    shape = list(shape)
    assert math.prod(shape) == len(values)
    strides, offset = c_strides(shape), 0
    if layout == "gapped":
        strides, offset = [s * 3 for s in strides], 2
    elif layout == "zero":
        assert not values or all(v == values[0] for v in values)
        strides, offset = [0] * len(shape), 1
    elif layout == "scalar":
        assert shape == [] and len(values) == 1
        offset = 1
    else:
        assert layout == "dense"
    count = offset + 1 + sum((n - 1) * s for n, s in zip(shape, strides)) if values else 2
    physical = [-(1 << 63)] * count
    for coordinates, value in zip(itertools.product(*(range(n) for n in shape)), values):
        physical[offset + sum(i * s for i, s in zip(coordinates, strides))] = value
    raw = b"".join((v & MASK).to_bytes(8, "little") for v in physical)
    return dict(dtype=2, width=8, shape=shape, strides=strides, offset=offset,
                storage_elements=count, physical_hex=raw.hex(), layout=layout)


def logical(row):
    raw, width = bytes.fromhex(row["physical_hex"]), row["width"]
    output = bytearray()
    for coords in itertools.product(*(range(size) for size in row["shape"])):
        start = width * (row["offset"] + sum(i * s for i, s in zip(coords, row["strides"])))
        assert 0 <= start <= len(raw) - width
        output.extend(raw[start:start + width])
    return bytes(output)


def snapshot(row):
    return dict(dtype="torch." + DTYPES[row["dtype"]], width=row["width"],
                shape=row["shape"], strides=row["strides"], offset=row["offset"],
                numel=math.prod(row["shape"]), storage_bytes=row["storage_elements"] * row["width"],
                physical_hex=row["physical_hex"], logical_hex=logical(row).hex())


def geometry(row):
    values = [row["dtype"], len(row["shape"]), row["offset"], row["storage_elements"],
              *row["shape"], *row["strides"]]
    return struct.pack("<" + "Q" * len(values), *values)


def channels_source(dtype, shape, gap=1, phase=0):
    assert len(shape) in (4, 5)
    row = source(dtype, shape, phase=phase)
    order = [1, *reversed(range(2, len(shape))), 0]
    step = gap
    for axis in order:
        row["strides"][axis] = step
        step *= max(1, shape[axis])
    row["offset"] = 1
    count = 2 + sum((n-1)*s for n,s in zip(shape,row["strides"]))
    row["storage_elements"] = count
    row["physical_hex"] = b"".join(WORDS[dtype][(i+phase)%len(WORDS[dtype])].to_bytes(WIDTHS[dtype],"little") for i in range(count)).hex()
    row["layout"] = "channels-last" if gap == 1 else "channels-last-gapped"
    return row


def cases():
    rows = []

    def add(name, tensors, action, dim, group):
        rows.append(dict(id=name, tensors=tensors, action=action, dim=dim, group=group))

    for dtype in DTYPES:
        for rank in range(65):
            shape = [1]*rank
            if rank: shape[-1] = 3
            if rank > 1: shape[0] = 2
            for action in (1,2):
                if action == 2 and rank == 64: continue
                axis = (rank//2) if rank else 0
                tensors = [source(dtype,shape,"dense",phase=i) for i in range(3)]
                add(f"d{dtype}-r{rank:02d}-a{action}-dense",tensors,action,axis,"rank")
        for rank in (0,1,2,3,4,5,8,16,32,63):
            shape = [1]*rank
            if rank: shape[-1] = 3
            if rank>1: shape[0] = 2
            for action in (1,2):
                for axis in sorted({0,max(0,rank-1),rank//2} | ({rank} if action==2 else set())):
                    for layout in ("gapped","permuted","zero","overlap"):
                        tensors=[source(dtype,shape,layout,phase=i) for i in range(2)]
                        dim=axis-(rank+(action==2)) if rank else axis
                        add(f"d{dtype}-r{rank}-a{action}-axis{axis}-{layout}",tensors,action,dim,"layout")
                for dim in (-max(rank,1)-2,rank+2,-(1<<63),MAX):
                    add(f"d{dtype}-r{rank}-a{action}-bad{dim}",[source(dtype,shape)],action,dim,"dimension-refusal")
        for shape in ([0],[2,0,3],[0,2],[1,1,0,3,1],[0]*64):
            for action in (1,2):
                if action==2 and len(shape)==64: continue
                for axis in sorted({0,len(shape)-1}):
                    add(f"d{dtype}-empty{shape}-a{action}-axis{axis}",[source(dtype,shape),source(dtype,shape,"gapped")],action,axis,"empty")
        for shape in ([2,3],[1]*8,[2,0,3]):
            for axis in range(len(shape)):
                add(f"d{dtype}-skip-empty-r{len(shape)}-axis{axis}",
                    [source(dtype,[0]),source(dtype,shape,"gapped"),source(dtype,[0]),source(dtype,shape)],1,axis,"empty-skip")
        add(f"d{dtype}-all-empty",[source(dtype,[0]) for _ in range(4)],1,-1,"empty-skip")
        for action in (1,2):
            add(f"d{dtype}-one-a{action}",[source(dtype,[3,4],"permuted")],action,1,"one-input")
            add(f"d{dtype}-unequal-a{action}",[source(dtype,[2,3]),source(dtype,[3,3]),source(dtype,[1,3],"gapped")],action,0,"unequal-extents")
            add(f"d{dtype}-shape-bad-a{action}",[source(dtype,[2,3]),source(dtype,[2,4])],action,0,"shape-refusal")
            add(f"d{dtype}-rank-bad-a{action}",[source(dtype,[2,3]),source(dtype,[6])],action,0,"rank-refusal")
            add(f"d{dtype}-no-input-a{action}",[],action,0,"empty-list-refusal")
        for shape in ([2,3,4,5],[2,3,2,3,4]):
            for action in (1,2):
                for axis in range(len(shape)+(action==2)):
                    for layout in ("all","mixed","gapped"):
                        tensors=[channels_source(dtype,shape,phase=1),
                                 source(dtype,shape) if layout=="mixed" else channels_source(dtype,shape,gap=2 if layout=="gapped" else 1,phase=3)]
                        add(f"d{dtype}-channels-r{len(shape)}-a{action}-axis{axis}-{layout}",tensors,action,axis,"channels-last")
    for length in (1,7,15,16,31,32,33,63,64,65,127,128,129,32767,32768,32769):
        for action in (1,2):
            axes=(0,) if length>129 else (0,1)
            for axis in axes:
                for layout in ("dense","gapped"):
                    add(f"bool-n{length}-a{action}-axis{axis}-{layout}",
                        [source(1,[2,length],layout),source(1,[2,length],layout,phase=2)],action,axis,"bool-boundary")
    return rows

