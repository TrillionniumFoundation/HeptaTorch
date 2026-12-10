#!/usr/bin/env python3
"""Frozen input-only SELU F32 proposal; no native or oracle result is claimed."""
import hashlib
import importlib.util
import math
from pathlib import Path
import struct

HERE = Path(__file__).resolve().parent
ORIGINAL_CASES = "33b198b99675753ee42dbdf889ef632914dbb7e89fac6085512c29d027902e2d"
SPECIAL = (0, 0x80000000, 1, 0x80000001, 0x007fffff, 0x807fffff,
           0x00800000, 0x80800000, 0x7f7fffff, 0xff7fffff,
           0x7f800000, 0xff800000, 0x7f800001, 0xff800001,
           0x7fc00042, 0xffc000ef)
MAGNITUDES = (2.0**-24, 2.0**-12, 0.125, 0.5, 1.0, 2.0, 4.0, 8.0,
              16.0, 20.0, 32.0, 64.0, 2.0**12, 2.0**16, 2.0**23, 2.0**24,
              2.0**25, 2.0**48, 2.0**64, 2.0**96, 2.0**126, 1e-20, 1e-30, 1e-40, 128.0)
BOUNDARY_WORDS = (0x3efffff0, 0x3f7ffff0, 0x3f800010, 0x4b800010, 0x3f98a196, 0x410aa123, 0x42aeac50, 0x42b17218, 0x42cff1b4, 0x7f73a597)
SEEDS = (0, 0x80000000, 0x3f800000, 0xbf800000, 0x7f800000,
         0xff800000, 0x7f800001, 0xff8000ef, 0x7fc00042, 0xffc000ef,
         1, 0x80000001)
SHAPES = ((), (0,), (1,), (7,), (8,), (15,), (16,), (17,),
          (31,), (32,), (33,), (37,), (2, 16), (2, 17))


def f32word(value):
    return struct.unpack("<I", struct.pack("<f", value))[0]


def raw(words):
    return struct.pack("<" + "I" * len(words), *words).hex()


def strides(shape):
    result = [0] * len(shape)
    step = 1
    for axis in range(len(shape) - 1, -1, -1):
        result[axis] = step
        step *= max(1, shape[axis])
    return result


def value_words():
    words = list(SPECIAL)
    words.extend(f32word(sign * value) for value in MAGNITUDES for sign in (1.0, -1.0))
    words.extend((center + delta) ^ sign for center in BOUNDARY_WORDS
                 for delta in (-1, 0, 1) for sign in (0, 0x80000000))
    assert len(words) == len(set(words)) == 126
    return words


def original_geometry():
    path = HERE.parent / "parameterized_elu_layout_f32/cases.py"
    source = path.read_bytes()
    assert hashlib.sha256(source).hexdigest() == ORIGINAL_CASES
    spec = importlib.util.spec_from_file_location("selu_frozen720_geometry", path)
    module = importlib.util.module_from_spec(spec)
    exec(compile(source, str(path), "exec", dont_inherit=True, optimize=0), module.__dict__)
    rows = module.cases()
    assert len(rows) == 720
    return rows


def cases():
    rows = []
    for source in original_geometry():
        for requires in (0, 1):
            row = {key: value for key, value in source.items() if key not in ("index", "alpha_u64")}
            row.update(index=len(rows), family="original720-geometry",
                original_geometry_index=source["index"], direct_leaf=False,
                root_shape=[len(bytes.fromhex(source["root_hex"])) // 4], requires_grad=requires)
            rows.append(row)
    words = value_words()

    def append_direct(family, shape, inputs, seed_words, **metadata):
        assert len(inputs) == len(seed_words) == math.prod(shape)
        for requires in (0, 1):
            rows.append(dict(index=len(rows), family=family, shape=list(shape),
                input_strides=strides(shape), input_offset=0, root_shape=list(shape),
                root_hex=raw(inputs), seed_strides=strides(shape),
                seed_root_hex=raw(seed_words), direct_leaf=True,
                requires_grad=requires, **metadata))

    for word_index, word in enumerate(words):
        for shape in ((), (8,), (17,), (33,)):
            n = math.prod(shape)
            append_direct("constant-special-and-tail", shape, [word] * n,
                [SEEDS[(i + word_index) % len(SEEDS)] for i in range(n)],
                constant_word=word, word_index=word_index)
    for shape_index, shape in enumerate(SHAPES):
        n = math.prod(shape)
        for phase in range(8):
            append_direct("mixed-lane-and-tail", shape,
                [words[(i + 11 * phase + shape_index) % len(words)] for i in range(n)],
                [SEEDS[(i + phase) % len(SEEDS)] for i in range(n)],
                lane_phase=phase)
    cancellation_geometries = (
        ((33, 3), (0, 1), (1, 33), 0),
        ((33, 3), (0, 1), (3, 1), 0),
        ((3, 33), (1, 0), (1, 3), 1),
        ((3, 33), (1, 0), (33, 1), 1),
    )
    cancellation = [f32word(x) for x in (1e20, 2.0, -1e20, 6.0, -8.0)] + [0] * 28
    for input_word in (0, 0x80000000):
        for shape, istr, gstr, reduction_axis in cancellation_geometries:
            seed_words = [0] * (1 + sum((n - 1) * s for n, s in zip(shape, gstr)))
            for a in range(shape[0]):
                for b in range(shape[1]):
                    seed_words[a * gstr[0] + b * gstr[1]] = cancellation[(a, b)[reduction_axis]]
            rows.append(dict(index=len(rows), family="overlap-cancellation",
                shape=list(shape), input_strides=list(istr), input_offset=0,
                root_shape=[3], root_hex=raw([input_word] * 3),
                seed_strides=list(gstr), seed_root_hex=raw(seed_words),
                direct_leaf=False, requires_grad=1, input_zero_word=input_word))
    assert len(rows) == 2680
    assert sum(row["requires_grad"] for row in rows) == 1344
    assert sum(row["family"] == "original720-geometry" for row in rows) == 1440
    assert sum(row["family"] == "constant-special-and-tail" for row in rows) == 1008
    assert sum(row["family"] == "mixed-lane-and-tail" for row in rows) == 224
    assert sum(row["family"] == "overlap-cancellation" for row in rows) == 8
    assert sum(row["direct_leaf"] for row in rows) == 1232
    assert [row["index"] for row in rows] == list(range(len(rows)))
    return rows
