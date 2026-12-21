"""Fixed raw IEEE inputs with Cartesian address and bit-class unary predictions."""
import hashlib
import itertools
import json
import math

ACTIONS = {1: "neg", 2: "abs", 3: "sign"}
DTYPES = {0: (4, "torch.float32", 169), 4: (8, "torch.float64", 170)}
SPECIAL = {
    0: (0, 0x80000000, 1, 0x80000001, 3, 0x80000003, 0x007fffff, 0x807fffff,
        0x00800000, 0x80800000, 0x3f000000, 0xbf000000, 0x3f800000, 0xbf800000,
        0x3f800001, 0xbf800001, 0x3f7fffff, 0xbf7fffff, 0x40000000, 0xc0000000,
        0x7f7fffff, 0xff7fffff, 0x7f800000, 0xff800000, 0x7fc00000, 0xffc00000,
        0x7fc01234, 0xffc01234, 0x7f800001, 0xff800001, 0x7fbfffff, 0xffbfffff),
    4: (0, 0x8000000000000000, 1, 0x8000000000000001, 3, 0x8000000000000003,
        0x000fffffffffffff, 0x800fffffffffffff, 0x0010000000000000, 0x8010000000000000,
        0x3fe0000000000000, 0xbfe0000000000000, 0x3ff0000000000000, 0xbff0000000000000,
        0x3ff0000000000001, 0xbff0000000000001, 0x3fefffffffffffff, 0xbfefffffffffffff,
        0x4000000000000000, 0xc000000000000000, 0x7fefffffffffffff, 0xffefffffffffffff,
        0x7ff0000000000000, 0xfff0000000000000, 0x7ff8000000000000, 0xfff8000000000000,
        0x7ff8000000001234, 0xfff8000000001234, 0x7ff0000000000001, 0xfff0000000000001,
        0x7ff7ffffffffffff, 0xfff7ffffffffffff),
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


def unary(dtype, action, word):
    bits = 8 * DTYPES[dtype][0]
    sign = 1 << (bits - 1)
    magnitude = word % sign
    if action == 1:
        return (word + sign) % (2 * sign)
    if action == 2:
        return magnitude
    assert action == 3
    fraction_bits, exponent_bits = (23, 8) if bits == 32 else (52, 11)
    exponent, fraction = divmod(magnitude, 1 << fraction_bits)
    if magnitude == 0 or (exponent == (1 << exponent_bits) - 1 and fraction):
        return 0
    unit = ((1 << (exponent_bits - 1)) - 1) << fraction_bits
    return unit + (sign if word >= sign else 0)


def expected(recipe, action):
    width, name, _ = DTYPES[recipe["dtype"]]
    raw = bytes.fromhex(recipe["physical_hex"])
    words = [int.from_bytes(raw[width * at:width * (at + 1)], "little") for at in addresses(recipe)]
    return dict(dtype=name, width=width, shape=list(recipe["shape"]), numel=math.prod(recipe["shape"]),
                logical_hex=b"".join(unary(recipe["dtype"], action, word).to_bytes(width, "little") for word in words).hex())


def cases():
    rows = []
    def add(name, recipe):
        rows.append(dict(id=f"f{recipe['width'] * 8}-" + name, input=recipe,
                         expected={str(action): expected(recipe, action) for action in ACTIONS}))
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
