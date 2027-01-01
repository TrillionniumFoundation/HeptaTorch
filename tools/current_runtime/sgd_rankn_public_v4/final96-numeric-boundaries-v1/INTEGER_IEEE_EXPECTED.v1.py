"""Exact-integer IEEE expected values, never installed as HIA callees.

All finite arithmetic is an integer times a power of two.  round_pack performs
round-to-nearest, ties-to-even exactly once.  NaN payload ordering is the
explicit source-owned SGD policy; it is not a claim about every IEEE library.
"""
FORMATS = {
    "f16": (5, 10, 15), "bf16": (8, 7, 127),
    "f32": (8, 23, 127), "f64": (11, 52, 1023),
}
MASK64 = (1 << 64) - 1

def fields(fmt):
    eb, fb, bias = FORMATS[fmt]
    width = 1 + eb + fb
    return eb, fb, bias, 1 << (width - 1), ((1 << eb) - 1) << fb, (1 << fb) - 1, 1 << (fb - 1)

def decode(word, fmt):
    eb, fb, bias, signbit, inf, fraction_mask, quiet = fields(fmt)
    assert type(word) is int and 0 <= word < (signbit << 1)
    sign = int(bool(word & signbit))
    exponent = (word & inf) >> fb
    fraction = word & fraction_mask
    if exponent == (1 << eb) - 1:
        return ("nan" if fraction else "inf", sign, fraction, None)
    if exponent:
        return ("finite", sign, (1 << fb) | fraction, exponent - bias - fb)
    return ("finite", sign, fraction, 1 - bias - fb)

def is_nan(word, fmt):
    return decode(word, fmt)[0] == "nan"

def quiet_nan(word, fmt):
    assert is_nan(word, fmt)
    return word | fields(fmt)[6]

def indefinite(fmt):
    _, _, _, signbit, inf, _, quiet = fields(fmt)
    return signbit | inf | quiet

def nearest_even(integer, discarded_bits):
    assert integer >= 0
    if discarded_bits <= 0:
        return integer << -discarded_bits
    quotient, remainder = divmod(integer, 1 << discarded_bits)
    half = 1 << (discarded_bits - 1)
    return quotient + int(remainder > half or (remainder == half and quotient & 1))

def round_pack(sign, integer, exponent, fmt):
    """Return RNE of (-1)^sign * integer * 2^exponent, including gradual underflow."""
    assert sign in (0, 1) and type(integer) is int and integer >= 0 and type(exponent) is int
    eb, fb, bias, signbit, inf, fraction_mask, quiet = fields(fmt)
    sign_word = signbit if sign else 0
    if not integer:
        return sign_word
    top = integer.bit_length() - 1 + exponent
    quantum = max(top - fb, 1 - bias - fb)
    rounded = nearest_even(integer, quantum - exponent)
    if not rounded:
        return sign_word
    if rounded >= (1 << (fb + 1)):
        assert rounded == (1 << (fb + 1))
        rounded >>= 1
        quantum += 1
    if rounded < (1 << fb):
        assert quantum == 1 - bias - fb
        return sign_word | rounded
    biased = quantum + fb + bias
    if biased >= (1 << eb) - 1:
        return sign_word | inf
    assert 1 <= biased < (1 << eb) - 1
    return sign_word | (biased << fb) | (rounded & fraction_mask)

def signed_sum(terms, fmt, zero_sign=0):
    assert terms and all(n >= 0 and s in (0, 1) for s, n, e in terms)
    exponent = min(e for s, n, e in terms)
    total = sum((-n if s else n) << (e - exponent) for s, n, e in terms)
    return round_pack(int(total < 0) if total else zero_sign, abs(total), exponent, fmt)

def mul(left, right, fmt):
    a, b = decode(left, fmt), decode(right, fmt)
    for word, d in ((left, a), (right, b)):
        if d[0] == "nan":
            return quiet_nan(word, fmt)
    sign = a[1] ^ b[1]
    inf = fields(fmt)[4]
    signbit = fields(fmt)[3]
    if a[0] == "inf" or b[0] == "inf":
        finite = b if a[0] == "inf" else a
        if finite[0] == "finite" and finite[2] == 0:
            return indefinite(fmt)
        return (signbit if sign else 0) | inf
    return round_pack(sign, a[2] * b[2], a[3] + b[3], fmt)

def add(left, right, fmt):
    a, b = decode(left, fmt), decode(right, fmt)
    for word, d in ((left, a), (right, b)):
        if d[0] == "nan":
            return quiet_nan(word, fmt)
    if a[0] == "inf" and b[0] == "inf":
        return left if a[1] == b[1] else indefinite(fmt)
    if a[0] == "inf":
        return left
    if b[0] == "inf":
        return right
    zero_sign = a[1] if not a[2] and not b[2] and a[1] == b[1] else 0
    return signed_sum([a[1:], b[1:]], fmt, zero_sign)

def fma(gradient, alpha, base, fmt):
    """Exact gradient*alpha+base; NaN precedence gradient, alpha, then base."""
    a, b, c = decode(gradient, fmt), decode(alpha, fmt), decode(base, fmt)
    for word, d in ((gradient, a), (alpha, b), (base, c)):
        if d[0] == "nan":
            return quiet_nan(word, fmt)
    product_sign = a[1] ^ b[1]
    inf, signbit = fields(fmt)[4], fields(fmt)[3]
    if a[0] == "inf" or b[0] == "inf":
        finite = b if a[0] == "inf" else a
        if finite[0] == "finite" and finite[2] == 0:
            return indefinite(fmt)
        if c[0] == "inf" and c[1] != product_sign:
            return indefinite(fmt)
        return (signbit if product_sign else 0) | inf
    if c[0] == "inf":
        return base
    product = a[2] * b[2]
    product_exponent = a[3] + b[3]
    zero_sign = product_sign if not product and not c[2] and product_sign == c[1] else 0
    return signed_sum([(product_sign, product, product_exponent), c[1:]], fmt, zero_sign)

def convert_finite(word, source, target):
    d = decode(word, source)
    if d[0] == "nan":
        raise ValueError("NaN conversion requires the caller's explicit payload policy")
    if d[0] == "inf":
        return (fields(target)[3] if d[1] else 0) | fields(target)[4]
    return round_pack(d[1], d[2], d[3], target)

def to_f32(word, source):
    if source == "f32":
        return word
    if source == "bf16":
        assert 0 <= word <= 65535
        return word << 16
    assert source == "f16"
    d = decode(word, source)
    if d[0] == "nan":
        return (0x80000000 if d[1] else 0) | 0x7f800000 | (d[2] << 13) | 0x400000
    return convert_finite(word, source, "f32")

def from_f32(word, target, bf16_nan_word):
    assert 0 <= bf16_nan_word <= MASK64
    if target == "f32":
        return word
    d = decode(word, "f32")
    if d[0] == "nan":
        if target == "bf16":
            return bf16_nan_word
        assert target == "f16"
        return (0x8000 if d[1] else 0) | 0x7c00 | ((d[2] >> 13) | 0x200)
    assert target in ("f16", "bf16")
    return convert_finite(word, "f32", target)

def legacy229(parameter, gradient, alpha_f32, fmt, vector):
    assert fmt in ("f16", "bf16")
    p, g = to_f32(parameter, fmt), to_f32(gradient, fmt)
    if vector:
        return from_f32(fma(g, alpha_f32, p, "f32"), fmt, 65535)
    product = mul(g, alpha_f32, "f32")
    rounded_product = from_f32(product, fmt, 32704)
    return from_f32(add(p, to_f32(rounded_product, fmt), "f32"), fmt, 32704)

def gradient_value(gradient, parameter, decay, maximize, has_decay, fmt):
    flipped = gradient ^ fields(fmt)[3] if maximize else gradient
    return fma(parameter, decay, flipped, fmt) if has_decay else flipped

def nan_tail(dtype, alpha, count, index, computed, enabled):
    assert dtype in (0, 4) and all(0 <= x <= MASK64 for x in (alpha, count, index, computed, enabled))
    fmt = "f32" if dtype == 0 else "f64"
    tail = count % (16 if dtype == 0 else 8)
    in_tail = index >= count - tail
    if dtype == 0:
        residue = count % 4
        order = index < count - residue or (residue == 3 and index == ((count - 1) & MASK64))
    else:
        order = tail >= 2
    return quiet_nan(alpha, fmt) if enabled and is_nan(alpha, fmt) and in_tail and order else computed

def readable(word, dtype):
    return int(dtype in (5, 6) and 0 <= word <= 65535)

def checked_alpha(word, dtype):
    limit = {5:0x477fe000, 6:0x7f7f0000}.get(dtype)
    return int(limit is not None and 0 <= word <= 0xffffffff and (word & 0x7fffffff) <= limit)

def selfcheck():
    """Known bit identities chosen before HIA observations; no floating host arithmetic."""
    rows = []
    def check(label, got, wanted):
        assert got == wanted, (label, hex(got), hex(wanted))
        rows.append({"label":label, "actual_hex":hex(got), "expected_hex":hex(wanted)})
    for fmt, (eb, fb, bias) in FORMATS.items():
        sb, inf, quiet = fields(fmt)[3], fields(fmt)[4], fields(fmt)[6]
        one, half, two = bias << fb, (bias - 1) << fb, (bias + 1) << fb
        min_normal = 1 << fb
        max_finite = inf - 1
        check(fmt+"/one-times-one", mul(one, one, fmt), one)
        check(fmt+"/negative-zero-times-one", mul(sb, one, fmt), sb)
        check(fmt+"/negative-zero-plus-negative-zero", add(sb, sb, fmt), sb)
        check(fmt+"/opposite-zeros", add(sb, 0, fmt), 0)
        check(fmt+"/smallest-subnormal-half-tie", mul(1, half, fmt), 0)
        check(fmt+"/negative-smallest-subnormal-half-tie", mul(sb | 1, half, fmt), sb)
        check(fmt+"/three-subnormals-half-even", mul(3, half, fmt), 2)
        check(fmt+"/largest-subnormal-plus-one", add(min_normal - 1, 1, fmt), min_normal)
        check(fmt+"/largest-finite-times-two", mul(max_finite, two, fmt), inf)
        check(fmt+"/invalid-infinity-times-zero", mul(inf, 0, fmt), indefinite(fmt))
        check(fmt+"/opposed-infinities", add(inf, sb | inf, fmt), indefinite(fmt))
        check(fmt+"/fused-exact-cancellation", fma(one, one, sb | one, fmt), 0)
        check(fmt+"/fused-negative-zero", fma(sb, one, sb, fmt), sb)
        check(fmt+"/fused-gradient-nan-priority", fma(inf | 1, inf | quiet | 2, one, fmt), inf | quiet | 1)
        check(fmt+"/fused-alpha-nan-priority", fma(one, sb | inf | 1, inf | quiet | 2, fmt), sb | inf | quiet | 1)
        check(fmt+"/fused-base-nan", fma(one, one, sb | inf | 1, fmt), sb | inf | quiet | 1)
    check("f16/widen-smallest", to_f32(1, "f16"), 0x33800000)
    check("f16/widen-signaling", to_f32(0xfc01, "f16"), 0xffc02000)
    check("bf16/widen-signaling-kept", to_f32(0x7f81, "bf16"), 0x7f810000)
    check("f16/narrow-one", from_f32(0x3f800000, "f16", 0), 0x3c00)
    check("f16/narrow-half-subnormal-tie", from_f32(0x33000000, "f16", 0), 0)
    check("bf16/caller-nan-policy", from_f32(0xff800001, "bf16", 65535), 65535)
    check("f16/readable-infinity", readable(0x7c00, 5), 1)
    check("f16/alpha-max", checked_alpha(0x477fe000, 5), 1)
    check("f16/alpha-above-max", checked_alpha(0x477fe001, 5), 0)
    check("bf16/alpha-infinity", checked_alpha(0x7f800000, 6), 0)
    check("guard/dtype-does-not-alias", checked_alpha(0, 0), 0)
    return rows
