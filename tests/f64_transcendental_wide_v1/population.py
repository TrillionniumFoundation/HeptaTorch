#!/usr/bin/env python3
"""Frozen literal binary64 inputs. No expected unary outputs are computed."""
import argparse
import hashlib
import json
import math
from pathlib import Path
import random
import struct

MASK = (1 << 64) - 1
OPERATIONS = {"exp": 12, "log": 13, "sigmoid": 14, "tanh": 15}
SEED = 0x48494132343438
CHUNK = 512
SCHEMA = "heptatorch.f64-transcendental-wide2448.population.v1"

def json_bytes(value):
    return (json.dumps(value, sort_keys=True, separators=(",", ":"), allow_nan=False) + "\n").encode()

def word(value):
    return struct.unpack("<Q", struct.pack("<d", value))[0]

def value(bits):
    return struct.unpack("<d", struct.pack("<Q", bits))[0]

def common():
    return [0, 1 << 63, word(1.), word(-1.), word(.5), word(-.5),
        0x7ff0000000000000, 0xfff0000000000000, 0x7ff8000000000000,
        1, (1 << 63) | 1, 0x0010000000000000, 0x8010000000000000,
        word(2. ** -54), word(-(2. ** -54))]

def retained_development_inputs():
    """Only the original 5,882 input recipe, never its SSA or host oracle."""
    rng = random.Random(2448)
    c = common()
    result = {
        "exp": c + [word(x) for x in [-746, -745.1332191019412, -744.4400719213812,
            -710, -709, -512, 512, 709, 709.782712893384, 710, 1024, -1024]]
            + [word(rng.uniform(-750, 750)) for _ in range(1200)],
        "log": c + [0x000fffffffffffff, 0x7fefffffffffffff, word(math.nextafter(1, 0)),
            word(math.nextafter(1, 2)), word(.9375), word(1.064697265625)]
            + [word(math.ldexp(rng.uniform(1, 2), rng.randrange(-1074, 1023))) for _ in range(1200)]
            + [word(rng.uniform(.9, 1.1)) for _ in range(1000)],
        "tanh": c + [word(x) for x in [22, -22, 2. ** -28, -(2. ** -28)]]
            + [word(rng.uniform(-23, 23)) for _ in range(1200)],
        "sigmoid": c + [word(rng.uniform(-750, 750)) for _ in range(1200)],
    }
    assert sum(map(len, result.values())) == 5882
    return result

def special():
    return common() + [0x000ffffffffffffe, 0x000fffffffffffff, 0x0010000000000001,
        0x800ffffffffffffe, 0x800fffffffffffff, 0x8010000000000001,
        0x7feffffffffffffe, 0x7fefffffffffffff, 0xffeffffffffffffe, 0xffefffffffffffff,
        0x7ff0000000000001, 0x7ff0000000000042, 0x7ff7ffffffffffff,
        0xfff0000000000001, 0xfff0000000000042, 0xfff7ffffffffffff,
        0x7ff8000000000001, 0x7ff8123456789abc, 0x7fffffffffffffff,
        0xfff8000000000001, 0xfff8123456789abc, 0xffffffffffffffff]

def centers(operation):
    # Constants locate input neighborhoods; none is an expected output.
    return {
        "exp": [709.782712893384, -745.1332191019412, -744.4400719213812,
                -708.3964185322641, 0., 1., -1.],
        "log": [1., .9375, 1.064697265625, 2. ** -1022, 2. ** -1074,
                value(0x000fffffffffffff), value(0x7fefffffffffffff)],
        "tanh": [22., -22., 2. ** -28, -(2. ** -28), 2. ** -55, -(2. ** -55), 1., -1.],
        "sigmoid": [36.7368005696771, -36.7368005696771, 709.782712893384,
            -709.782712893384, 744.4400719213812, -744.4400719213812,
            745.1332191019412, -745.1332191019412, 22., -22., 2. ** -28, -(2. ** -28)],
    }[operation]

def neighbors(bits, radius):
    return [bits + d for d in range(-radius, radius + 1) if 0 <= bits + d <= MASK]

def cstrides(shape):
    stride, result = 1, []
    for size in reversed(shape):
        result.append(stride)
        stride *= size
    return list(reversed(result))

def positions(shape, strides, offset):
    result = []
    for index in range(math.prod(shape)):
        remaining, at = index, offset
        for axis in range(len(shape) - 1, -1, -1):
            at += (remaining % shape[axis]) * strides[axis]
            remaining //= shape[axis]
        result.append(at)
    return result

def make():
    retained = retained_development_inputs()
    cases, group_counts, point_counts = [], {}, {}
    def case(op, label, words, shape, strides=None, offset=0, origin=None):
        assert len(shape) <= 4 and math.prod(shape) == len(words)
        at = positions(shape, cstrides(shape) if strides is None else strides, offset)
        assert len(set(at)) == len(at) and min(at, default=0) >= 0
        count = len(words) if strides is None else max(at, default=offset) + 4
        storage = [0x7ff8deadbeef0001] * count
        for position, bits in zip(at, words):
            assert type(bits) is int and 0 <= bits <= MASK
            storage[position] = bits
        cases.append(dict(index=len(cases), name=op + "/" + label, operation=op,
            unary_operation=OPERATIONS[op], dtype=4, requires_grad=False,
            shape=shape, strides=strides, offset=offset, storage_words=storage,
            logical_words=words, origin=origin))
    for ordinal, operation in enumerate(OPERATIONS):
        fixed = random.Random(SEED + ordinal)
        boundary = [b for x in centers(operation) for b in neighbors(word(x), 16)]
        exponents = []
        if operation == "log":
            for exponent in range(2047):
                for mantissa in (0, 1, 0x7ffffffffffff, 0xfffffffffffff):
                    for sign in (0, 1 << 63):
                        exponents.append(sign | (exponent << 52) | mantissa)
        lo, hi = {"exp": (-750., 750.), "log": (.000001, 2048.),
                  "sigmoid": (-750., 750.), "tanh": (-32., 32.)}[operation]
        groups = [("retained-development-inputs", retained[operation]),
            ("special-encodings", special()), ("threshold-neighbors", boundary),
            ("seeded-raw-words", [fixed.getrandbits(64) for _ in range(4096)]),
            ("seeded-bounded-real-inputs", [word(fixed.uniform(lo, hi)) for _ in range(4096)])]
        if operation == "log":
            groups += [("all-finite-exponent-fields-both-signs", exponents),
                       ("near-one-129-adjacent-words", neighbors(word(1.), 64))]
        group_counts[operation] = {label: len(words) for label, words in groups}
        all_words = []
        for label, words in groups:
            for start in range(0, len(words), CHUNK):
                selected = words[start:start + CHUNK]
                case(operation, label + "/%05d" % start, selected, [len(selected)],
                     origin=dict(group=label, start=start, stop=start + len(selected)))
            all_words.extend(words)
        point_counts[operation] = len(all_words)
        scalar_words = list(dict.fromkeys(special() + [b for x in centers(operation) for b in neighbors(word(x), 1)]))
        for index, bits in enumerate(scalar_words):
            case(operation, "scalar-boundary/%03d" % index, [bits], [],
                 origin=dict(group="scalar-special-and-adjacent-boundaries", index=index))
        geometries = [([3, 5], [17, 2], 3), ([2, 3, 4], [37, 11, 2], 5),
            ([2, 2, 3, 4], [109, 47, 13, 2], 7),
            ([4, 8], None, 0), ([2, 4, 4], None, 0), ([2, 2, 2, 4], None, 0)]
        for gi, (shape, strides, offset) in enumerate(geometries):
            for si, words in enumerate((special(), boundary, all_words[-4096:])):
                selected = [words[(j + gi * 7) % len(words)] for j in range(math.prod(shape))]
                case(operation, "rank%d-geometry%d-source%d" % (len(shape), gi, si), selected,
                     shape, strides, offset, dict(group="complete-physical-geometry", geometry=gi, source=si))
    return dict(schema=SCHEMA, operations=OPERATIONS, seed=SEED, chunk_elements=CHUNK,
        original_development_input_count=5882, host_expected_values_computed=False,
        native_executed=False, Torch_executed=False, group_counts=group_counts,
        vector_input_points=point_counts, cases=cases)

def summary(population):
    rows = population["cases"]
    return dict(schema=SCHEMA, population_sha256=hashlib.sha256(json_bytes(population)).hexdigest(),
        population_bytes=len(json_bytes(population)), cases=len(rows), elements=sum(len(r["logical_words"]) for r in rows),
        cases_by_operation={op: sum(r["operation"] == op for r in rows) for op in OPERATIONS},
        cases_by_rank={str(rank): sum(len(r["shape"]) == rank for r in rows) for rank in range(5)},
        strided_cases=sum(r["strides"] is not None for r in rows), group_counts=population["group_counts"],
        original_development_input_count=5882, output_oracles_computed=False)

def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--output", type=Path, required=True)
    args = p.parse_args()
    result = make()
    with args.output.open("xb") as stream:
        stream.write(json_bytes(result))
    print(json.dumps(summary(result), sort_keys=True))

if __name__ == "__main__":
    main()
