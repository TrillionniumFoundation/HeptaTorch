"""Deterministic inputs for real F32 tril/triu graph qualification."""
import hashlib
import importlib.util
import json
import math
from pathlib import Path
import struct

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
REVISION = "triangle-autograd-r1"
POPULATION = "0e0f7cc4338b05ab54782e4efcbcea69c72af4161f7d9cb2d85993b72d88da38"


def digest(value):
    return hashlib.sha256(json.dumps(value, sort_keys=True, separators=(",", ":")).encode()).hexdigest()


def load(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


def contiguous(shape):
    strides, step = [], 1
    for size in reversed(shape):
        strides.append(step)
        step *= max(size, 1)
    return list(reversed(strides))


def recipe(shape, layout, phase=0, finite=False):
    shape = list(shape)
    strides = contiguous(shape)
    offset = 0
    if layout == "transposed":
        order = list(shape)
        order[-2], order[-1] = order[-1], order[-2]
        strides = contiguous(order)
        strides[-2], strides[-1] = strides[-1], strides[-2]
    elif layout == "gapped":
        strides = [step * 3 for step in strides]
        offset = 2
    elif layout == "zero":
        strides = [0] * len(shape)
        offset = 1
    elif layout != "contiguous":
        raise ValueError(layout)
    minimum = offset + 1 + sum((size - 1) * step for size, step in zip(shape, strides)) if math.prod(shape) else offset
    storage = minimum + 2
    words = (0x00000000, 0x80000000, 0x3f800000, 0xc0000000, 0x00800000, 0x00000001,
             0x7f7fffff, 0x7f800000, 0xff800000, 0x7fc12345, 0x7f812345, 0xffc54321)
    if finite:
        words = (0x3f800000, 0x40000000, 0xbf000000, 0x40800000, 0xc1000000, 0x3e800000)
    raw = b"".join(struct.pack("<I", words[(i + phase) % len(words)]) for i in range(storage))
    return dict(dtype=0, shape=shape, strides=strides, offset=offset, width=4,
                storage_elements=storage, physical_hex=raw.hex())


def cases():
    original = load(ROOT / "tests/rankn_triangle_v1/cases.py", "triangle_ad_frozen_forward_inputs")
    inherited = [row for row in original.cases() if row["input"]["dtype"] == 0
                 and 2 <= len(row["input"]["shape"]) <= 4 and not row["retained_view"]]
    if len(inherited) != 546:
        raise ValueError("complete fixed546 low-rank F32 input slice")
    rows = []
    layouts = ("contiguous", "transposed", "gapped", "zero")
    for index, source in enumerate(inherited):
        layout = layouts[index % len(layouts)]
        rows.append(dict(id="leaf-" + source["id"], category="leaf",
            input=source["input"], action=source["action"], diagonal=source["diagonal"],
            second_diagonal=0, seed_layout=layout,
            seed=recipe(source["input"]["shape"], layout, index * 7 + 3)))
    for rank in (2, 3, 4):
        shape = [2] * (rank - 2) + [3, 5]
        for layout in layouts:
            for action in (1, 2):
                for diagonal in (-(1 << 63), -1, 0, 1, (1 << 63) - 1):
                    for category in ("chain", "branch", "transpose"):
                        output_shape = list(shape)
                        if category == "transpose":
                            output_shape[-2], output_shape[-1] = output_shape[-1], output_shape[-2]
                        identity = f"{category}-r{rank}-{layout}-a{action}-k{diagonal}"
                        rows.append(dict(id=identity, category=category, input=recipe(shape, layout, rank + action,
                            finite=category == "branch"), action=action, diagonal=diagonal,
                            second_diagonal=-1 if action == 1 else 1, seed_layout=layout,
                            seed=recipe(output_shape, layout, rank + action * 3)))
    if len(rows) != 906 or len({row["id"] for row in rows}) != len(rows) or digest(rows) != POPULATION:
        raise ValueError("whole unique906 graph input population")
    return rows


def coverage(rows):
    return dict(cases=len(rows), revision=REVISION, dtype_ids=[0],
        ranks=sorted({len(row["input"]["shape"]) for row in rows}),
        categories={name: sum(row["category"] == name for row in rows)
                    for name in ("leaf", "chain", "branch", "transpose")},
        seed_layouts=sorted({row["seed_layout"] for row in rows}), backward_attempts_per_case=4,
        empty_inputs=sum(math.prod(row["input"]["shape"]) == 0 for row in rows),
        signed_minimum_diagonals=sum(row["diagonal"] == -(1 << 63) for row in rows),
        signed_maximum_diagonals=sum(row["diagonal"] == (1 << 63) - 1 for row in rows),
        signed_zero_subnormal_infinity_and_nan_payload_inputs=True,
        actual_reference_required=True)
