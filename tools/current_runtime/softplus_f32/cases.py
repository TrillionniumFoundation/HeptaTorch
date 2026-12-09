#!/usr/bin/env python3
"""Frozen Softplus inputs: 1440 inherited geometry rows, 1536 parameter edges, 8 exact-half cancellation rows."""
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
         0x419fffff,0x41a00000,0x41a00001,0xc19fffff,0xc1a00000,0xc1a00001,
         0x42d00000,0xc2d00000,0x33800000,0xb3800000,0x3f7fffff,0xbf7fffff)
FINITE = (-110.,-104.,-103.97208,-100.,-90.,-89.,-88.75,-88.5,-40.,-20.000002,
          -20.,-19.999998,-10.,-4.,-2.,-1.,-0.5,-0.001,-1e-20,0.,1e-20,
          0.001,0.5,1.,2.,4.,10.,19.999998,20.,20.000002,40.,80.,88.5,88.75,90.,110.)
SEEDS = (0,0x80000000,0x3f800000,0xbf800000,0x3f000000,0xc0000000,
         1,0x80000001,0x7f800000,0xff800000,0x7fc000ab,0xff800123)


def packed(words):
    return b"".join(struct.pack("<I", word) for word in words)


def scalar(value):
    return struct.unpack("<Q",struct.pack("<d",value))[0]


PARAMETERS = (
    ("default",scalar(1.0),scalar(20.0)),
    ("negative-beta",scalar(-1.0),scalar(20.0)),
    ("positive-zero-beta",scalar(0.0),scalar(20.0)),
    ("negative-zero-beta-threshold",scalar(-0.0),scalar(-0.0)),
    ("double-beta-zero-threshold",scalar(2.0),scalar(0.0)),
    ("half-beta-unit-threshold",scalar(0.5),scalar(1.0)),
    ("positive-infinite-threshold",scalar(1.0),0x7ff0000000000000),
    ("negative-infinite-threshold",scalar(1.0),0xfff0000000000000),
    ("nan-threshold",scalar(1.0),0x7ff8000000001234),
    ("nan-beta",0x7ff8000000001234,scalar(20.0)),
    ("positive-infinite-beta",0x7ff0000000000000,scalar(20.0)),
    ("negative-infinite-beta",0xfff0000000000000,scalar(20.0)),
    ("minimum-subnormal-beta",scalar(2.0**-149),scalar(20.0)),
    ("maximum-finite-beta",scalar(float.fromhex("0x1.fffffep127")),scalar(20.0)),
    ("scalar-halfway-even-beta",scalar(1.0+2.0**-24),scalar(20.0+2.0**-50)),
    ("minimum-subnormal-threshold",scalar(1.0),scalar(2.0**-149)),
)


def cases():
    path = ROOT / "tools/current_runtime/parameterized_elu_layout_f32/cases.py"
    raw = path.read_bytes()
    if hashlib.sha256(raw).hexdigest() != ORIGINAL_CASES:
        raise ValueError("complete original720 input/seed matrix source")
    spec = importlib.util.spec_from_file_location("softplus_original_input_geometries",path)
    previous = importlib.util.module_from_spec(spec)
    exec(compile(raw,str(path),"exec",dont_inherit=True,optimize=0),previous.__dict__)
    original = previous.cases()
    if len(original) != 720:
        raise ValueError("all original480 plus240 input/seed rows")
    rows = []
    for parameter_label,beta,threshold in (
        ("default",scalar(1.0),scalar(20.0)),
        ("negative-beta-zero-threshold",scalar(-0.5),scalar(0.0)),
    ):
        for old in original:
            row = dict(old)
            row["prior_elu_alpha_u64"] = row.pop("alpha_u64")
            row["prior_elu_case_index"] = row["index"]
            row.update(index=len(rows),requires_grad=1,beta_u64=beta,threshold_u64=threshold,
                       parameter_label=parameter_label,family="inherited-inputs-"+row["family"])
            rows.append(row)
    finite_words = tuple(struct.unpack("<I",struct.pack("<f",value))[0] for value in FINITE)
    for parameter_label,beta,threshold in PARAMETERS:
        for shape in SHAPES:
            count = max(math.prod(shape),1)
            strides = previous.contiguous(shape)
            for requires in (0,1):
                for pattern_index,pattern in enumerate((WORDS,finite_words)):
                    root = packed(pattern[(index*7+len(rows))%len(pattern)] for index in range(count))
                    seed = packed(SEEDS[(index*5+len(rows))%len(SEEDS)] if pattern_index==0 else
                                  (0xbf000000 if index%2 else 0x3f800000) for index in range(count))
                    rows.append(dict(index=len(rows),family="softplus-parameter-and-value-boundaries",
                        label="direct-%d-%d"%(requires,pattern_index),shape=list(shape),
                        input_strides=list(strides),input_offset=0,seed_strides=list(strides),
                        root_hex=root.hex(),seed_root_hex=seed.hex(),requires_grad=requires,
                        parameter_label=parameter_label,beta_u64=beta,threshold_u64=threshold))
    for beta in (1.0,-2.0):
        for label,shape,input_strides,seed_strides in (
            ("overlap-transposed-incoming",(33,3),(0,1),(1,33)),
            ("overlap-contiguous-incoming",(33,3),(0,1),(3,1)),
            ("overlap-transposed-root",(3,33),(1,0),(1,3)),
            ("overlap-contiguous-root",(3,33),(1,0),(33,1)),
        ):
            count = previous.backing(shape,seed_strides)
            seed_values = (1e20,2.0,-1e20,6.0,-8.0)
            seed_raw = b"".join(struct.pack("<f",seed_values[index%len(seed_values)]) for index in range(count))
            rows.append(dict(index=len(rows),family="grad-first-exact-half-cancellation",label=label,
                shape=list(shape),input_strides=list(input_strides),input_offset=0,
                seed_strides=list(seed_strides),root_hex=packed((0,0,0)).hex(),seed_root_hex=seed_raw.hex(),
                requires_grad=1,parameter_label="exact-half",beta_u64=scalar(beta),threshold_u64=scalar(20.0)))
    if len(rows)!=2984 or sum(row["requires_grad"] for row in rows)!=2216:
        raise ValueError("complete2984-row matrix and2216 actual backwards")
    return rows


if __name__=="__main__":
    print(json.dumps(cases(),sort_keys=True,separators=(",",":")))
