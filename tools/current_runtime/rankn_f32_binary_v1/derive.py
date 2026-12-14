"""Exact source specialization of existing HIA loops for F32 binary operations.

This is an authoring and source-admission helper. Runtime tensor arithmetic is
performed by the emitted HIA functions; this module never computes tensors.
"""

NAMES = (
    ("command", "previous_command"),
    ("rankn_i64_default_emit_response", "emit_response"),
    ("rankn_i64_default_command", "command"),
    ("rankn_i64_binary_admit", "admit"),
    ("rankn_i64_binary_available", "available"),
    ("rankn_i64_default_store", "store"),
    ("rankn_i64_default_fill", "fill"),
    ("rankn_i64_default_tensor", "tensor"),
    ("rankn_i64_default_byte_stride", "byte_stride"),
    ("rankn_i64_default_operand_compare", "operand_compare"),
    ("rankn_i64_default_compare", "compare"),
    ("rankn_i64_default_permutation", "permutation"),
    ("rankn_i64_default_reorder", "reorder"),
    ("rankn_i64_default_layout", "layout"),
)
ADDED = tuple("rankn_f32_binary_" + suffix for _, suffix in NAMES)


def replace_once(raw, old, new):
    if raw.count(old) != 1:
        raise ValueError("one complete fixed specialization site: " + repr(old))
    return raw.replace(old, new, 1)


def derive(parent):
    mapping = {old: "rankn_f32_binary_" + suffix for old, suffix in NAMES}
    result = {}
    for old, suffix in NAMES:
        name = mapping[old]
        raw = replace_once(parent[old], ("fn " + old + "(").encode(), ("fn " + name + "(").encode())
        if suffix == "previous_command":
            result[name] = raw
            continue
        for source, destination in mapping.items():
            raw = raw.replace(('"function":"' + source + '"').encode(),
                              ('"function":"' + destination + '"').encode())
        if suffix == "emit_response":
            raw = replace_once(raw, b'const() {"value":150}', b'const() {"value":164}')
        elif suffix == "admit":
            raw = replace_once(raw, b'i64_dtype:u64 = const() {"value":2}',
                               b'f32_dtype:u64 = const() {"value":0}')
            raw = replace_once(raw, b'compare.eq(dtype,i64_dtype)', b'compare.eq(dtype,f32_dtype)')
            raw = replace_once(raw, b'branch admitted accepted() format(s)',
                               b'branch admitted accepted(s,node) format(s)')
            raw = replace_once(raw,
                               b'block accepted()\n  one:u64 = const() {"value":1}\n  ret(one)',
                               b'block accepted(ac_s:mutbuf,ac_node:u64)\n'
                               b'  views_admitted:u64 = call(ac_s,ac_node) {"function":"rankn_views_admit"}\n'
                               b'  ret(views_admitted)')
        elif suffix in ("available", "store", "fill"):
            raw = replace_once(raw, b'width:u64 = const() {"value":8}',
                               b'width:u64 = const() {"value":4}')
            if suffix == "fill":
                raw = replace_once(raw, b'call(el_s,left_at) {"function":"getw"}',
                                   b'call(el_s,left_at,width) {"function":"typed_load"}')
                raw = replace_once(raw, b'call(el_s,right_at) {"function":"getw"}',
                                   b'call(el_s,right_at,width) {"function":"typed_load"}')
                raw = replace_once(raw, b'"function":"rankn_i64_binary_combine"',
                                   b'"function":"scalar_binary"')
        elif suffix == "tensor":
            raw = replace_once(raw, b'dtype:u64 = const() {"value":2}',
                               b'dtype:u64 = const() {"value":0}')
        elif suffix == "byte_stride":
            raw = replace_once(raw, b'eight:u64 = const() {"value":8}',
                               b'four:u64 = const() {"value":4}')
            raw = replace_once(raw, b'int.mul.wrap(elements,eight)', b'int.mul.wrap(elements,four)')
        result[name] = raw
    return result


def dispatch(parent):
    raw = replace_once(parent["command"], b'const() {"value":163}', b'const() {"value":164}')
    raw = replace_once(raw, b'"function":"rankn_fill_command"', b'"function":"rankn_f32_binary_command"')
    return replace_once(raw, b'"function":"rankn_fill_previous_command"',
                        b'"function":"rankn_f32_binary_previous_command"')
