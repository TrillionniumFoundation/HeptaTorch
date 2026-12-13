"""Width-parameterized integer/rational oracle for binary32 and binary64.

This helper is separate from the frozen binary32 collection source so adding a
binary64 caller does not retroactively change a completed binary32 execution.
Each caller must provide its own actual numerical qualification.
"""


def rounded_ratio(numerator, denominator, shift):
    if shift >= 0:
        numerator <<= shift
    else:
        denominator <<= -shift
    quotient, remainder = divmod(numerator, denominator)
    return quotient + int(2 * remainder > denominator or
                          2 * remainder == denominator and quotient & 1)


def divide_word(left, right, width=4):
    if width not in (4, 8):
        raise ValueError('only IEEE binary32 and binary64')
    precision, exponent_bits, bias = (23,8,127) if width == 4 else (52,11,1023)
    bits = width * 8
    sign_mask = 1 << (bits - 1)
    infinity = ((1 << exponent_bits) - 1) << precision
    quiet = 1 << (precision - 1)
    fraction = (1 << precision) - 1
    minimum, maximum = 1 - bias, bias
    if not (type(left) is type(right) is int and 0 <= left < 1 << bits and 0 <= right < 1 << bits):
        raise ValueError('whole IEEE input words')
    a,b = left & (sign_mask - 1), right & (sign_mask - 1)
    sign = (left ^ right) & sign_mask
    if a > infinity:
        return left | quiet
    if b > infinity:
        return right | quiet
    if (a == 0 and b == 0) or (a == infinity and b == infinity):
        return sign_mask | infinity | quiet
    if a == infinity or b == 0:
        return sign | infinity
    if a == 0 or b == infinity:
        return sign
    ea,eb = a >> precision, b >> precision
    ma = (a & fraction) | (1 << precision if ea else 0)
    mb = (b & fraction) | (1 << precision if eb else 0)
    exponent = (ea or 1) - (eb or 1)
    order = ma.bit_length() - mb.bit_length()
    if (ma < (mb << order)) if order >= 0 else ((ma << -order) < mb):
        order -= 1
    highest = order + exponent
    if highest < minimum:
        mantissa = rounded_ratio(ma,mb,exponent + precision - minimum)
        assert 0 <= mantissa <= 1 << precision
        return sign | mantissa
    mantissa = rounded_ratio(ma,mb,exponent + precision - highest)
    if mantissa == 1 << (precision + 1):
        mantissa >>= 1
        highest += 1
    if highest > maximum:
        return sign | infinity
    assert 1 << precision <= mantissa < 1 << (precision + 1)
    return sign | ((highest + bias) << precision) | (mantissa - (1 << precision))
