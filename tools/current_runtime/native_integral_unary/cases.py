"""Deterministic reciprocal inputs and an independent exact rational reference."""
import itertools
import math
import random
import struct

LOW, HIGH = -(1 << 63), (1 << 63) - 1
VALUES = (0, 1, -1, 2, -2, 3, -3, 7, -7, LOW, LOW + 1, HIGH, HIGH - 1,
          (1 << 24) - 1, 1 << 24, (1 << 24) + 1, (1 << 24) + 2, (1 << 24) + 3,
          -((1 << 24) + 1), -((1 << 24) + 3))


def rne_quotient(numerator, denominator):
    quotient, remainder = divmod(numerator, denominator)
    return quotient + (2 * remainder > denominator or
                       (2 * remainder == denominator and quotient & 1))


def float32_integer(value):
    """Round a Python integer to binary32 by exact quotient/remainder arithmetic."""
    sign = (value < 0) << 31
    magnitude = abs(value)
    if not magnitude:
        return 0
    exponent = magnitude.bit_length() - 1
    significand = (magnitude << (23 - exponent) if exponent <= 23 else
                   rne_quotient(magnitude, 1 << (exponent - 23)))
    if significand == 1 << 24:
        significand >>= 1
        exponent += 1
    return sign | ((exponent + 127) << 23) | (significand - (1 << 23))


def reciprocal_reference(value):
    """Integer promotion followed by correctly rounded reciprocal; no host floats."""
    source = float32_integer(value)
    if not value:
        return 0x7f800000
    significand = (source & 0x7fffff) | (1 << 23)
    power = ((source >> 23) & 255) - 127 - 23
    numerator, denominator = ((1, significand << power) if power >= 0 else
                              (1 << -power, significand))
    exponent = numerator.bit_length() - denominator.bit_length()
    if exponent >= 0:
        if numerator < denominator << exponent:
            exponent -= 1
    elif numerator << -exponent < denominator:
        exponent -= 1
    scale = 23 - exponent
    output = (rne_quotient(numerator << scale, denominator) if scale >= 0 else
              rne_quotient(numerator, denominator << -scale))
    if output == 1 << 24:
        output >>= 1
        exponent += 1
    assert -126 <= exponent <= 127 and 1 << 23 <= output < 1 << 24
    return (source & 0x80000000) | ((exponent + 127) << 23) | (output - (1 << 23))


def raw(dtype, values):
    return struct.pack("<" + ("B" if dtype == 1 else "q") * len(values), *values)


def stride(shape):
    step, result = 1, []
    for size in reversed(shape):
        result.append(step)
        step *= max(size, 1)
    return tuple(reversed(result))


def geometries():
    for shape in ((2, 3), (2, 3, 4), (2, 1, 3), (2, 3, 2, 4)):
        for order in itertools.permutations(range(len(shape))):
            for gap in (1, 2):
                strides, step = [0] * len(shape), gap
                for axis in order:
                    strides[axis] = step
                    step *= max(1, shape[axis])
                offset = 3 if gap == 2 else 0
                span = offset + 1 + sum((n - 1) * s for n, s in zip(shape, strides))
                yield {"name": "axis-permutation", "backing": (span + 4,), "shape": shape,
                       "strides": tuple(strides), "offset": offset, "order": order, "gap": gap}
    for name, shape, strides, offset, backing in (
        ("scalar-offset", (), (), 5, 9), ("singleton-stride", (1, 6), (99, 1), 0, 8),
        ("singleton-middle", (2, 1, 3), (3, 17, 1), 2, 10),
        ("singleton-transpose", (2, 1, 3), (1, 17, 2), 1, 8),
        ("all-singletons", (1, 1, 1, 1), (99, 77, 55, 33), 4, 8),
        ("overlap", (3, 3), (1, 1), 2, 10), ("overlap-unequal", (2, 4), (2, 1), 1, 10),
        ("equal-stride-unequal-extents", (2, 3), (1, 1), 2, 8),
        ("zero-stride", (3, 2, 4), (0, 1, 0), 1, 4),
        ("all-zero-strides", (2, 3, 4), (0, 0, 0), 3, 5),
        ("zero-inner-axis", (2, 3), (1, 0), 2, 6), ("zero-outer-axis", (2, 3), (0, 1), 2, 7),
        ("diagonal", (5,), (6,), 0, 25),
        ("channels-last", (2, 3, 4, 5), (60, 1, 15, 3), 0, 120),
        ("channels-last-offset", (2, 3, 4, 5), (60, 1, 15, 3), 3, 126),
        ("empty-first", (0, 3), (20, 2), 3, 10), ("empty-last", (3, 0), (2, 20), 3, 10),
        ("empty-middle", (2, 0, 3), (99, 17, 2), 3, 10),
        ("empty-rank4", (2, 3, 0, 4), (31, 17, 7, 2), 3, 10),
        ("empty-high-offset", (0, 3), (20, 2), 1 << 30, 10),
    ):
        yield {"name": name, "backing": (backing,), "shape": shape, "strides": strides, "offset": offset}


def cases():
    rng = random.Random(17189820261207)
    for dtype in (1, 2):
        for index, geometry in enumerate(geometries()):
            count = math.prod(geometry["backing"])
            values = ([i % 2 for i in range(count)] if dtype == 1 else
                      [VALUES[i % len(VALUES)] if i % 3 else rng.randrange(LOW, HIGH + 1)
                       for i in range(count)])
            yield dtype, geometry, raw(dtype, values)
        for shape in ((), (0,), (2, 0, 3), (1,), (2,), (7,), (8,), (9,), (15,), (16,), (17,),
                      (31,), (32,), (33,), (257,), (2, 3), (2, 1, 7), (2, 3, 2, 7)):
            count = math.prod(shape)
            values = ([i % 2 for i in range(count)] if dtype == 1 else
                      [VALUES[i % len(VALUES)] for i in range(count)])
            yield dtype, {"name": "dense-and-tail", "backing": shape, "shape": shape,
                          "strides": stride(shape), "offset": 0, "direct": True}, raw(dtype, values)
    for value in VALUES:
        yield 2, {"name": "scalar-boundary", "backing": (), "shape": (), "strides": (),
                  "offset": 0, "direct": True}, raw(2, [value])
    ties = []
    for exponent in range(24, 64):
        step = 1 << (exponent - 23)
        for pivot in (1 << exponent, (1 << exponent) + step, (1 << exponent) + 3 * step):
            for delta in (-1, 0, 1, step // 2 - 1, step // 2, step // 2 + 1, step - 1):
                for sign in (-1, 1):
                    value = sign * (pivot + delta)
                    if LOW <= value <= HIGH:
                        ties.append(value)
    corpora = [("all-signed16-encodings", list(range(start, start + 16384)))
               for start in range(-32768, 32768, 16384)]
    corpora.append(("all-integer-promotion-exponents-and-ties", ties))
    corpora += [("random-signed64", [rng.randrange(LOW, HIGH + 1) for _ in range(8192)]) for _ in range(4)]
    for label, values in corpora:
        shape = (len(values),)
        yield 2, {"name": label, "backing": shape, "shape": shape, "strides": (1,),
                  "offset": 0, "direct": True}, raw(2, values)
