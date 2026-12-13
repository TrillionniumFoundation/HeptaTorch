"""Exact source authoring for checked F32/F64 unary tensor operations.

The emitted HIA performs all numerical work. This module only constructs and
checks complete source bodies against the frozen parent.
"""

SUFFIXES = ("previous_command", "emit_response", "command", "tensor", "fill", "value")
ADDED = tuple("rankn_" + dtype + "_unary_" + suffix
              for dtype in ("f32", "f64") for suffix in SUFFIXES)


def once(raw, old, new):
    if raw.count(old) != 1:
        raise ValueError("one exact unary specialization site: " + repr(old))
    return raw.replace(old, new, 1)


def route(raw, old_opcode, opcode, old_prefix, prefix):
    raw = once(raw, ('const() {"value":' + str(old_opcode) + '}').encode(),
               ('const() {"value":' + str(opcode) + '}').encode())
    for suffix in ("command", "previous_command"):
        raw = once(raw, ('"function":"' + old_prefix + suffix + '"').encode(),
                   ('"function":"' + prefix + suffix + '"').encode())
    return raw


def value(dtype):
    bits = 32 if dtype == "f32" else 64
    sign = 1 << (bits - 1)
    magnitude = sign - 1
    infinity = 0x7f800000 if bits == 32 else 0x7ff0000000000000
    unit = 0x3f800000 if bits == 32 else 0x3ff0000000000000
    return f'''fn rankn_{dtype}_unary_value(action:u64,word:u64) -> (u64) effects(read,write,trap) entry(start)
block start(action:u64,word:u64)
  sign_bit:u64 = const() {{"value":{sign}}}
  negated:u64 = bit.xor(word,sign_bit)
  one:u64 = const() {{"value":1}}
  is_neg:bool = compare.eq(action,one)
  branch is_neg negative(negated) absolute_gate(action,word,sign_bit)
block negative(ne_word:u64)
  ret(ne_word)
block absolute_gate(ag_action:u64,ag_word:u64,ag_sign:u64)
  magnitude_mask:u64 = const() {{"value":{magnitude}}}
  magnitude:u64 = bit.and(ag_word,magnitude_mask)
  two:u64 = const() {{"value":2}}
  is_abs:bool = compare.eq(ag_action,two)
  branch is_abs absolute(magnitude) signed_unit(ag_word,ag_sign,magnitude)
block absolute(ab_magnitude:u64)
  ret(ab_magnitude)
block signed_unit(su_word:u64,su_sign:u64,su_magnitude:u64)
  zero:u64 = const() {{"value":0}}
  infinity:u64 = const() {{"value":{infinity}}}
  positive_unit:u64 = const() {{"value":{unit}}}
  negative_unit:u64 = const() {{"value":{unit | sign}}}
  sign_word:u64 = bit.and(su_word,su_sign)
  is_negative:bool = compare.ne(sign_word,zero)
  unit:u64 = select(is_negative,negative_unit,positive_unit)
  is_zero:bool = compare.eq(su_magnitude,zero)
  is_nan:bool = compare.gt(su_magnitude,infinity)
  zero_result:bool = bool.or(is_zero,is_nan)
  result:u64 = select(zero_result,zero,unit)
  ret(result)
end
'''.encode()


def derive(parent):
    result = {}
    previous = parent["command"]
    for dtype, opcode in (("f32", 169), ("f64", 170)):
        prefix = "rankn_" + dtype + "_unary_"
        binary = "rankn_" + dtype + "_binary_"
        for suffix in SUFFIXES:
            name = prefix + suffix
            if suffix == "previous_command":
                raw = once(previous, b"fn command(", ("fn " + name + "(").encode())
            elif suffix == "value":
                raw = value(dtype)
            elif suffix == "tensor":
                raw = once(parent[binary + "tensor"], ("fn " + binary + "tensor(").encode(),
                           ("fn " + name + "(").encode())
                raw = once(raw, ('"function":"' + binary + 'fill"').encode(),
                           ('"function":"' + prefix + 'fill"').encode())
            else:
                raw = parent["rankn_i64_unary_" + suffix].replace(b"rankn_i64_unary_", prefix.encode())
                if suffix == "emit_response":
                    raw = once(raw, b'const() {"value":157}', ('const() {"value":' + str(opcode) + '}').encode())
                elif suffix == "command":
                    raw = once(raw, b'ac_four:u64 = const() {"value":4}', b'ac_three:u64 = const() {"value":3}')
                    raw = once(raw, b'compare.le(operation,ac_four)', b'compare.le(operation,ac_three)')
                elif suffix == "fill":
                    raw = once(raw, b'"function":"rankn_i64_binary_available"',
                               ('"function":"' + binary + 'available"').encode())
                    raw = once(raw, b'"function":"rankn_i64_default_store"',
                               ('"function":"' + binary + 'store"').encode())
                    if dtype == "f32":
                        raw = once(raw, b'width:u64 = const() {"value":8}', b'width:u64 = const() {"value":4}')
                    raw = once(raw, b'call(el_s,source_at) {"function":"getw"}',
                               b'call(el_s,source_at,width) {"function":"typed_load"}')
            result[name] = raw
        previous = route(previous, 166 if dtype == "f32" else 169, opcode,
                         "rankn_f64_division_" if dtype == "f32" else "rankn_f32_unary_", prefix)
    return result


def dispatch(parent):
    first = route(parent["command"], 166, 169, "rankn_f64_division_", "rankn_f32_unary_")
    return route(first, 169, 170, "rankn_f32_unary_", "rankn_f64_unary_")
