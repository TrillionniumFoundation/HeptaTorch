#!/usr/bin/env python3
"""Independent integer IEEE16/C-order oracle for the fixed213 successor scope."""
SCOPE = "overlap_noncontiguous213"
OPCODE = 213
NEW_INDICES = (7, 8, 19, 20)
ADDED = frozenset(NEW_INDICES)
FUNCTIONS = 1994
SOURCE_SHA = "dc0c943867bd784a528a4b2079d6397ab92597104eae01f212650260af6fce5b"
NATIVE_SHA = "34a7855682c38623b6977f89a17f84bd8e9e1754b75225bc9f9b18de879ff07d"
BUILD_READER = "tests/typed_view_vjp_geometry_common_v1/build_binding.py"
BUILD_READER_SHA = "4874c82cc3bea6a7b41f1941a0dd64e0b1b06b5dd4b57f8b96042a90902830f3"
KINDS = {7: "view_equal_strides", 8: "base_noncontiguous",
         19: "view_equal_strides", 20: "base_noncontiguous"}
def need(ok, message):
    if not ok:
        raise ValueError(message)

def supported(spec):
    if spec["index"] in ADDED:
        need(spec["kind"] == KINDS[spec["index"]]
             and spec["implementation_domain"] == "unsupported"
             and spec["base"]["dtype"] == (5 if spec["index"] < 12 else 6),
             "exact four additional213 recipes;original labels remain intact")
        return True
    return spec["implementation_domain"] == "supported"

def _parts(word, fraction, exponent):
    mask = (1 << fraction) - 1
    fraction_value = word & mask
    exp = (word >> fraction) & ((1 << exponent) - 1)
    sign = word >> (fraction + exponent)
    if exp == (1 << exponent) - 1:
        return ("nan" if fraction_value else "inf"), sign, 0
    magnitude = fraction_value if exp == 0 else ((1 << fraction) + fraction_value) << (exp - 1)
    return "finite", sign, -magnitude if sign else magnitude

def _round_units(value, fraction, exponent, negative_zero=False):
    """RNE using exact integers in units of the target's least subnormal."""
    sign = int(value < 0 or (value == 0 and negative_zero))
    sign_word = sign << (fraction + exponent)
    value = abs(value)
    if value < (1 << fraction):
        return sign_word | value
    shift = value.bit_length() - 1 - fraction
    significand = value >> shift
    if shift:
        remainder = value - (significand << shift)
        midpoint = 1 << (shift - 1)
        significand += int(remainder > midpoint or (remainder == midpoint and significand & 1))
    exp = shift + 1
    if significand == 1 << (fraction + 1):
        significand >>= 1
        exp += 1
    if exp >= (1 << exponent) - 1:
        return sign_word | (((1 << exponent) - 1) << fraction)
    return sign_word | (exp << fraction) | (significand - (1 << fraction))

def ordered_add(accumulator, incoming, dtype):
    """Typed multiply-by-one then ordered add,including the actual F32 rounding step.

    IEEE values are decoded to exact integer subnormal units. No host floating
    arithmetic,Torch,HIA executor or precomputed output is used.
    """
    need(dtype in (5, 6) and 0 <= accumulator <= 65535 and 0 <= incoming <= 65535,
         "Half/BF16 raw scalar inputs")
    fraction, exponent = (10, 5) if dtype == 5 else (7, 8)
    infinity = ((1 << exponent) - 1) << fraction
    quiet_nan = infinity | (1 << (fraction - 1))
    ka, sa, va = _parts(accumulator, fraction, exponent)
    kb, sb, vb = _parts(incoming, fraction, exponent)
    # Multiplication by positive one quiets/canonicalizes an incoming NaN.
    if kb == "nan":
        incoming = ((sb << 15) | quiet_nan) if dtype == 5 else quiet_nan
        kb, sb, vb = _parts(incoming, fraction, exponent)
    if ka == "nan" or kb == "nan":
        if dtype == 6:
            return quiet_nan
        chosen_sign = sa if ka == "nan" else sb
        return (chosen_sign << 15) | quiet_nan
    if ka == kb == "inf" and sa != sb:
        return (0x8000 | quiet_nan) if dtype == 5 else quiet_nan
    if ka == "inf":
        return (sa << 15) | infinity
    if kb == "inf":
        return (sb << 15) | infinity
    exact = va + vb
    negative_zero = va == vb == 0 and sa == sb == 1
    # F16 minsub=2^-24;BF16 minsub=2^-133;F32 minsub=2^-149.
    unit_shift = 125 if dtype == 5 else 16
    word32 = _round_units(exact << unit_shift, 23, 8, negative_zero)
    kind32, sign32, units32 = _parts(word32, 23, 8)
    if kind32 == "inf":
        return (sign32 << 15) | infinity
    need(kind32 == "finite" and units32 % (1 << unit_shift) == 0,
         "complete exactly scaled F32 finite rounding result")
    return _round_units(units32 // (1 << unit_shift), fraction, exponent,
                        units32 == 0 and sign32 == 1)

def project(spec, reference):
    import integer_geometry_v2 as geometry
    old = geometry.project(spec)
    if spec["index"] not in ADDED:
        return old
    need(supported(spec), "fixed213 accepted extension")
    base, view, seed = spec["base"], spec["view"], spec["seed"]
    base_raw, base_addresses = geometry.validate_descriptor(base, "213 full base")
    seed_raw, seed_addresses = geometry.validate_descriptor(seed, "213 full seed")
    view_addresses = geometry.checked_layout(view["shape"], view["strides"],
        2 * view["storage_offset_elements"], 2, len(base_raw), "213 full view")
    need(base["dtype"] == seed["dtype"] and seed["shape"] == view["shape"]
         and not spec["seed_alias"] and len(base_addresses) == len(set(base_addresses))
         and len(seed_addresses) == len(view_addresses),
         "exact nonoverlapping base and independent matching seed")
    positions = {address: index for index, address in enumerate(base_addresses)}
    need(all(address in positions for address in view_addresses), "complete view containment")
    result = [0] * len(base_addresses)
    selected = []
    overlap = spec["kind"] == "view_equal_strides"
    if overlap:
        need(geometry.contiguous(base["shape"], base["strides"])
             and all(size <= 1 or stride > 0 for size, stride in zip(view["shape"], view["strides"])),
             "positive-stride overlap with canonical base")
    else:
        need(len(set(view_addresses)) == len(view_addresses), "injective noncanonical geometry")
    for address, seed_address in zip(view_addresses, seed_addresses):
        position = positions[address]
        word = int.from_bytes(seed_raw[seed_address:seed_address + 2], "little")
        result[position] = ordered_add(result[position], word, base["dtype"]) if overlap else word
        selected.append(position)
    chosen = set(selected)
    return dict(base_logical_addresses_bytes=base_addresses,
        view_logical_addresses_bytes=view_addresses, seed_logical_addresses_bytes=seed_addresses,
        base_storage_offset_bytes=2 * base["storage_offset_elements"],
        selected_base_logical_indices=selected,
        zero_base_logical_indices=[i for i in range(len(base_addresses)) if i not in chosen],
        numerical_expected=b"".join(word.to_bytes(2, "little") for word in result).hex(),
        expected_dtype=geometry.DTYPE_NAMES[base["dtype"]], expected_shape=base["shape"],
        normalized_export_strides=geometry.canonical_strides(base["shape"]),
        scope="fixed213 ordered typed C scatter-add or injective noncanonical projection")
