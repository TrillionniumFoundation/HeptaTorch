"""Finite binary64 tensor inputs and independent exact dyadic value predictions."""
import hashlib
import itertools
import json
import math
import importlib.util
from pathlib import Path

_spec = importlib.util.spec_from_file_location("rankn_f64_exact_oracle", Path(__file__).with_name("oracle.py"))
oracle = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(oracle)

ACTIONS = {1: "add", 2: "sub", 3: "mul"}
PATTERN = (
    0x0000000000000000, 0x8000000000000000,
    0x3FF0000000000000, 0xBFF0000000000000,
    0x3FE0000000000000, 0xBFE0000000000000,
    0x4000000000000000, 0xC000000000000000,
    0x0000000000000001, 0x8000000000000001,
    0x000FFFFFFFFFFFFF, 0x800FFFFFFFFFFFFF,
    0x0010000000000000, 0x8010000000000000,
    0x7FEFFFFFFFFFFFFF, 0xFFEFFFFFFFFFFFFF,
    0x3FF0000000000001, 0xBFF0000000000001,
    0x3FEFFFFFFFFFFFFF, 0xBFEFFFFFFFFFFFFF,
    0x3CA0000000000000, 0xBCA0000000000000,
    0x5F30000000000000, 0xDF30000000000000,
    0x20B0000000000000, 0xA0B0000000000000,
    0x0000000000000003, 0x8000000000000003,
    0x3FD5555555555555, 0xBFD5555555555555,
    0x4330000000000001, 0xC330000000000001,
)


def digest(value):
    return hashlib.sha256(json.dumps(value, sort_keys=True, separators=(",", ":")).encode()).hexdigest()


def contiguous(shape):
    result, stride = [0] * len(shape), 1
    for axis in reversed(range(len(shape))):
        result[axis] = stride
        stride *= max(shape[axis], 1)
    return result


def dense(shape, order):
    result, stride = [0] * len(shape), 1
    for axis in reversed(order):
        result[axis] = stride
        stride *= max(shape[axis], 1)
    return result


def base_shape(rank):
    if rank == 0:
        return []
    if rank == 1:
        return [5]
    result = [1] * rank
    result[0], result[-1] = 2, 3
    return result


def operand(shape, strides=None, phase=0):
    strides = list(contiguous(shape) if strides is None else strides)
    offset = 1 + phase % 3
    span = 1 + sum((size - 1) * step for size, step in zip(shape, strides)) if math.prod(shape) else 0
    elements = offset + span + 3
    raw = b"".join(PATTERN[(index + phase) % len(PATTERN)].to_bytes(8, "little") for index in range(elements))
    return dict(dtype=4, width=8, shape=list(shape), strides=strides, offset=offset,
                storage_elements=elements, physical_hex=raw.hex())


def addresses(recipe):
    return [recipe["offset"] + sum(index * stride for index, stride in zip(coordinates, recipe["strides"]))
            for coordinates in itertools.product(*(range(size) for size in recipe["shape"]))]


def snapshot(recipe):
    raw = bytes.fromhex(recipe["physical_hex"])
    return dict(dtype="torch.float64", width=8, shape=list(recipe["shape"]), strides=list(recipe["strides"]),
                offset=recipe["offset"], numel=math.prod(recipe["shape"]), storage_bytes=len(raw),
                physical_hex=raw.hex(), logical_hex=b"".join(raw[8 * index:8 * index + 8] for index in addresses(recipe)).hex(),
                version=0, is_view=False)


def broadcast(left, right):
    rank = max(len(left), len(right))
    a, b = [1] * (rank - len(left)) + left, [1] * (rank - len(right)) + right
    result = []
    for x, y in zip(a, b):
        if x == y:
            result.append(x)
        elif x == 1:
            result.append(y)
        elif y == 1:
            result.append(x)
        else:
            raise ValueError("ordinary fixture requires broadcast-compatible shapes")
    return result


def expected(sample, action):
    left, right = sample["left"], sample["right"]
    shape = broadcast(left["shape"], right["shape"])
    raw_left, raw_right = bytes.fromhex(left["physical_hex"]), bytes.fromhex(right["physical_hex"])

    def word(recipe, raw, coordinates):
        shift = len(shape) - len(recipe["shape"])
        at = recipe["offset"] + sum((0 if size == 1 else coordinates[axis + shift]) * stride
                                    for axis, (size, stride) in enumerate(zip(recipe["shape"], recipe["strides"])))
        return int.from_bytes(raw[at * 8:at * 8 + 8], "little")

    words = []
    for coordinates in itertools.product(*(range(size) for size in shape)):
        a, b = word(left, raw_left, coordinates), word(right, raw_right, coordinates)
        words.append(oracle.binary(action, a, b).to_bytes(8, "little"))
    return dict(dtype="torch.float64", width=8, shape=shape, numel=math.prod(shape),
                logical_hex=b"".join(words).hex())


def cases():
    rows = []

    def add(name, left, right, *, same_handle=False):
        if same_handle:
            assert left == right
        row = dict(id=name, left=left, right=right, same_handle=same_handle,
                   rank=max(len(left["shape"]), len(right["shape"])))
        row["expected"] = {str(action): expected(row, action) for action in ACTIONS}
        rows.append(row)

    for rank in range(65):
        shape = base_shape(rank)
        a = operand(shape, phase=rank % 12)
        add(f"r{rank:02d}-contiguous", a, operand(shape, phase=(rank + 3) % 12))
        add(f"r{rank:02d}-scalar-right", a, operand([], phase=(rank + 5) % 12))
        add(f"r{rank:02d}-scalar-left", operand([], phase=(rank + 7) % 12), a)
        add(f"r{rank:02d}-same-handle", a, dict(a), same_handle=True)
        if rank:
            reverse = dense(shape, list(reversed(range(rank))))
            add(f"r{rank:02d}-dense-reverse", operand(shape, reverse, 2), operand(shape, phase=4))
            expanded = list(shape)
            expanded[0] = 1
            add(f"r{rank:02d}-broadcast-axis", operand(shape, phase=1), operand(expanded, phase=5))
    for rank in (1, 2, 3, 4, 5, 8, 16, 32, 63, 64):
        shape = base_shape(rank)
        for suffix, strides in (("step2", [2 * step for step in contiguous(shape)]),
                                ("overlap", [1] * rank), ("zero-stride", [0] * rank)):
            add(f"r{rank:02d}-{suffix}", operand(shape, strides, 2), operand(shape, phase=8))
        for axis in sorted({0, rank // 2, rank - 1}):
            empty, other = list(shape), list(shape)
            empty[axis], other[axis] = 0, 1
            add(f"r{rank:02d}-empty{axis}-left", operand(empty, phase=1), operand(other, phase=5))
            add(f"r{rank:02d}-empty{axis}-right", operand(other, phase=6), operand(empty, phase=2))
    for number, shape in enumerate(([2, 3, 2, 4], [1, 3, 2, 4], [2, 1, 2, 4], [2, 3, 1, 4],
                                  [2, 3, 2, 1], [1, 1, 2, 4], [1, 3, 1, 4], [1, 1, 1, 1])):
        n, c, h, w = shape
        layouts = {"c": contiguous(shape), "cl": [c * h * w, 1, c * w, c]}
        for left, right in (("c", "cl"), ("cl", "c"), ("cl", "cl")):
            add(f"channels-{number}-{left}-{right}", operand(shape, layouts[left], 2), operand(shape, layouts[right], 7))
    # Every ordered pair of the 32 finite IEEE boundary patterns is executed
    # in one of sixteen 64-element vectors. This covers ties, cancellation,
    # normal/subnormal transition, signed underflow and overflow without
    # making claims about Torch's exceptional NaN payload propagation.
    pairs = list(itertools.product(PATTERN, repeat=2))
    for batch in range(16):
        left, right = operand([64], phase=1), operand([64], phase=2)
        for side, recipe in enumerate((left, right)):
            raw = bytearray.fromhex(recipe["physical_hex"])
            for index, pair in enumerate(pairs[64 * batch:64 * (batch + 1)]):
                at = 8 * (recipe["offset"] + index)
                raw[at:at + 8] = pair[side].to_bytes(8, "little")
            recipe["physical_hex"] = raw.hex()
        add(f"finite-ieee-pairs-{batch:02d}", left, right)
    assert len(rows) == 512
    assert len(rows) == len({row["id"] for row in rows})
    assert {row["rank"] for row in rows} == set(range(65))
    assert all(max(addresses(recipe), default=0) < recipe["storage_elements"] <= 160
               for row in rows for recipe in (row["left"], row["right"]))
    return rows
