"""Exact integer-ratio binary64 division, with separately checked x86 NaN rules."""
SIGN = 1 << 63
FRACTION = (1 << 52) - 1
INF = 0x7FF0000000000000
QUIET = 1 << 51
INDEFINITE = 0xFFF8000000000000
MASK = (1 << 64) - 1


def decode(word):
    if type(word) is not int or not 0 <= word <= MASK:
        raise ValueError("one unsigned binary64 word required")
    sign, exponent, fraction = word >> 63, (word >> 52) & 2047, word & FRACTION
    if exponent == 2047:
        return sign, "nan" if fraction else "infinity", fraction, 0
    if exponent == 0:
        return sign, "finite", fraction, -1074
    return sign, "finite", (1 << 52) | fraction, exponent - 1075


def divide(left, right):
    sa, ka, ma, ea = decode(left)
    sb, kb, mb, eb = decode(right)
    if ka == "nan":
        return left | QUIET
    if kb == "nan":
        return right | QUIET
    sign = (sa ^ sb) << 63
    if ka == kb == "infinity" or ka == kb == "finite" and ma == mb == 0:
        return INDEFINITE
    if ka == "infinity" or kb == "finite" and mb == 0:
        return sign | INF
    if kb == "infinity" or ma == 0:
        return sign
    exponent = ea - eb
    numerator = ma << max(exponent, 0)
    denominator = mb << max(-exponent, 0)
    leading = numerator.bit_length() - denominator.bit_length()
    below = (numerator < denominator << leading if leading >= 0
             else numerator << -leading < denominator)
    leading -= int(below)
    quantum = max(leading, -1022) - 52
    n = numerator << max(-quantum, 0)
    d = denominator << max(quantum, 0)
    significand, remainder = divmod(n, d)
    significand += int(2 * remainder > d or 2 * remainder == d and significand & 1)
    if quantum == -1074 and significand <= 1 << 52:
        return sign | significand
    if significand == 1 << 53:
        significand >>= 1
        leading += 1
    if leading > 1023:
        return sign | INF
    if not 1 << 52 <= significand < 1 << 53:
        raise AssertionError("normal quotient significand")
    return sign | ((leading + 1023) << 52) | (significand & FRACTION)


def binary(action, left, right):
    if action != 1:
        raise ValueError("division route has only action 1")
    return divide(left, right)


import itertools
import math


def broadcast(left, right):
    rank = max(len(left), len(right))
    a, b = [1] * (rank - len(left)) + left, [1] * (rank - len(right)) + right
    shape = []
    for x, y in zip(a, b):
        if not (x == y or x == 1 or y == 1):
            raise ValueError('broadcast-incompatible input')
        shape.append(y if x == 1 else x)
    return shape


def expected(sample):
    left, right = sample['left'], sample['right']
    shape = broadcast(left['shape'], right['shape'])
    def word(recipe, coordinates):
        shift = len(shape) - len(recipe['shape'])
        at = recipe['offset'] + sum((0 if size == 1 else coordinates[axis + shift]) * stride
                  for axis, (size, stride) in enumerate(zip(recipe['shape'], recipe['strides'])))
        raw = bytes.fromhex(recipe['physical_hex'])
        assert 0 <= at < len(raw) // 8
        return int.from_bytes(raw[8 * at:8 * at + 8], 'little')
    values = [divide(word(left, coordinate), word(right, coordinate))
              for coordinate in itertools.product(*(range(size) for size in shape))]
    return dict(dtype='torch.float64', width=8, shape=shape, numel=math.prod(shape),
                logical_hex=b''.join(x.to_bytes(8, 'little') for x in values).hex())
