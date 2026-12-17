"""Exact specializations of the frozen rank-N arg-reduction geometry and dispatch."""
import re

NAMES = ("tensor", "allocate", "fill", "command", "emit_response")


def once(raw, before, after):
    if raw.count(before) != 1:
        raise ValueError("one exact logical-reduction specialization: " + repr(before))
    return raw.replace(before, after, 1)


def specialize(functions):
    result = {}
    mapping = {"rankn_arg_reduce_" + name: "rankn_logical_reduce_" + name for name in (*NAMES, "cell")}
    for suffix in NAMES:
        origin = "rankn_arg_reduce_" + suffix
        raw = functions[origin]
        for before, after in mapping.items():
            raw = raw.replace(("fn " + before + "(").encode(), ("fn " + after + "(").encode())
            raw = raw.replace(('"function":"' + before + '"').encode(), ('"function":"' + after + '"').encode())
        if suffix == "tensor":
            raw = once(raw, b'  b0_low:bool = bool.or(b0_f32,b0_i64)\n',
                       b'  b0_low:bool = compare.le(b0_dtype,b0_two)\n')
            raw = once(raw,
                b'  b5_zero:u64 = const() {"value":0}\n'
                b'  b5_present:bool = compare.ne(b5_nextent,b5_zero)\n'
                b'  branch b5_present allocate(b5_ns,b5_nn,b5_na,b5_nm,b5_naxis,b5_nextent,b5_nk) empty(b5_ns)\n',
                b'  jump allocate(b5_ns,b5_nn,b5_na,b5_nm,b5_naxis,b5_nextent,b5_nk)\n')
            raw = once(raw,
                b'block empty(b8_ems:mutbuf)\n'
                b'  b8_status:u64 = const() {"value":2}\n'
                b'  b8_refused:u64 = call(b8_ems,b8_status) {"function":"terror"}\n'
                b'  ret(b8_refused)\n', b'')
        elif suffix == "allocate":
            raw = once(raw, b'  b4_dtype:u64 = const() {"value":2}\n',
                       b'  b4_dtype:u64 = const() {"value":1}\n')
        elif suffix == "fill":
            raw = once(raw, b'"function":"rankn_i64_default_store"',
                       b'"function":"rankn_i64_compare_store"')
        elif suffix == "emit_response":
            raw = once(raw, b'{"value":60017}', b'{"value":60019}')
        result[mapping[origin]] = raw
    return result
