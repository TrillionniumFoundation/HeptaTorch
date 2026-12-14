"""Independent binary64 round-to-nearest, ties-to-even arithmetic.

Finite calculations use unbounded Python integers, exact dyadic exponents,
and a single final rounding operation. No host floating arithmetic, Torch code,
native HIA routine, or HIA intermediate result contributes to an expectation.
NaN results use a canonical quiet encoding; payload propagation is deliberately
not a Torch payload oracle. The ordinary tensor matrix has finite inputs only.
"""

SIGN = 1 << 63
FRACTION = (1 << 52) - 1
INF = 0x7FF0000000000000
QNAN = 0x7FF8000000000000
MASK = (1 << 64) - 1


def decode(word):
    if not isinstance(word, int) or isinstance(word, bool) or not 0 <= word <= MASK:
        raise ValueError("one unsigned 64-bit IEEE encoding is required")
    sign = word >> 63
    exponent = (word >> 52) & 2047
    fraction = word & FRACTION
    if exponent == 2047:
        return sign, "nan" if fraction else "infinity", fraction, 0
    if exponent == 0:
        return sign, "finite", fraction, -1074
    return sign, "finite", (1 << 52) | fraction, exponent - 1075


def nearest_even(value, shift):
    """Round nonnegative integer / 2**shift; negative shift is exact."""
    if shift <= 0:
        return value << -shift
    quotient, remainder = divmod(value, 1 << shift)
    half = 1 << (shift - 1)
    return quotient + (remainder > half or (remainder == half and quotient & 1))


def encode(sign, significand, exponent):
    """Round exact (-1)**sign * significand * 2**exponent once to binary64."""
    if sign not in (0, 1) or significand < 0:
        raise ValueError("nonnegative exact magnitude and one-bit sign required")
    if significand == 0:
        return sign << 63
    leading = significand.bit_length() - 1 + exponent
    if leading < -1022:
        fraction = nearest_even(significand, -1074 - exponent)
        return (sign << 63) | fraction
    rounding_exponent = leading - 52
    rounded = nearest_even(significand, rounding_exponent - exponent)
    if rounded == 1 << 53:
        rounded >>= 1
        leading += 1
    if leading > 1023:
        return (sign << 63) | INF
    return (sign << 63) | ((leading + 1023) << 52) | (rounded & FRACTION)


def binary(action, left, right):
    """Return exact RNE binary64 add(1), sub(2), or mul(3) word."""
    if action not in (1, 2, 3):
        raise ValueError("action must be add=1, sub=2, or mul=3")
    sa, ka, ma, ea = decode(left)
    sb, kb, mb, eb = decode(right)
    if ka == "nan" or kb == "nan":
        return QNAN
    if action == 2:
        sb ^= 1
    if action in (1, 2):
        if ka == "infinity" and kb == "infinity":
            return QNAN if sa != sb else (sa << 63) | INF
        if ka == "infinity":
            return (sa << 63) | INF
        if kb == "infinity":
            return (sb << 63) | INF
        common = min(ea, eb)
        a = ma << (ea - common)
        b = mb << (eb - common)
        exact = (-a if sa else a) + (-b if sb else b)
        if exact == 0:
            return SIGN if ma == mb == 0 and sa == sb == 1 else 0
        return encode(int(exact < 0), abs(exact), common)
    sign = sa ^ sb
    if ka == "infinity" or kb == "infinity":
        if (ka == "finite" and ma == 0) or (kb == "finite" and mb == 0):
            return QNAN
        return (sign << 63) | INF
    return encode(sign, ma * mb, ea + eb)
