#!/usr/bin/env python3
"""Freeze independent public cumulative-product inputs before any observation."""
import hashlib
import json
import math
import struct
from pathlib import Path

OUT = Path(__file__).resolve().parent / "tests"

def words(values, dtype):
    fmt, width = ("f", 4) if dtype == 0 else ("d", 8)
    return [struct.pack("<" + fmt, value)[::-1].hex() for value in values]

def main():
    rows = []
    def add(dtype, label, shape, dim, values=None, raw=None, operations=()):
        if values is None and raw is None:
            cycle = [1.25, -0.5, 2.0, 0.75, -2.0, 1.5, 0.25, -1.0]
            values = [cycle[i % len(cycle)] for i in range(math.prod(shape))]
        raw = words(values, dtype) if raw is None else raw
        assert len(raw) == math.prod(shape)
        rows.append(dict(index=len(rows), name=("f32_" if dtype == 0 else "f64_") + label,
                         dtype=dtype, base_shape=shape, storage_words=raw,
                         operations=list(operations), dim=dim, expected_snapshot_count=5,
                         public_opcode=194))
    for dtype in (0, 4):
        for dim in (0, -1):
            add(dtype, "scalar_" + str(dim), [], dim, [-2.0])
        for shape in ([7], [2, 3], [2, 2, 3], [2, 2, 2, 3]):
            for dim in range(len(shape)):
                for signed in (dim, dim - len(shape)):
                    add(dtype, "rank%d_axis%d" % (len(shape), signed), list(shape), signed)
        for shape, dim in [([0], 0), ([2, 0, 3], 0), ([2, 0, 3], 1), ([2, 0, 3], -1)]:
            add(dtype, "empty_%s_axis%d" % ("x".join(map(str, shape)), dim), shape, dim)
        for dim in (0, 1, -1):
            add(dtype, "transpose_axis%d" % dim, [3, 4], dim,
                operations=[dict(kind="transpose", axes=[0, 1])])
        for dim in (0, 1):
            add(dtype, "slice_axis%d" % dim, [20], dim,
                operations=[dict(kind="as_strided", shape=[2, 3], strides=[5, 2], offset=1)])
            add(dtype, "broadcast_axis%d" % dim, [4], dim,
                operations=[dict(kind="as_strided", shape=[3, 4], strides=[0, 1], offset=0)])
        add(dtype, "signed_zero", [8], 0, [-0.0, -1.0, -0.0, 2.0, -3.0, 0.0, -2.0, -1.0])
        add(dtype, "inf_then_zero", [5], 0, [float("inf"), -1.0, 0.0, -2.0, 3.0])
        add(dtype, "zero_then_inf", [4], 0, [-0.0, float("inf"), -1.0, 0.0])
        if dtype == 0:
            specials = ["3f800000", "7fc01234", "ffc05678", "7f801234", "3f800000"]
            subnormal = ["00000001", "40000000", "3f000000", "3f000000", "40000000"]
            roundtrip = [1e30, 1e30, 1e-30, 1e-30, 1.0]
            lowtrip = [1e-30, 1e-30, 1e30, 1e30, 1.0]
            scalar_raw = "7f801234"
        else:
            specials = ["3ff0000000000000", "7ff8000000001234", "fff8000000005678", "7ff0000000001234", "3ff0000000000000"]
            subnormal = ["0000000000000001", "4000000000000000", "3fe0000000000000", "3fe0000000000000", "4000000000000000"]
            roundtrip = [1e200, 1e200, 1e-200, 1e-200, 1.0]
            lowtrip = [1e-200, 1e-200, 1e200, 1e200, 1.0]
            scalar_raw = "7ff0000000001234"
        add(dtype, "nan_payload_order", [5], 0, raw=specials)
        add(dtype, "nan_payload_reverse", [5], -1, raw=list(reversed(specials)))
        add(dtype, "subnormal_rounding", [5], 0, raw=subnormal)
        add(dtype, "overflow_then_recovery", [5], 0, roundtrip)
        add(dtype, "underflow_then_recovery", [5], 0, lowtrip)
        add(dtype, "scalar_signaling_nan", [], 0, raw=[scalar_raw])
        add(dtype, "length1_signaling_nan", [1], 0, raw=[scalar_raw])
        add(dtype, "accumulator_precision", [16], 0,
            [1.0000001192092896, 0.9999999403953552] * 8)
        add(dtype, "ones_extent", [2, 1, 3], 1)
    assert len(rows) == 90 and len({row["name"] for row in rows}) == len(rows)
    OUT.mkdir(exist_ok=True)
    raw = (json.dumps(dict(schema="heptatorch.float-cumprod-public90.plan.v1", cases=rows),
                      sort_keys=True, indent=2, allow_nan=False) + "\n").encode()
    with (OUT / "cases.json").open("xb") as stream:
        stream.write(raw)
    print(json.dumps(dict(cases=len(rows), snapshots=450, bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())))

if __name__ == "__main__":
    main()
