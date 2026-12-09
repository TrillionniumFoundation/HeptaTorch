#!/usr/bin/env python3
"""Inputs only: all720 frozen ELU input/seed geometries plus96 SiLU edge rows and4 exact-half cancellation controls."""
import hashlib
import importlib.util
import json
import math
from pathlib import Path
import struct

ROOT = Path(__file__).resolve().parents[3]
ORIGINAL_CASES = "33b198b99675753ee42dbdf889ef632914dbb7e89fac6085512c29d027902e2d"
SHAPES = ((), (0,), (1,), (2,), (7,), (8,), (9,), (15,), (16,), (17,),
          (31,), (32,), (33,), (63,), (64,), (65,), (127,), (128,), (129,),
          (257,), (2,17), (1,2,17,1), (2,1,3), (2,3,1))
WORDS = (0,0x80000000,1,0x80000001,0x007fffff,0x807fffff,0x00800000,0x80800000,
         0x3f800000,0xbf800000,0x3f000000,0xbf000000,0x40000000,0xc0000000,
         0x7f7fffff,0xff7fffff,0x7f800000,0xff800000,
         0x7f800001,0xff800001,0x7fc01234,0xffc01234,0x7fffffff,0xffffffff,
         0x42b17217,0x42b17218,0x42b17219,0xc2b17217,0xc2b17218,0xc2b17219,
         0x42d00000,0xc2d00000,0x42dc0000,0xc2dc0000,
         0x33800000,0xb3800000,0x3f7fffff,0xbf7fffff)
FINITE = (-110.,-104.,-100.,-90.,-89.,-88.75,-88.5,-40.,-20.,-10.,-4.,-2.,
          -1.2784648,-1.2784646,-1.2784645,-1.2784643,-1.,-0.5,-0.001,
          -1e-20,0.,1e-20,0.001,0.5,1.,2.,4.,10.,20.,40.,80.,90.,110.)
SEEDS = (0,0x80000000,0x3f800000,0xbf800000,0x3f000000,0xc0000000,
         1,0x80000001,0x7f800000,0xff800000,0x7fc000ab,0xff800123)


def packed(words):
    return b"".join(struct.pack("<I", word) for word in words)


def cases():
    path = ROOT / "tools/current_runtime/parameterized_elu_layout_f32/cases.py"
    raw = path.read_bytes()
    if hashlib.sha256(raw).hexdigest() != ORIGINAL_CASES:
        raise ValueError("complete original720 input/seed matrix source")
    spec = importlib.util.spec_from_file_location("silu_original_input_geometries", path)
    previous = importlib.util.module_from_spec(spec)
    exec(compile(raw, str(path), "exec", dont_inherit=True, optimize=0), previous.__dict__)
    rows = []
    original = previous.cases()
    if len(original) != 720:
        raise ValueError("all original480 plus240 input/seed rows")
    for old in original:
        row = dict(old)
        row["prior_elu_alpha_u64"] = row.pop("alpha_u64")
        row["prior_elu_case_index"] = row["index"]
        row["requires_grad"] = 1
        row["family"] = "inherited-inputs-" + row["family"]
        rows.append(row)
    finite_words = tuple(struct.unpack("<I", struct.pack("<f", value))[0] for value in FINITE)
    for shape in SHAPES:
        n = math.prod(shape)
        strides = previous.contiguous(shape)
        for requires in (0,1):
            for pattern_index, pattern in enumerate((WORDS,finite_words)):
                count = max(n,1)
                root = packed(pattern[(index * 7 + len(rows)) % len(pattern)] for index in range(count))
                seed = packed(SEEDS[(index * 5 + len(rows)) % len(SEEDS)] if pattern_index == 0 else
                              (0xbf000000 if index % 2 else 0x3f800000) for index in range(count))
                rows.append(dict(index=len(rows),family="silu-special-and-finite-boundaries",
                    label="direct-%d-%d" % (requires,pattern_index),shape=list(shape),
                    input_strides=list(strides),input_offset=0,seed_strides=list(strides),
                    root_hex=root.hex(),seed_root_hex=seed.hex(),requires_grad=requires))
    for label, shape, input_strides, seed_strides in (
        ("overlap-transposed-incoming", (33,3), (0,1), (1,33)),
        ("overlap-contiguous-incoming", (33,3), (0,1), (3,1)),
        ("overlap-transposed-root", (3,33), (1,0), (1,3)),
        ("overlap-contiguous-root", (3,33), (1,0), (33,1)),
    ):
        count = previous.backing(shape, seed_strides)
        seed_values = (1e20, 2.0, -1e20, 6.0, -8.0)
        seed_raw = b"".join(struct.pack("<f", seed_values[index % len(seed_values)])
                            for index in range(count))
        rows.append(dict(index=len(rows),family="grad-first-exact-half-cancellation",
            label=label,shape=list(shape),input_strides=list(input_strides),input_offset=0,
            seed_strides=list(seed_strides),root_hex=packed((0,0,0)).hex(),
            seed_root_hex=seed_raw.hex(),requires_grad=1))
    if len(rows) != 820 or sum(row["requires_grad"] for row in rows) != 772:
        raise ValueError("complete820-row matrix and772 actual backwards")
    return rows


if __name__ == "__main__":
    print(json.dumps(cases(),sort_keys=True,separators=(",",":")))
