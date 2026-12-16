"""Independent exact binary64 operations and bounded high-precision forwards.

These routines are an offline mathematical diagnostic, never a native kernel
or a substitute for the retained actual-Torch strict comparison.
"""
from decimal import Decimal, localcontext
from fractions import Fraction
import struct

SIGN = 1 << 63
MASK = (1 << 64) - 1
INF = 0x7ff0000000000000
NAN = 0x7ff8000000000000
ONE = 0x3ff0000000000000


def classification(word):
    exponent = word & INF
    return ('nan' if word & ((1 << 52) - 1) else 'infinity') if exponent == INF else ('zero' if word & ~SIGN == 0 else 'finite')


def word_float(word):
    return struct.unpack('<d', struct.pack('<Q', word))[0]


def float_word(value):
    return struct.unpack('<Q', struct.pack('<d', value))[0]


def rational(word):
    if classification(word) not in ('finite', 'zero'):
        raise ValueError('finite rational required')
    exponent = (word >> 52) & 2047
    mantissa = word & ((1 << 52) - 1)
    if exponent:
        mantissa |= 1 << 52
    power = exponent - 1075 if exponent else -1074
    value = Fraction(mantissa << power, 1) if power >= 0 else Fraction(mantissa, 1 << -power)
    return -value if word & SIGN else value


def round_rational(value, zero_sign=0):
    value = Fraction(value)
    if not value:
        return zero_sign & SIGN
    sign = SIGN if value < 0 else 0
    value = abs(value)
    numerator, denominator = value.numerator, value.denominator
    exponent = numerator.bit_length() - denominator.bit_length()
    if (numerator < denominator << exponent) if exponent >= 0 else (numerator << -exponent < denominator):
        exponent -= 1
    if exponent > 1023:
        return sign | INF
    power = max(exponent, -1022) - 52
    n, d = (numerator << -power, denominator) if power < 0 else (numerator, denominator << power)
    q, r = divmod(n, d)
    if 2 * r > d or (2 * r == d and q & 1):
        q += 1
    if exponent < -1022:
        return sign | q
    if q == 1 << 53:
        q >>= 1
        exponent += 1
    if exponent > 1023:
        return sign | INF
    return sign | ((exponent + 1023) << 52) | (q - (1 << 52))


def quiet(*words):
    return next((word | (1 << 51) for word in words if classification(word) == 'nan'), NAN)


def add(a, b):
    ac, bc = classification(a), classification(b)
    if 'nan' in (ac, bc):
        return quiet(a, b)
    if ac == bc == 'infinity':
        return a if (a ^ b) & SIGN == 0 else NAN
    if ac == 'infinity':
        return a
    if bc == 'infinity':
        return b
    return round_rational(rational(a) + rational(b), (a & b) & SIGN)


def sub(a, b):
    return add(a, b ^ SIGN)


def mul(a, b):
    ac, bc = classification(a), classification(b)
    sign = (a ^ b) & SIGN
    if 'nan' in (ac, bc):
        return quiet(a, b)
    if 'infinity' in (ac, bc):
        return NAN if 'zero' in (ac, bc) else sign | INF
    return round_rational(rational(a) * rational(b), sign)


def div(a, b):
    ac, bc = classification(a), classification(b)
    sign = (a ^ b) & SIGN
    if 'nan' in (ac, bc):
        return quiet(a, b)
    if ac == bc and ac in ('infinity', 'zero'):
        return NAN
    if ac == 'infinity' or bc == 'zero':
        return sign | INF
    if ac == 'zero' or bc == 'infinity':
        return sign
    return round_rational(rational(a) / rational(b), sign)


def fma(a, b, c):
    classes = [classification(word) for word in (a, b, c)]
    if 'nan' in classes:
        return quiet(a, b, c)
    if 'infinity' in classes[:2]:
        if 'zero' in classes[:2]:
            return NAN
        product = ((a ^ b) & SIGN) | INF
        return add(product, c)
    if classes[2] == 'infinity':
        return c
    product = rational(a) * rational(b)
    result = product + rational(c)
    zero_sign = ((a ^ b) & c) & SIGN if not product and classification(c) == 'zero' else 0
    return round_rational(result, zero_sign)


def vjp(operation, gradient, input_word, output_word):
    if operation == 12:
        return mul(gradient, output_word)
    if operation == 13:
        return div(gradient, input_word)
    if operation == 14:
        return mul(mul(gradient, sub(ONE, output_word)), output_word)
    if operation == 15:
        return mul(gradient, fma(output_word ^ SIGN, output_word, ONE))
    raise ValueError('unsupported mathematical operation')


def equivalent(actual, expected):
    ac, ec = classification(actual), classification(expected)
    return ac == ec == 'nan' or actual == expected


def ordered(word):
    return ~word & MASK if word & SIGN else word | SIGN


def finite_ulp(actual, expected):
    return abs(ordered(actual) - ordered(expected)) if classification(actual) in ('finite', 'zero') and classification(expected) in ('finite', 'zero') else None


def forward_word(operation, word, precision):
    kind = classification(word)
    negative = bool(word & SIGN)
    if kind == 'nan':
        return quiet(word)
    if kind == 'infinity':
        if operation == 12:
            return 0 if negative else INF
        if operation == 13:
            return NAN if negative else INF
        if operation == 14:
            return 0 if negative else ONE
        if operation == 15:
            return (SIGN if negative else 0) | ONE
    x = word_float(word)
    if operation == 12 and x > 710:
        return INF
    if operation == 12 and x < -746:
        return 0
    if operation == 13:
        if kind == 'zero':
            return SIGN | INF
        if negative:
            return NAN
    if operation == 14 and abs(x) >= 746:
        return 0 if negative else ONE
    if operation == 15:
        if abs(x) >= 20:
            return (SIGN if negative else 0) | ONE
        if abs(x) < 2.0 ** -28:
            return word
    with localcontext() as context:
        context.prec = precision
        context.Emax = 999999999
        context.Emin = -999999999
        value = Decimal.from_float(x)
        if operation == 12:
            result = value.exp()
        elif operation == 13:
            result = value.ln()
        elif operation == 14:
            if value >= 0:
                result = 1 / (1 + (-value).exp())
            else:
                e = value.exp()
                result = e / (1 + e)
        elif operation == 15:
            e = (2 * abs(value)).exp()
            result = (e - 1) / (e + 1)
            if negative:
                result = -result
        else:
            raise ValueError('unsupported mathematical forward')
        return float_word(float(result))


def forward_check(operation, source, actual):
    low, high = [forward_word(operation, source, precision) for precision in (80, 180)]
    stable = equivalent(low, high)
    kinds = classification(actual), classification(high)
    ulp = finite_ulp(actual, high)
    accepted = stable and (kinds == ('nan', 'nan') or actual == high
        or (kinds == ('finite', 'finite') and ulp <= 2))
    return dict(input_word=f'{source:016x}', actual_word=f'{actual:016x}',
        precision80_word=f'{low:016x}', precision180_word=f'{high:016x}',
        both_precisions_agree=stable, accepted=accepted, ulp_distance=ulp,
        actual_class=kinds[0], high_precision_class=kinds[1])


def fraction_json(value):
    value = Fraction(value)
    return dict(numerator=str(value.numerator), denominator=str(value.denominator))
