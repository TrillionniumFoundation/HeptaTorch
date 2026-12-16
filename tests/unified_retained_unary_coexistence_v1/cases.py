"""Eight new focused recipes; all numerical outputs are captured from actual Torch."""
import hashlib
import itertools
import json
import math
import struct


def canonical(value):
    return json.dumps(value, sort_keys=True, separators=(",", ":")).encode()


def digest(value):
    return hashlib.sha256(canonical(value)).hexdigest()


def recipe(shape, strides, words, offset=0):
    return dict(dtype=0, shape=shape, strides=strides, offset=offset, storage_elements=len(words),
                physical_hex=struct.pack("<" + "I"*len(words), *words).hex())


def contiguous(shape):
    stride, result = 1, []
    for size in reversed(shape):
        result.append(stride)
        stride *= max(size, 1)
    return list(reversed(result))


def cases():
    geometries = [
        ("rank5-contiguous", [2, 3, 1, 1, 1], [3, 1, 1, 1, 1],
         [0, 0x80000000, 0x3f800000, 0xc0000000, 0x7fc12345, 0x7f800000], 0),
        ("rank6-transposed", [3, 2, 1, 1, 1, 1], [1, 3, 1, 1, 1, 1],
         [0xff800000, 0, 0x40400000, 0x80000000, 0xc0a00000, 0x3f800000], 0),
        ("rank64-offset-holes", [2, 3] + [1]*62, [4, 1] + [1]*62,
         [0x7fcabcde, 0, 0x3f800000, 0x80000000, 0x7f800000, 0xc0000000, 0, 0x40400000, 0xff800000], 1),
        ("rank5-empty", [0, 3, 1, 1, 1], [3, 1, 1, 1, 1], [0], 0),
    ]
    rows = []
    for name, shape, strides, words, offset in geometries:
        count = math.prod(shape)
        seeds = [recipe(shape, contiguous(shape), values if count else [0]) for values in (
            [0x3f800000, 0x40000000, 0x40400000, 0x40800000, 0x40a00000, 0x40c00000],
            [0, 0xbf800000, 0x40000000, 0xc0400000, 0x40800000, 0xc0a00000])]
        for kind in ("view", "clone"):
            rows.append(dict(id=name + "-" + kind, kind=kind, leaf=recipe(shape, strides, words, offset),
                             view=dict(dtype=0, shape=shape, strides=strides, offset=offset, storage_elements=len(words)),
                             seeds=seeds, clone_mode=0, retain_graph=[True, False],
                             actions=["before-retain", "retained", "after-backward0", "after-backward1", "after-clear"]))
    if len(rows) != 8 or len({row["id"] for row in rows}) != 8:
        raise ValueError("complete focused eight-case population")
    return rows


def snapshot(row):
    """Literal factory addresses only; no operator result or gradient calculation."""
    raw = bytes.fromhex(row["physical_hex"])
    logical = bytearray()
    if math.prod(row["shape"]):
        for indices in itertools.product(*(range(size) for size in row["shape"])):
            at = 4 * (row["offset"] + sum(i*s for i, s in zip(indices, row["strides"])))
            if not 0 <= at <= len(raw)-4:
                raise ValueError("complete literal fixture storage address")
            logical.extend(raw[at:at+4])
    return dict(dtype="torch.float32", width=4, shape=row["shape"], strides=row["strides"], offset=row["offset"],
                numel=math.prod(row["shape"]), storage_bytes=len(raw), physical_hex=raw.hex(), logical_hex=logical.hex(),
                version=0, is_view=False)
