"""Raw input recipes for actual rank-N argmin/argmax comparisons."""
import hashlib
import itertools
import json
import math
import struct

DTYPES = {0: (4, "torch.float32"), 2: (8, "torch.int64"), 4: (8, "torch.float64"),
          5: (2, "torch.float16"), 6: (2, "torch.bfloat16"), 1: (1, "torch.bool")}
ACTIONS = {1: "argmin", 2: "argmax"}


def digest(value):
    return hashlib.sha256(json.dumps(value, sort_keys=True, separators=(",", ":")).encode()).hexdigest()


def contiguous(shape):
    result, step = [0] * len(shape), 1
    for axis in reversed(range(len(shape))):
        result[axis] = step
        step *= max(shape[axis], 1)
    return result


def dense(shape):
    result, step = [], 1
    for size in shape:
        result.append(step)
        step *= max(size, 1)
    return result


def number(dtype, value):
    if dtype == 2:
        return int(value) & ((1 << 64) - 1)
    if dtype == 1:
        return int(bool(value))
    if dtype == 6:
        return int.from_bytes(struct.pack("<f", value), "little") >> 16
    return int.from_bytes(struct.pack({0: "<f", 4: "<d", 5: "<e"}[dtype], value), "little")


def special(dtype):
    if dtype == 2:
        return [0, 1, (1 << 64) - 1, 1 << 63, (1 << 63) - 1, 3, (1 << 64) - 3]
    if dtype == 1:
        return [0, 1, 2, 128, 255]
    width = DTYPES[dtype][0]
    fraction, exponent = {0: (23, 8), 4: (52, 11), 5: (10, 5), 6: (7, 8)}[dtype]
    sign = 1 << (width * 8 - 1)
    inf = ((1 << exponent) - 1) << fraction
    quiet = 1 << (fraction - 1)
    return [0, sign, 1, sign | 1, inf - 1, sign | (inf - 1), inf, sign | inf,
            inf | 1, sign | inf | 1, inf | quiet, sign | inf | quiet,
            inf | quiet | 3, sign | inf | quiet | 3]


def base_shape(rank):
    if rank == 0:
        return []
    if rank == 1:
        return [17]
    if rank == 2:
        return [3, 5]
    shape = [1] * rank
    shape[0], shape[rank // 2], shape[-1] = 2, 3, 2
    return shape


def operand(dtype, shape, strides=None, pattern=None, phase=0):
    width = DTYPES[dtype][0]
    strides = contiguous(shape) if strides is None else list(strides)
    offset = 1 + phase % 3
    span = 1 + sum((size - 1) * step for size, step in zip(shape, strides)) if math.prod(shape) else 0
    elements = offset + span + 3
    pattern = [number(dtype, x) for x in (3, -2, 0, 3, -2, 1, -1)] if pattern is None else pattern
    raw = b"".join(pattern[(index - offset + phase) % len(pattern)].to_bytes(width, "little")
                    for index in range(elements))
    return dict(dtype=dtype, width=width, shape=list(shape), strides=strides, offset=offset,
                storage_elements=elements, physical_hex=raw.hex())


def snapshot(recipe):
    width, name = DTYPES[recipe["dtype"]]
    raw = bytes.fromhex(recipe["physical_hex"])
    addresses = [recipe["offset"] + sum(i * step for i, step in zip(point, recipe["strides"]))
                 for point in itertools.product(*(range(size) for size in recipe["shape"]))]
    return dict(dtype=name, width=width, shape=list(recipe["shape"]), strides=list(recipe["strides"]),
                offset=recipe["offset"], numel=math.prod(recipe["shape"]), storage_bytes=len(raw),
                physical_hex=raw.hex(), logical_hex=b"".join(raw[width * at:width * (at + 1)] for at in addresses).hex(),
                version=0, is_view=False)


def queries(rank, axes=None):
    selections = [(0, 0, 0), (0, 0, 1)]
    selections += [(1, 0, 0), (1, -1, 1)] if axes is None else [(1, axis, keep) for axis in axes for keep in (0, 1)]
    if axes is None and rank > 2:
        selections.append((1, rank // 2, 0))
    return [dict(action=action, mode=mode, dim=dim, keep=keep)
            for mode, dim, keep in dict.fromkeys(selections) for action in ACTIONS]


def cases():
    rows = []
    def add(name, recipe, selected=None, **options):
        rows.append(dict(id=name, input=recipe, queries=queries(len(recipe["shape"])) if selected is None else selected, **options))
    for dtype in (0, 2, 4, 5, 6):
        prefix = "dtype" + str(dtype) + "-"
        for rank in range(65):
            add(prefix + f"rank{rank:02d}", operand(dtype, base_shape(rank), phase=rank))
        for rank in (1, 2, 4, 5, 16, 64):
            shape = base_shape(rank)
            for name, strides in (("permuted", dense(shape)), ("gapped", [step * 2 for step in contiguous(shape)]),
                                  ("overlap", [1] * rank), ("broadcast", [0] * rank)):
                add(prefix + f"rank{rank:02d}-{name}", operand(dtype, shape, strides, phase=rank + 2))
        empty_shapes = [[0], [0, 3], [2, 0, 3], [2, 3, 0], [2, *([1] * 30), 0, *([1] * 31), 3]]
        for index, shape in enumerate(empty_shapes):
            axes = list(dict.fromkeys((0, len(shape) // 2, len(shape) - 1, -1, *[i for i, size in enumerate(shape) if size == 0])))
            add(prefix + f"empty{index}", operand(dtype, shape), queries(len(shape), axes))
        special_words = special(dtype)
        for index, word in enumerate(special_words):
            add(prefix + f"scalar{index:02d}", operand(dtype, [], pattern=[word]))
        for length in (7, 8, 9, 15, 16, 17, 31, 32, 33, 65, 129):
            pattern = [number(dtype, (index % 5) - 2) for index in range(length)]
            add(prefix + f"ties{length}", operand(dtype, [length], pattern=pattern))
            if dtype != 2:
                for place in (0, length // 2, length - 1):
                    data = list(pattern)
                    data[place] = special_words[8]
                    if place + 2 < length:
                        data[place + 2] = special_words[11]
                    add(prefix + f"nan{length}-at{place}", operand(dtype, [length], pattern=data))
        if dtype != 2:
            for label, data in (("zeros", special_words[:2]), ("negative-zero-first", special_words[1::-1]),
                                ("finite-specials", special_words[:8]), ("nan-payloads", special_words[8:])):
                add(prefix + label, operand(dtype, [len(data)], pattern=data))
            fraction, exponent = {0: (23, 8), 4: (52, 11), 5: (10, 5), 6: (7, 8)}[dtype]
            sign = 1 << (8 * DTYPES[dtype][0] - 1)
            data = [signed | (exp << fraction) | part for exp in range(1 << exponent)
                    for signed in (0, sign) for part in (0, 1, (1 << (fraction - 1)) - 1, (1 << fraction) - 1)]
            add(prefix + "all-exponents", operand(dtype, [len(data)], pattern=data))
        else:
            add(prefix + "integer-extremes", operand(dtype, [14], pattern=special_words + list(reversed(special_words))))
        for rank in (4, 5, 64):
            add(prefix + f"retained-rank{rank}", operand(dtype, base_shape(rank), phase=rank), transpose=[0, rank - 1])
        rank = 3
        bad_axes = [rank, -rank - 1, -(1 << 63), (1 << 63) - 1]
        add(prefix + "invalid-axes", operand(dtype, [2, 3, 4]), queries(rank, bad_axes)[4:])
    for shape in ([], [2, 3]):
        add("bool-refusal-rank" + str(len(shape)), operand(1, shape, pattern=[0, 2, 255]))
    for rank in (0, 5, 64):
        add(f"requires-grad-f32-rank{rank}", operand(0, base_shape(rank), phase=rank), requires_grad=True)
    assert len(rows) == len({row["id"] for row in rows})
    return rows
