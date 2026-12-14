"""Input-only scalar and layout recipes; expected values come from executed Torch."""
import math
import random
import struct

DTYPES = (0, 1, 2, 4, 5, 6)
WIDTH = {0: 4, 1: 1, 2: 8, 4: 8, 5: 2, 6: 2}
MASK = (1 << 64) - 1


def bits(value):
    return struct.unpack("<Q", struct.pack("<d", value))[0]


def scalars():
    values = {(1, 0), (1, 1)}
    integers = {0, 1, -1, 2, -2, 65504, 65505, 65519, 65520, 65536,
                (1 << 63) - 1, -(1 << 63)}
    for exponent in (11, 16, 24, 31, 32, 52, 53, 54, 60, 62):
        for delta in (-1, 0, 1):
            integer = (1 << exponent) + delta
            integers.update((integer, -integer))
    # Exact Int64 midpoint neighborhoods distinguish direct Int64->Float32
    # from the singleton reduced-float Int64->Float64->Float32 sequence.
    for exponent in (54, 55, 60, 62):
        f32_boundary = (1 << exponent) + (1 << (exponent - 24))
        bf16_boundary = ((1 << exponent) + (1 << (exponent - 7)) +
                         (1 << (exponent - 8)) - (1 << (exponent - 24)))
        for boundary in (f32_boundary, bf16_boundary):
            for delta in (-1, 0, 1):
                integer = boundary + delta
                integers.update((integer, -integer))
    generator = random.Random(2041893)
    integers.update(struct.unpack("<q", generator.getrandbits(64).to_bytes(8, "little"))[0]
                    for _ in range(48))
    values.update((2, value & MASK) for value in integers)
    floating = {
        0, 1, 0x000FFFFFFFFFFFFF, 0x0010000000000000, 0x7FEFFFFFFFFFFFFF,
        0x7FF0000000000000, 0x7FF8000000000000, 0x7FF0000000000001,
        0x7FF123456789ABCD, 0x7FFABCDEF0123456, 0x7FFFFFFFFFFFFFFF,
    }
    for value in (0.5, 1.0, 1.5, 65504.0, 65520.0,
                  float.fromhex("0x1.fffffep+127"), float.fromhex("0x1.fep+127"),
                  float(1 << 63), float(1 << 53), 1e100, 1e-100,
                  1.00048828125, 1.00390625, 0.0000000298023223876953125):
        floating.update(bits(v) for v in (value, math.nextafter(value, -math.inf),
                                         math.nextafter(value, math.inf)))
    for exponent in (-1074, -1022, -150, -149, -134, -133, -126, -25, -24, -14, -1, 0, 23, 52, 62):
        value = math.ldexp(1.0, exponent)
        floating.update(bits(v) for v in (value, math.nextafter(value, -math.inf),
                                         math.nextafter(value, math.inf)))
    floating.update(generator.getrandbits(63) for _ in range(48))
    floating.update(word | (1 << 63) for word in tuple(floating))
    values.update((4, word) for word in floating)
    return [{"kind": kind, "word_hex": f"{word:016x}"} for kind, word in sorted(values)]


def standard_cases():
    for dtype in DTYPES:
        for numel in (0, 1, 3):
            for scalar in scalars():
                yield {"dtype": dtype, "numel": numel, "scalar": scalar}


def initial_bytes(dtype, count):
    choices = {
        0: (0x3F800000, 0xC0000000, 0x80000000, 0x40400000),
        1: (0, 1, 1, 0),
        2: (0, 1, MASK, 31),
        4: (0x3FF0000000000000, 0xC000000000000000, 0x8000000000000000, 0x4008000000000000),
        5: (0x3C00, 0xC000, 0x8000, 0x4200),
        6: (0x3F80, 0xC000, 0x8000, 0x4040),
    }[dtype]
    return b"".join(choices[i % len(choices)].to_bytes(WIDTH[dtype], "little") for i in range(count))


def layout_cases():
    layouts = [
        ("scalar-offset", [], [], 2, 4),
        ("gap", [2, 3], [1, 4], 1, 12),
        ("transpose", [3, 2], [1, 3], 0, 6),
        ("overlap", [3, 2], [0, 2], 1, 7),
        ("empty-offset", [0, 3], [3, 1], 9, 0),
        ("rank64", [1] * 63 + [2], [2] * 63 + [1], 1, 4),
        ("singleton64", [1] * 64, [1] * 64, 1, 3),
    ]
    selected = [
        {"kind": 1, "word_hex": "0000000000000001"},
        {"kind": 2, "word_hex": "8000000000000000"},
        {"kind": 2, "word_hex": "0000000000010000"},
        *({"kind": 4, "word_hex": f"{word:016x}"} for word in (
            0, 1 << 63, bits(-2.75), bits(65505.0), bits(65520.0),
            bits(1e100), bits(float(1 << 63)), bits(-float(1 << 63)),
            0x7FF0000000000000, 0xFFF0000000000000,
            0x7FFABCDEF0123456, 0xFFF123456789ABCD,
        )),
    ]
    for dtype in DTYPES:
        for label, shape, strides, offset, storage in layouts:
            for scalar in selected:
                yield {
                    "dtype": dtype, "shape": shape, "strides": strides, "offset": offset,
                    "storage_elements": storage, "physical_hex": initial_bytes(dtype, storage).hex(),
                    "numel": math.prod(shape), "label": label, "scalar": scalar,
                }
