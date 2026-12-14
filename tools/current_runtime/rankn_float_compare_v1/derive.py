"""Specialize the existing typed tensor plumbing for Bool comparison outputs.

The scalar comparison is independent HIA source. Only the surrounding protocol,
broadcast iteration, checked storage access and ownership paths are derived.
"""

ADDED = ("rankn_float_compare_previous_command", "rankn_float_compare_combine", *(
    "rankn_" + dtype + "_compare_" + suffix
    for dtype in ("f32", "f64")
    for suffix in ("emit_response", "command", "tensor", "fill", "layout", "reorder")
))


def specialize(original):
    result = {}

    def renamed(name, old):
        raw = original[old]
        assert raw.count(("fn " + old + "(").encode()) == 1
        return raw.replace(("fn " + old + "(").encode(), ("fn " + name + "(").encode(), 1)

    def replace(raw, before, after):
        assert before in raw, before
        return raw.replace(before, after)

    for dtype, opcode, sign, infinity, mask, scalar in (
        ("f32", 171, 0x80000000, 0x7f800000, 0xffffffff, "scalar_binary"),
        ("f64", 172, 0x8000000000000000, 0x7ff0000000000000, 0xffffffffffffffff, "f64_scalar_binary"),
    ):
        prefix = "rankn_" + dtype + "_compare_"
        binary = "rankn_" + dtype + "_binary_"
        name = prefix + "emit_response"
        result[name] = replace(renamed(name, "rankn_i64_compare_emit_response"),
                               b'{"value":153}', ('{"value":' + str(opcode) + '}').encode())
        name = prefix + "command"
        raw = renamed(name, "rankn_i64_compare_command")
        for suffix in ("tensor", "emit_response"):
            raw = replace(raw, ('"rankn_i64_compare_' + suffix + '"').encode(),
                          ('"' + prefix + suffix + '"').encode())
        result[name] = raw
        name = prefix + "tensor"
        raw = renamed(name, "rankn_i64_compare_tensor")
        raw = replace(raw, b'"rankn_i64_binary_admit"', ('"' + binary + 'admit"').encode())
        for suffix in ("layout", "fill"):
            raw = replace(raw, ('"rankn_i64_compare_' + suffix + '"').encode(),
                          ('"' + prefix + suffix + '"').encode())
        result[name] = raw
        name = prefix + "fill"
        raw = renamed(name, binary + "fill")
        raw = replace(raw, ('"' + binary + 'store"').encode(), b'"rankn_i64_compare_store"')
        before = ('  combined:u64 = call(el_action,left_word,right_word) {"function":"' + scalar + '"}').encode()
        after = (f'  float_sign:u64 = const() {{"value":{sign}}}\n'
                 f'  float_infinity:u64 = const() {{"value":{infinity}}}\n'
                 f'  float_mask:u64 = const() {{"value":{mask}}}\n'
                 '  combined:u64 = call(el_action,left_word,right_word,float_sign,float_infinity,float_mask) '
                 '{"function":"rankn_float_compare_combine"}').encode()
        result[name] = replace(raw, before, after)
        name = prefix + "layout"
        raw = renamed(name, binary + "layout")
        result[name] = replace(raw, ('"' + binary + 'reorder"').encode(),
                              ('"' + prefix + 'reorder"').encode())
        name = prefix + "reorder"
        raw = renamed(name, binary + "reorder")
        result[name] = replace(raw, b'"rankn_i64_default_permuted_strides"',
                              b'"rankn_i64_compare_permuted_strides"')
    return result
