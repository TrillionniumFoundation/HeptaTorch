"""Exact whole-body specialization of frozen F32 binary1525 for binary64.

This is a source authoring/admission helper. Tensor values are computed only
by HIA. Geometry remains eight bytes; data width changes from four to eight.
"""

SUFFIXES = ("previous_command", "emit_response", "command", "admit", "available",
            "store", "fill", "tensor", "byte_stride", "operand_compare", "compare",
            "permutation", "reorder", "layout")
ADDED = tuple("rankn_f64_binary_" + suffix for suffix in SUFFIXES)


def replace_once(raw, old, new):
    if raw.count(old) != 1:
        raise ValueError("one complete fixed specialization site: " + repr(old))
    return raw.replace(old, new, 1)


def derive(parent):
    mapping = {"rankn_f32_binary_" + suffix: "rankn_f64_binary_" + suffix
               for suffix in SUFFIXES if suffix != "previous_command"}
    result = {}
    for suffix in SUFFIXES:
        old = "command" if suffix == "previous_command" else "rankn_f32_binary_" + suffix
        name = "rankn_f64_binary_" + suffix
        raw = replace_once(parent[old], ("fn " + old + "(").encode(), ("fn " + name + "(").encode())
        if suffix == "previous_command":
            result[name] = raw
            continue
        for source, destination in mapping.items():
            raw = raw.replace(('"function":"' + source + '"').encode(),
                              ('"function":"' + destination + '"').encode())
        if suffix == "emit_response":
            raw = replace_once(raw, b'const() {"value":164}', b'const() {"value":165}')
        elif suffix == "admit":
            raw = replace_once(raw, b'f32_dtype:u64 = const() {"value":0}',
                               b'f64_dtype:u64 = const() {"value":4}')
            raw = replace_once(raw, b'compare.eq(dtype,f32_dtype)', b'compare.eq(dtype,f64_dtype)')
        elif suffix in ("available", "store", "fill"):
            raw = replace_once(raw, b'width:u64 = const() {"value":4}',
                               b'width:u64 = const() {"value":8}')
            if suffix == "fill":
                raw = replace_once(raw, b'"function":"scalar_binary"',
                                   b'"function":"f64_scalar_binary"')
        elif suffix == "tensor":
            raw = replace_once(raw, b'dtype:u64 = const() {"value":0}',
                               b'dtype:u64 = const() {"value":4}')
        elif suffix == "byte_stride":
            raw = replace_once(raw, b'four:u64 = const() {"value":4}',
                               b'eight:u64 = const() {"value":8}')
            raw = replace_once(raw, b'int.mul.wrap(elements,four)', b'int.mul.wrap(elements,eight)')
        result[name] = raw
    return result


def dispatch(parent):
    raw = replace_once(parent["command"], b'const() {"value":164}', b'const() {"value":165}')
    raw = replace_once(raw, b'"function":"rankn_f32_binary_command"', b'"function":"rankn_f64_binary_command"')
    return replace_once(raw, b'"function":"rankn_f32_binary_previous_command"',
                        b'"function":"rankn_f64_binary_previous_command"')
