"""Fixed raw IEEE fixtures. Expected numerical outputs come only from actual Torch."""
import hashlib
import itertools
import json
import math
import struct

ACTIONS = {1: "neg", 2: "abs", 3: "sign", 4: "trunc", 5: "floor", 6: "ceil"}
DTYPES = {0: (4, "torch.float32", 169), 4: (8, "torch.float64", 170)}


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
    if rank == 0:
        return []
    if rank == 1:
        return [17]
    return [2, *([1] * (rank - 2)), 5]


def special(dtype):
    width = DTYPES[dtype][0]
    fraction, exponent = (23, 8) if width == 4 else (52, 11)
    sign = 1 << (8 * width - 1)
    infinity = ((1 << exponent) - 1) << fraction
    quiet = 1 << (fraction - 1)
    finite = (infinity - 1, 1, 3, (1 << fraction) - 1, 1 << fraction)
    words = [0, sign, infinity, infinity | sign]
    for value in finite:
        words.extend((value, value | sign))
    for payload in (1, quiet - 1, quiet, quiet | 0x1234):
        words.extend((infinity | payload, sign | infinity | payload))
    for value in (0.25, -0.25, 0.5, -0.5, 1.25, -1.25, 1.5, -1.5, 2.75, -2.75):
        words.append(int.from_bytes(struct.pack("<f" if width == 4 else "<d", value), "little"))
    return words


def operand(dtype, shape, strides=None, phase=0, words=None):
    width = DTYPES[dtype][0]
    strides = contiguous(shape) if strides is None else list(strides)
    offset = 1 + phase % 3
    span = 1 + sum((size - 1) * step for size, step in zip(shape, strides)) if math.prod(shape) else 0
    elements = offset + span + 3
    pattern = special(dtype) if words is None else words
    raw = b"".join(pattern[(index + phase) % len(pattern)].to_bytes(width, "little") for index in range(elements))
    return dict(dtype=dtype, width=width, shape=list(shape), strides=strides, offset=offset,
                storage_elements=elements, physical_hex=raw.hex())


def snapshot(recipe):
    width, name, _ = DTYPES[recipe["dtype"]]
    raw = bytes.fromhex(recipe["physical_hex"])
    addresses = [recipe["offset"] + sum(i * stride for i, stride in zip(coordinate, recipe["strides"]))
                 for coordinate in itertools.product(*(range(size) for size in recipe["shape"]))]
    return dict(dtype=name, width=width, shape=list(recipe["shape"]), strides=list(recipe["strides"]),
                offset=recipe["offset"], numel=math.prod(recipe["shape"]), storage_bytes=len(raw),
                physical_hex=raw.hex(), logical_hex=b"".join(raw[width * at:width * (at + 1)] for at in addresses).hex(),
                version=0, is_view=False)


def cases():
    rows = []
    for dtype, (width, unused, opcode) in DTYPES.items():
        prefix = "f" + str(width * 8) + "-"
        def add(name, recipe):
            rows.append(dict(id=prefix + name, input=recipe))
        for rank in range(65):
            add(f"rank{rank:02d}", operand(dtype, base_shape(rank), phase=rank))
        for rank in (1, 2, 4, 5, 8, 16, 32, 64):
            shape = base_shape(rank)
            for name, strides in (("reverse", dense(shape, list(reversed(range(rank))))),
                                  ("step2", [2 * x for x in contiguous(shape)]),
                                  ("overlap", [1] * rank), ("zero", [0] * rank)):
                add(f"rank{rank:02d}-{name}", operand(dtype, shape, strides, phase=rank + 3))
            empty = list(shape)
            empty[rank // 2] = 0
            add(f"rank{rank:02d}-empty", operand(dtype, empty, phase=2))
            add(f"rank{rank:02d}-empty-reverse", operand(dtype, empty, dense(empty, list(reversed(range(rank)))), 3))
        for index, word in enumerate(special(dtype)):
            add(f"scalar{index:02d}", operand(dtype, [], words=(word,)))
        for length in (7, 8, 9, 15, 16, 17, 31, 32, 33, 65, 129):
            add(f"vector{length}", operand(dtype, [length], phase=length % 11))
        fraction, exponent = (23, 8) if width == 4 else (52, 11)
        sign = 1 << (8 * width - 1)
        exponent_words = [signed | (exp << fraction) | part
                          for exp in range(1 << exponent)
                          for signed in (0, sign)
                          for part in (0, 1, (1 << (fraction - 1)) - 1, (1 << fraction) - 1)]
        add("all-exponent-classes", operand(dtype, [len(exponent_words)], words=exponent_words))
        state = 0x9e3779b97f4a7c15
        for batch in range(4):
            words = []
            for unused_index in range(137):
                state = (state * 6364136223846793005 + 1442695040888963407) & ((1 << 64) - 1)
                words.append(state & ((1 << (8 * width)) - 1))
            add(f"raw{batch}", operand(dtype, [131], phase=batch, words=words))
    assert len(rows) == 322 and len({row["id"] for row in rows}) == len(rows)
    assert {len(row["input"]["shape"]) for row in rows} == set(range(65))
    return rows


def retained_views():
    rows = []
    for dtype in DTYPES:
        for rank in (0, 1, 4, 5, 16, 64):
            recipe = operand(dtype, base_shape(rank), phase=rank + 1)
            rows.append(dict(id=f"retained-f{DTYPES[dtype][0] * 8}-rank{rank:02d}", input=recipe,
                             transpose=[0, max(0, rank - 1)]))
    return rows
