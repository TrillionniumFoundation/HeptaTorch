"""Whole-body literal specialization of native F32 plumbing to F16/BF16.

The constructor's existing dtype5/dtype6 and two-byte load contract is used.
All shape metadata remains eight bytes. Only element byte strides and loaded
element words have width two. IEEE comparisons execute in the parent HIA
rankn_float_compare_combine, with the exact half-format sign/infinity/mask.
"""
LAYOUT = {
    "rankn_f32_binary_byte_stride": "rankn_half_compare_byte_stride",
    "rankn_f32_binary_compare": "rankn_half_compare_axis_compare",
    "rankn_f32_binary_layout": "rankn_half_compare_binary_layout",
    "rankn_f32_binary_operand_compare": "rankn_half_compare_operand_compare",
    "rankn_f32_binary_permutation": "rankn_half_compare_permutation",
    "rankn_f32_binary_reorder": "rankn_half_compare_binary_reorder",
    "rankn_f32_compare_layout": "rankn_half_compare_layout",
    "rankn_f32_compare_reorder": "rankn_half_compare_reorder",
}
ADDED = ("rankn_half_compare_previous_command", "rankn_half_compare_available",
         *LAYOUT.values(), *("rankn_" + dtype + "_compare_" + suffix
           for dtype in ("f16", "bf16")
           for suffix in ("admit", "emit_response", "command", "tensor", "fill")))


def specialize(original):
    result = {}

    def renamed(name, old):
        raw = original[old]
        header = ("fn " + old + "(").encode()
        assert raw.count(header) == 1, old
        return raw.replace(header, ("fn " + name + "(").encode(), 1)

    def replace(raw, before, after, count=1):
        assert raw.count(before) == count, (before, raw.count(before), count)
        return raw.replace(before, after)

    for old, name in LAYOUT.items():
        raw = original[old]
        for before, after in LAYOUT.items():
            raw = raw.replace(before.encode(), after.encode())
        if old == "rankn_f32_binary_byte_stride":
            raw = replace(raw, b'four:u64 = const() {"value":4}', b'four:u64 = const() {"value":2}')
        result[name] = raw
    available = "rankn_half_compare_available"
    result[available] = replace(renamed(available, "rankn_f32_binary_available"),
        b'width:u64 = const() {"value":4}', b'width:u64 = const() {"value":2}')
    for dtype, code, opcode, infinity in (("f16", 5, 177, 0x7c00), ("bf16", 6, 178, 0x7f80)):
        prefix = "rankn_" + dtype + "_compare_"
        name = prefix + "admit"
        result[name] = replace(renamed(name, "rankn_f32_binary_admit"),
            b'f32_dtype:u64 = const() {"value":0}',
            ('f32_dtype:u64 = const() {"value":' + str(code) + '}').encode())
        name = prefix + "emit_response"
        result[name] = replace(renamed(name, "rankn_f32_compare_emit_response"),
            b'{"value":171}', ('{"value":' + str(opcode) + '}').encode())
        name = prefix + "command"
        raw = renamed(name, "rankn_f32_compare_command")
        for suffix in ("tensor", "emit_response"):
            raw = replace(raw, ("rankn_f32_compare_" + suffix).encode(), (prefix + suffix).encode(), 2 if suffix == "emit_response" else 1)
        result[name] = raw
        name = prefix + "tensor"
        raw = renamed(name, "rankn_f32_compare_tensor")
        raw = replace(raw, b"rankn_f32_binary_admit", (prefix + "admit").encode(), 2)
        raw = replace(raw, b"rankn_f32_compare_fill", (prefix + "fill").encode())
        raw = replace(raw, b"rankn_f32_compare_layout", b"rankn_half_compare_layout")
        result[name] = raw
        name = prefix + "fill"
        raw = renamed(name, "rankn_f32_compare_fill")
        raw = replace(raw, b"rankn_f32_binary_available", available.encode(), 2)
        raw = replace(raw, b'width:u64 = const() {"value":4}', b'width:u64 = const() {"value":2}')
        raw = replace(raw, b'float_sign:u64 = const() {"value":2147483648}', b'float_sign:u64 = const() {"value":32768}')
        raw = replace(raw, b'float_infinity:u64 = const() {"value":2139095040}',
            ('float_infinity:u64 = const() {"value":' + str(infinity) + '}').encode())
        raw = replace(raw, b'float_mask:u64 = const() {"value":4294967295}', b'float_mask:u64 = const() {"value":65535}')
        result[name] = raw
    assert set(result) == set(ADDED) - {"rankn_half_compare_previous_command"}
    return result
