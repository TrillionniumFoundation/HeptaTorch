"""Independent integer/rational IEEE binary32 division, nearest ties to even.

Tensor addresses use Cartesian coordinates; no HIA, Torch, native code or host
floating-point division is used. NaN convention is explicit x86 left priority.
"""
import itertools
import math

SIGN = 0x80000000
INF = 0x7f800000
QNAN = 0x00400000


def rounded_ratio(numerator, denominator, shift):
    if shift >= 0:
        numerator <<= shift
    else:
        denominator <<= -shift
    quotient, remainder = divmod(numerator, denominator)
    return quotient + int(2 * remainder > denominator or
                          2 * remainder == denominator and quotient & 1)


def divide_word(left, right):
    if not (type(left) is type(right) is int and 0 <= left < 1 << 32 and 0 <= right < 1 << 32):
        raise ValueError('whole binary32 input words')
    a, b = left & ~SIGN, right & ~SIGN
    sign = (left ^ right) & SIGN
    if a > INF:
        return left | QNAN
    if b > INF:
        return right | QNAN
    if (a == 0 and b == 0) or (a == INF and b == INF):
        return 0xffc00000
    if a == INF or b == 0:
        return sign | INF
    if a == 0 or b == INF:
        return sign
    ea, eb = a >> 23, b >> 23
    ma = (a & 0x7fffff) | (0x800000 if ea else 0)
    mb = (b & 0x7fffff) | (0x800000 if eb else 0)
    exponent = (ea or 1) - (eb or 1)
    order = ma.bit_length() - mb.bit_length()
    if (ma < (mb << order)) if order >= 0 else ((ma << -order) < mb):
        order -= 1
    highest = order + exponent
    if highest < -126:
        mantissa = rounded_ratio(ma, mb, exponent + 149)
        assert 0 <= mantissa <= 1 << 23
        return sign | mantissa
    mantissa = rounded_ratio(ma, mb, exponent + 23 - highest)
    if mantissa == 1 << 24:
        mantissa >>= 1
        highest += 1
    if highest > 127:
        return sign | INF
    assert 1 << 23 <= mantissa < 1 << 24
    return sign | ((highest + 127) << 23) | (mantissa - (1 << 23))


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
        assert 0 <= at < len(raw) // 4
        return int.from_bytes(raw[4 * at:4 * at + 4], 'little')
    values = [divide_word(word(left, coordinate), word(right, coordinate))
              for coordinate in itertools.product(*(range(size) for size in shape))]
    return dict(dtype='torch.float32', width=4, shape=shape, numel=math.prod(shape),
                logical_hex=b''.join(x.to_bytes(4, 'little') for x in values).hex())
