"""Raw half-format recipes; native execution never imports this oracle."""
import hashlib
import itertools
import json
import math
import struct
from functools import lru_cache

DTYPES = {5: (2, "torch.float16", 177), 6: (2, "torch.bfloat16", 178)}
SPECIAL = {
    5: (0, 0x8000, 1, 0x8001, 3, 0x8003, 0x03ff, 0x83ff, 0x0400, 0x8400,
        0x3800, 0xb800, 0x3c00, 0xbc00, 0x3c01, 0xbc01, 0x3bff, 0xbbff,
        0x4000, 0xc000, 0x7bff, 0xfbff, 0x7c00, 0xfc00, 0x7e00, 0xfe00,
        0x7e34, 0xfe34, 0x7c01, 0xfc01, 0x7dff, 0xfdff),
    6: (0, 0x8000, 1, 0x8001, 3, 0x8003, 0x007f, 0x807f, 0x0080, 0x8080,
        0x3f00, 0xbf00, 0x3f80, 0xbf80, 0x3f81, 0xbf81, 0x3f7f, 0xbf7f,
        0x4000, 0xc000, 0x7f7f, 0xff7f, 0x7f80, 0xff80, 0x7fc0, 0xffc0,
        0x7fd2, 0xffd2, 0x7f81, 0xff81, 0x7fbf, 0xffbf),
}


def digest(value):
    return hashlib.sha256(json.dumps(value, sort_keys=True, separators=(",", ":")).encode()).hexdigest()


def contiguous(shape):
    result, step = [0] * len(shape), 1
    for axis in reversed(range(len(shape))):
        result[axis] = step
        step *= max(shape[axis], 1)
    return result


def dense(shape, order):
    result, step = [0] * len(shape), 1
    for axis in reversed(order):
        result[axis] = step
        step *= max(shape[axis], 1)
    return result


def base_shape(rank):
    if not rank:
        return []
    if rank == 1:
        return [5]
    result = [1] * rank
    result[0], result[-1] = 2, 3
    return result


def operand(dtype, shape, strides=None, phase=0, words=None):
    width = DTYPES[dtype][0]
    strides = contiguous(shape) if strides is None else list(strides)
    offset = 1 + phase % 3
    span = 1 + sum((size - 1) * step for size, step in zip(shape, strides)) if math.prod(shape) else 0
    elements = offset + span + 3
    pattern = SPECIAL[dtype] if words is None else words
    raw = b"".join(pattern[(index + phase) % len(pattern)].to_bytes(width, "little") for index in range(elements))
    return dict(dtype=dtype, width=width, shape=list(shape), strides=strides, offset=offset,
                storage_elements=elements, physical_hex=raw.hex())


def addresses(recipe):
    if 0 in recipe["shape"]:
        return []
    return [recipe["offset"] + sum(index * stride for index, stride in zip(coordinate, recipe["strides"]))
            for coordinate in itertools.product(*(range(size) for size in recipe["shape"]))]


def snapshot(recipe):
    width, dtype, _ = DTYPES[recipe["dtype"]]
    raw = bytes.fromhex(recipe["physical_hex"])
    return dict(dtype=dtype, width=width, shape=list(recipe["shape"]), strides=list(recipe["strides"]),
                offset=recipe["offset"], numel=math.prod(recipe["shape"]), storage_bytes=len(raw),
                physical_hex=raw.hex(), logical_hex=b"".join(raw[width * at:width * (at + 1)] for at in addresses(recipe)).hex(),
                version=0, is_view=False)


@lru_cache(maxsize=131072)
def decoded(dtype, word):
    if dtype == 5:
        return struct.unpack("<e", word.to_bytes(2, "little"))[0]
    assert dtype == 6
    return struct.unpack("<f", (word << 16).to_bytes(4, "little"))[0]


def vector(dtype, words, phase=0):
    words = tuple(words)
    row = operand(dtype, [len(words)], phase=phase)
    raw = bytearray.fromhex(row["physical_hex"])
    at = 2 * row["offset"]
    raw[at:at + 2 * len(words)] = b"".join(word.to_bytes(2, "little") for word in words)
    row["physical_hex"] = raw.hex()
    return row
