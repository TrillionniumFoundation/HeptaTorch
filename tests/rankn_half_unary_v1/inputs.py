"""Two-byte input geometry, exact physical words and Cartesian address snapshots."""
import hashlib
import itertools
import json
import math

DTYPES = {5: (2, "torch.float16", 181), 6: (2, "torch.bfloat16", 182)}
SPECIAL = {
    5: (0x0000, 0x8000, 0x0001, 0x8001, 0x0003, 0x8003, 0x03ff, 0x83ff, 0x0400, 0x8400, 0x3800, 0xb800, 0x3c00, 0xbc00, 0x3c01, 0xbc01, 0x3bff, 0xbbff, 0x4000, 0xc000, 0x7bff, 0xfbff, 0x7c00, 0xfc00, 0x7e00, 0xfe00, 0x7e34, 0xfe34, 0x7c01, 0xfc01, 0x7dff, 0xfdff),
    6: (0x0000, 0x8000, 0x0001, 0x8001, 0x0003, 0x8003, 0x007f, 0x807f, 0x0080, 0x8080, 0x3f00, 0xbf00, 0x3f80, 0xbf80, 0x3f81, 0xbf81, 0x3f7f, 0xbf7f, 0x4000, 0xc000, 0x7f7f, 0xff7f, 0x7f80, 0xff80, 0x7fc0, 0xffc0, 0x7fd2, 0xffd2, 0x7f81, 0xff81, 0x7fbf, 0xffbf),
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


def cases():
    rows = []
    def add(name, recipe):
        rows.append(dict(id=("f16" if recipe["dtype"] == 5 else "bf16") + "-" + name, input=recipe))
    for dtype in DTYPES:
        for rank in range(65):
            shape = base_shape(rank)
            add(f"r{rank:02d}-c", operand(dtype, shape, phase=rank))
            if rank:
                add(f"r{rank:02d}-reverse", operand(dtype, shape, dense(shape, list(reversed(range(rank)))), rank + 7))
        for rank in (1, 2, 3, 4, 5, 8, 16, 32, 63, 64):
            shape = base_shape(rank)
            for suffix, strides in (("step2", [2 * x for x in contiguous(shape)]),
                                    ("overlap", [1] * rank), ("zero-stride", [0] * rank)):
                add(f"r{rank:02d}-{suffix}", operand(dtype, shape, strides, 9))
            for axis in sorted({0, rank // 2, rank - 1}):
                empty = list(shape)
                empty[axis] = 0
                add(f"r{rank:02d}-empty{axis}-c", operand(dtype, empty, phase=1))
                add(f"r{rank:02d}-empty{axis}-reverse", operand(dtype, empty, dense(empty, list(reversed(range(rank)))), 2))
        for number, shape in enumerate(([2, 3, 2, 4], [1, 3, 2, 4], [2, 1, 2, 4], [2, 3, 1, 4],
                                      [2, 3, 2, 1], [1, 1, 2, 4], [1, 3, 1, 4], [1, 1, 1, 1])):
            n, c, h, w = shape
            for suffix, strides in (("c", contiguous(shape)), ("cl", [c * h * w, 1, c * w, c])):
                add(f"channels{number}-{suffix}", operand(dtype, shape, strides, number))
        for number, word in enumerate(SPECIAL[dtype]):
            add(f"special-scalar{number:02d}", operand(dtype, [], words=(word,)))
        for count in (31, 32, 33, 63, 64, 65, 127, 128, 129):
            add(f"special-vector{count}", operand(dtype, [count], phase=count % 11))
        state, mask = 0x9e3779b97f4a7c15, (1 << (DTYPES[dtype][0] * 8)) - 1
        for batch in range(12):
            words = []
            for index in range(73):
                state = (state * 6364136223846793005 + 1442695040888963407) & ((1 << 64) - 1)
                words.append(state & mask)
            add(f"raw-vector{batch:02d}", operand(dtype, [65], phase=batch, words=words))
        for number, (shape, strides) in enumerate((([0, 1 << 62], [1, 1]),
                                                  ([1 << 61, 0, 3], [3, 3, 1]),
                                                  ([0, 3, 1 << 60], [1, 0, 3]))):
            add(f"huge-empty{number}", operand(dtype, shape, strides, 1))
    assert len(rows) == len({row["id"] for row in rows})
    assert {len(row["input"]["shape"]) for row in rows} == set(range(65))
    return rows
