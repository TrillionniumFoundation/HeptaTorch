"""Rank0..64, all16-bit encodings, and independently decoded comparisons."""
import hashlib
import importlib.util
import itertools
import json
import math
from pathlib import Path
import struct

HERE = Path(__file__).resolve().parent
BASE_PATH = HERE / "half_inputs.py"
BASE_SHA256 = "866d6ed10504d600a8566d0dc689a89f90159f0e59a52775f8c16027245f4a36"
spec = importlib.util.spec_from_file_location("comparison_raw_ieee_inputs", BASE_PATH)
base = importlib.util.module_from_spec(spec)
spec.loader.exec_module(base)
ACTIONS = {1: "eq", 2: "ne", 3: "lt", 4: "le", 5: "gt", 6: "ge"}
OPCODES = {5: 177, 6: 178}
SWEEP_WORDS = 4096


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
    if action == 1:
        return left == right
    if action == 2:
        return left != right
    if action == 3:
        return left < right
    if action == 4:
        return left <= right
    if action == 5:
        return left > right
    assert action == 6
    return left >= right


def paired_values(sample):
    shape = broadcast(sample["left"]["shape"], sample["right"]["shape"])
    if 0 in shape:
        return shape, [], []
    coordinates = list(itertools.product(*(range(n) for n in shape)))
    operands = []
    for side in ("left", "right"):
        row = sample[side]
        raw, shift = bytes.fromhex(row["physical_hex"]), len(shape) - len(row["shape"])
        result = []
        for coordinate in coordinates:
            at = row["offset"] + sum((0 if size == 1 else coordinate[axis + shift]) * step
                for axis, (size, step) in enumerate(zip(row["shape"], row["strides"])))
            assert 0 <= 2 * at <= len(raw) - 2
            result.append(base.decoded(row["dtype"], int.from_bytes(raw[2 * at:2 * at + 2], "little")))
        operands.append(result)
    return shape, *operands


def prediction(shape, left, right, action):
    data = bytes(int(compare(action, a, b)) for a, b in zip(left, right))
    assert len(data) == math.prod(shape)
    return dict(dtype="torch.bool", shape=shape, numel=math.prod(shape), width=1, logical_hex=data.hex())


def expected(sample, action):
    return prediction(*paired_values(sample), action)


def cases():
    assert hashlib.sha256(BASE_PATH.read_bytes()).hexdigest() == BASE_SHA256
    rows = []

    def add(label, left, right, same_handle=False, coverage=None):
        assert left["dtype"] == right["dtype"]
        assert not same_handle or left == right
        row = dict(id=label, dtype=left["dtype"], left=left, right=right, same_handle=same_handle)
        if coverage is not None:
            row["coverage"] = coverage
        shape, a, b = paired_values(row)
        row["expected"] = {str(action): prediction(shape, a, b, action) for action in ACTIONS}
        rows.append(row)

    for dtype in (5, 6):
        prefix = "f16" if dtype == 5 else "bf16"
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
        for number, (shape, strides) in enumerate((([0, 1 << 62], [1, 1]),
                                                  ([1 << 61, 0, 3], [3, 3, 1]),
                                                  ([0, 3, 1 << 60], [1, 0, 3]))):
            empty = base.operand(dtype, shape, strides, 1)
            scalar = base.operand(dtype, [], phase=13)
            add(f"{prefix}-huge-empty{number}-same", empty, dict(empty), True)
            add(f"{prefix}-huge-empty{number}-left", empty, scalar)
            add(f"{prefix}-huge-empty{number}-right", scalar, empty)
        for number, strides in enumerate(((1, 1 << 62, 3), (1, (1 << 62) + 1, 3),
            (1, (1 << 63) - 1, 3), ((1 << 63) - 1, 3, (1 << 62) + 1),
            (1 << 61, 1 << 62, 1), ((1 << 62) - 1, (1 << 62) + 1, 7),
            (3, 0, (1 << 63) - 1), (3, (1 << 63) - 1, 0))):
            empty = base.operand(dtype, [0, 2, 3], strides, 1)
            normal = base.operand(dtype, [1, 2, 3], phase=9)
            add(f"{prefix}-wide-byte-stride{number}-left", empty, normal)
            add(f"{prefix}-wide-byte-stride{number}-right", normal, empty)
        infinity, unit, minimum, quiet = (0x7c00, 0x3c00, 0x0400, 0x7e00) if dtype == 5 else (0x7f80, 0x3f80, 0x0080, 0x7fc0)
        anchors = (0, 0x8000, infinity, infinity | 0x8000, unit, unit | 0x8000,
                   minimum, minimum | 0x8000, infinity - 1, (infinity - 1) | 0x8000, quiet, infinity + 1)
        ordered = sorted(range(65536), key=lambda word:
            (math.isnan(base.decoded(dtype, word)), 0.0 if math.isnan(base.decoded(dtype, word)) else base.decoded(dtype, word), word))
        for batch in range(65536 // SWEEP_WORDS):
            start = SWEEP_WORDS * batch
            words = list(range(start, start + SWEEP_WORDS))
            left = base.vector(dtype, words, batch % 3)
            for mode, other in (
                ("identity", words), ("adjacent-bits", [(word + 1) & 65535 for word in words]),
                ("sign-reflection", [word ^ 0x8000 for word in words]),
                ("permutation", [(40503 * word + 173) & 65535 for word in words])):
                add(f"{prefix}-allwords-{mode}-{batch:02d}", left, base.vector(dtype, other, 1),
                    coverage=dict(mode=mode, start=start, words=SWEEP_WORDS))
            add(f"{prefix}-allwords-ordered-neighbors-{batch:02d}",
                base.vector(dtype, ordered[start:start + SWEEP_WORDS]),
                base.vector(dtype, [ordered[(index + 1) & 65535] for index in range(start, start + SWEEP_WORDS)], 1),
                coverage=dict(mode="ordered-neighbors", start=start, words=SWEEP_WORDS))
            for anchor in anchors:
                scalar = base.operand(dtype, [], words=(anchor,))
                for side in ("left", "right"):
                    a, b = (left, scalar) if side == "left" else (scalar, left)
                    add(f"{prefix}-allwords-anchor{anchor:04x}-{side}-{batch:02d}", a, b,
                        coverage=dict(mode="anchor", side=side, anchor=anchor, start=start, words=SWEEP_WORDS))
    assert len(rows) == len({row["id"] for row in rows}) == 1894
    assert {max(len(row["left"]["shape"]), len(row["right"]["shape"])) for row in rows} == set(range(65))
    return rows


def coverage(rows):
    result = {}
    for dtype in OPCODES:
        sweep = [row for row in rows if row["dtype"] == dtype and "coverage" in row]
        identities = [row for row in sweep if row["coverage"]["mode"] == "identity"]
        seen = {side: set() for side in ("left", "right")}
        for row in identities:
            for side in seen:
                recipe = row[side]
                raw = bytes.fromhex(recipe["physical_hex"])
                seen[side].update(int.from_bytes(raw[2 * at:2 * at + 2], "little") for at in base.addresses(recipe))
        assert all(words == set(range(65536)) for words in seen.values())
        assert len(sweep) == 29 * 16
        result[str(dtype)] = dict(cases=len(sweep), all_16_bit_words_per_side=65536, actions=list(ACTIONS),
            nan_patterns=sum(math.isnan(base.decoded(dtype, word)) for word in seen["left"]),
            infinity_patterns=sum(math.isinf(base.decoded(dtype, word)) for word in seen["left"]),
            signed_zero_patterns=sum(base.decoded(dtype, word) == 0 for word in seen["left"]),
            scalar_anchors=12, scalar_anchor_sides=2, paired_sweeps=5,
            full_cartesian_pair_product=False)
    return result
