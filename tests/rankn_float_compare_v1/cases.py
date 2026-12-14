"""Raw IEEE recipes and an independent host-float comparison oracle."""
import hashlib
import importlib.util
import itertools
import json
import math
from pathlib import Path
import struct

HERE = Path(__file__).resolve().parent
BASE_PATH = HERE.parent / "rankn_float_unary_v1/cases.py"
BASE_SHA256 = "4507ab75a91bab8e7e9917c1e3a3c2e8fb9a38b5eee9d060814c8647310f0656"
spec = importlib.util.spec_from_file_location("comparison_raw_ieee_inputs", BASE_PATH)
base = importlib.util.module_from_spec(spec)
spec.loader.exec_module(base)
ACTIONS = {1: "eq", 2: "ne", 3: "lt", 4: "le", 5: "gt", 6: "ge"}
OPCODES = {0: 171, 4: 172}


def digest(value):
    return hashlib.sha256(json.dumps(value, sort_keys=True, separators=(",", ":")).encode()).hexdigest()


def broadcast(left, right):
    rank = max(len(left), len(right))
    answer = []
    for a, b in zip([1] * (rank - len(left)) + list(left), [1] * (rank - len(right)) + list(right)):
        if a == b:
            answer.append(a)
        elif a == 1:
            answer.append(b)
        elif b == 1:
            answer.append(a)
        else:
            raise ValueError("incompatible shape")
    return answer


def compare(action, left, right):
    return {1: lambda: left == right, 2: lambda: left != right,
            3: lambda: left < right, 4: lambda: left <= right,
            5: lambda: left > right, 6: lambda: left >= right}[action]()


def expected(sample, action):
    left, right = sample["left"], sample["right"]
    shape = broadcast(left["shape"], right["shape"])

    def value(recipe, coordinate):
        shift = len(shape) - len(recipe["shape"])
        at = recipe["offset"] + sum((0 if size == 1 else coordinate[axis + shift]) * step
            for axis, (size, step) in enumerate(zip(recipe["shape"], recipe["strides"])))
        width = recipe["width"]
        raw = bytes.fromhex(recipe["physical_hex"])[at * width:(at + 1) * width]
        return struct.unpack("<f" if width == 4 else "<d", raw)[0]

    data = bytes(int(compare(action, value(left, c), value(right, c)))
                 for c in itertools.product(*(range(n) for n in shape)))
    return dict(dtype="torch.bool", shape=shape, numel=math.prod(shape), width=1, logical_hex=data.hex())


def cases():
    assert hashlib.sha256(BASE_PATH.read_bytes()).hexdigest() == BASE_SHA256
    rows = []

    def add(label, left, right, same_handle=False):
        assert left["dtype"] == right["dtype"]
        assert not same_handle or left == right
        row = dict(id=label, dtype=left["dtype"], left=left, right=right, same_handle=same_handle)
        row["expected"] = {str(action): expected(row, action) for action in ACTIONS}
        rows.append(row)

    for dtype in (0, 4):
        prefix = "f32" if dtype == 0 else "f64"
        for rank in range(65):
            shape = base.base_shape(rank)
            left = base.operand(dtype, shape, phase=rank % 32)
            add(f"{prefix}-r{rank:02d}-dense", left, base.operand(dtype, shape, phase=(rank + 9) % 32))
            add(f"{prefix}-r{rank:02d}-scalar-right", left, base.operand(dtype, [], phase=(rank + 13) % 32))
            add(f"{prefix}-r{rank:02d}-scalar-left", base.operand(dtype, [], phase=(rank + 23) % 32), left)
            add(f"{prefix}-r{rank:02d}-same-handle", left, dict(left), True)
            if rank:
                shape_right = list(shape)
                shape_right[0] = 1
                add(f"{prefix}-r{rank:02d}-broadcast", left, base.operand(dtype, shape_right, phase=31 - rank % 32))
        for rank in (1, 2, 3, 4, 5, 8, 16, 32, 63, 64):
            shape = base.base_shape(rank)
            layouts = {"reverse": base.dense(shape, list(reversed(range(rank)))),
                       "step2": [2 * n for n in base.contiguous(shape)],
                       "overlap": [1] * rank, "zero": [0] * rank}
            for name, strides in layouts.items():
                add(f"{prefix}-r{rank:02d}-{name}", base.operand(dtype, shape, strides, 27),
                    base.operand(dtype, shape, phase=23))
            for axis in sorted({0, rank // 2, rank - 1}):
                empty, expanded = list(shape), list(shape)
                empty[axis], expanded[axis] = 0, 1
                add(f"{prefix}-r{rank:02d}-empty{axis}-left", base.operand(dtype, empty, phase=1),
                    base.operand(dtype, expanded, phase=3))
                add(f"{prefix}-r{rank:02d}-empty{axis}-right", base.operand(dtype, expanded, phase=2),
                    base.operand(dtype, empty, phase=4))
        for index, shape in enumerate(([2, 3, 2, 4], [1, 3, 2, 4], [2, 1, 2, 4], [2, 3, 1, 4],
                                       [2, 3, 2, 1], [1, 1, 2, 4], [1, 3, 1, 4], [1, 1, 1, 1])):
            n, c, h, w = shape
            layouts = {"c": base.contiguous(shape), "cl": [c * h * w, 1, c * w, c]}
            for a, b in (("c", "cl"), ("cl", "c"), ("cl", "cl")):
                add(f"{prefix}-channels-{index}-{a}-{b}", base.operand(dtype, shape, layouts[a], 3),
                    base.operand(dtype, shape, layouts[b], 24))
        pairs = list(itertools.product(base.SPECIAL[dtype], repeat=2))
        for batch in range(16):
            operands = [base.operand(dtype, [64], phase=1), base.operand(dtype, [64], phase=2)]
            for side, recipe in enumerate(operands):
                raw, width = bytearray.fromhex(recipe["physical_hex"]), recipe["width"]
                for index, pair in enumerate(pairs[64 * batch:64 * (batch + 1)]):
                    at = width * (recipe["offset"] + index)
                    raw[at:at + width] = pair[side].to_bytes(width, "little")
                recipe["physical_hex"] = raw.hex()
            add(f"{prefix}-ieee-pairs-{batch:02d}", *operands)
    assert len(rows) == len({row["id"] for row in rows})
    assert {max(len(row["left"]["shape"]), len(row["right"]["shape"])) for row in rows} == set(range(65))
    return rows
