"""Fixed ordinary CPU fill_ recipes and independent Cartesian-address expectations."""
import hashlib
import itertools
import json
import math
import struct

DTYPES = {0: ("torch.float32", 4), 1: ("torch.bool", 1), 2: ("torch.int64", 8),
          4: ("torch.float64", 8), 5: ("torch.float16", 2), 6: ("torch.bfloat16", 2)}
WORDS = {
    0: [0x3f400000, 0x80000000, 0x40200000, 0xc0200000],
    1: [1, 0, 1, 0],
    2: [(1 << 64) - 7, 1 << 63, (1 << 63) - 1, 0],
    4: [0x3fe8000000000000, 1 << 63, 0x4004000000000000, 0xc004000000000000],
    5: [0x3a00, 0x8000, 0x4100, 0xc100],
    6: [0x3f40, 0x8000, 0x4020, 0xc020],
}


def digest(value):
    return hashlib.sha256(json.dumps(value, sort_keys=True, separators=(",", ":")).encode()).hexdigest()


def element(dtype, value):
    if dtype == 1:
        return bytes([int(value != 0)])
    if dtype == 6:
        return struct.pack("<f", value)[2:]
    return struct.pack({0: "<f", 2: "<q", 4: "<d", 5: "<e"}[dtype], value)


def addresses(recipe):
    return [recipe["offset"] + sum(i * step for i, step in zip(coordinates, recipe["strides"]))
            for coordinates in itertools.product(*(range(size) for size in recipe["shape"]))]


def snapshot(recipe, physical, version, *, view):
    dtype, width = recipe["dtype"], DTYPES[recipe["dtype"]][1]
    logical = b"".join(physical[at * width:(at + 1) * width] for at in addresses(recipe))
    return dict(dtype=DTYPES[dtype][0], shape=list(recipe["shape"]), strides=list(recipe["strides"]),
                numel=math.prod(recipe["shape"]), offset=recipe["offset"], width=width,
                storage_bytes=len(physical), physical_hex=physical.hex(), logical_hex=logical.hex(),
                version=version, is_view=view)


def filled(physical, recipe, word):
    width = DTYPES[recipe["dtype"]][1]
    scalar = word.to_bytes(width, "little")
    result = bytearray(physical)
    for address in addresses(recipe):
        result[address * width:(address + 1) * width] = scalar
    return bytes(result)


def cases():
    layouts = [([], []), ([5], [1]), ([5], [2]), ([5], [0]),
               ([2, 3], [3, 1]), ([2, 3], [1, 2]), ([2, 3], [1, 1]),
               ([2, 3], [0, 1]), ([2, 0, 3], [3, 3, 1]), ([2, 1, 3, 1], [9, 0, 2, 0])]
    for rank in (5, 8, 16, 32, 63, 64):
        layouts.extend([([1] * (rank - 2) + [2, 3], [0] * (rank - 2) + [3, 1]),
                        ([1] * (rank - 2) + [2, 3], [17] * (rank - 2) + [9, 2]),
                        ([1] * (rank - 3) + [2, 0, 3], [1] * (rank - 3) + [3, 3, 1])])
    rows = []
    for dtype in DTYPES:
        for number, (shape, strides) in enumerate(layouts):
            offset = 1 + number % 3
            span = 0 if math.prod(shape) == 0 else 1 + sum((size - 1) * step for size, step in zip(shape, strides))
            size = offset + span + 4
            physical = b"".join(element(dtype, i % 7 - 3) for i in range(size))
            root = dict(id=f"fill-{dtype}-{number:02d}", dtype=dtype, shape=shape, strides=strides,
                        offset=offset, storage_elements=size, physical_hex=physical.hex())
            a = dict(root, shape=list(shape), strides=list(strides))
            if shape:
                dim = max(range(len(shape)), key=lambda i: shape[i])
                start = int(shape[dim] >= 2)
                a["shape"][dim] -= start
                a["offset"] += start * strides[dim]
                operation_a = dict(opcode=160, action=2, dims=[dim, start, a["shape"][dim]])
            else:
                a.update(shape=[1], strides=[1])
                operation_a = dict(opcode=161, action=1, dims=[0])
            b = dict(a, shape=list(a["shape"]), strides=list(a["strides"]))
            for field in ("shape", "strides"):
                b[field][0], b[field][-1] = b[field][-1], b[field][0]
            operation_b = dict(opcode=159, action=1, dims=[0, len(b["shape"]) - 1])
            stages = [dict(name="initial", tensors={"root": snapshot(root, physical, 0, view=False)})]
            for index, target in enumerate((root, a, b, b)):
                physical = filled(physical, target, WORDS[dtype][index])
                visible = [("root", root), ("a", a), ("b", b)] if index == 1 else [("b", b)] if index >= 2 else [("root", root)]
                stages.append(dict(name=f"fill-{index + 1}", tensors={name: snapshot(recipe, physical, index + 1, view=name != "root") for name, recipe in visible}))
            views = {name: snapshot(recipe, bytes.fromhex(stages[1]["tensors"]["root"]["physical_hex"]), 1, view=True)
                     for name, recipe in (("a", a), ("b", b))}
            rows.append(dict(input=root, scalar_words=WORDS[dtype], operation_a=operation_a,
                             operation_b=operation_b, view_snapshots=views, stages=stages))
    assert len(rows) == 168 and len({row["input"]["id"] for row in rows}) == 168
    assert max(max(addresses(row["input"]), default=0) for row in rows) < 64
    return rows
