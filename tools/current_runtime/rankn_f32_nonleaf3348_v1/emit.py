#!/usr/bin/env python3
"""Real F32 high-rank unary graph, VJP and private accumulation dispatch.

Python produces HIA source only. All tensor math, descriptor validation, graph
work and Owner/Version mutations execute in the native image.
"""
import hashlib
import re

PREFIX = "ranknf32nonleaf_"
MATH = "ranknf32nonleafmath_"
CHANGED = {
    "ranknf64suffix_local", "ranknf64prefix_leaf",
    "ranknf64prefix_previous_ranknf64suffix_graph",
    "ranknf64prefix_previous_ranknf64suffix_chain", "ranknmmad3128_node",
    "ranknf64partialversion_allocate_admit", "partial_command",
    "ranknf64suffix_forward", "ranknf64suffix_step", "ranknf64partial_copy_seed",
    "ranknf64partialversion_unary_step", "ranknf64partialversion_words",
}

def pin(text):
    raw = text.encode() if isinstance(text, str) else text
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())

def emit(B, old, mathematical):
    B.PREFIX = PREFIX
    F, args, result, error = B.Function, B.args, B.result, B.error
    expected_math = {MATH + n for n in ("forward_word", "vjp_word", "words")}
    if set(mathematical) != expected_math or any(n in old for n in mathematical):
        raise ValueError("exact three fresh native F32 mathematical functions")
    new, replaced, inverses = dict(mathematical), {}, []

    def allof(f, *values):
        out = values[0]
        for value in values[1:]:
            out = f.op("bool.and", out, value)
        return out

    def add(f):
        if f.name in old or f.name in new:
            raise ValueError("unique native F32 helper " + f.name)
        new[f.name] = f.done()

    def transform(name, pairs, target=None):
        before = old[name]
        after = before
        edits = []
        if target is not None:
            pairs = [("fn " + name + "(", "fn " + target + "("), *pairs]
        for lhs, rhs in pairs:
            if after.count(lhs) != 1 or rhs in after:
                raise ValueError("unambiguous whole-body F32 edit " + name + " " + lhs)
            after = after.replace(lhs, rhs, 1)
            edits.append(dict(before=lhs, after=rhs, count=1))
        restored = after
        for edit in reversed(edits):
            if restored.count(edit["after"]) != 1:
                raise ValueError("exact whole-body inverse count " + name)
            restored = restored.replace(edit["after"], edit["before"], 1)
        if restored != before:
            raise ValueError("every original HIA body byte recovered " + name)
        inverses.append(dict(original_name=name, emitted_name=target or name,
            original=pin(before), emitted=pin(after), complete_original=before,
            edits=edits, whole_original_body_inverse=True))
        if target is None:
            if name not in CHANGED or name in replaced:
                raise ValueError("exact modified body census")
            replaced[name] = after
        else:
            if target in old or target in new:
                raise ValueError("fresh whole body clone")
            new[target] = after
        return target or name

    def clone(name, suffix, pairs=()):
        return transform(name, pairs, PREFIX + suffix)

    def dtype_gate(name, result_name, dtype_name, wide_name):
        # Keep the complete original geometry, Saved, incarnation, public/held
        # and graph predicates. Only the enumerated F32 dtype joins F64.
        before = "  " + result_name + ":bool = compare.eq(" + dtype_name + "," + wide_name + ")"
        after = ("  f32_zero:u64 = const() {\"value\":0}\n"
                 "  f32_single:bool = compare.eq(" + dtype_name + ",f32_zero)\n"
                 "  f32_wide:bool = compare.eq(" + dtype_name + "," + wide_name + ")\n"
                 "  " + result_name + ":bool = bool.or(f32_single,f32_wide)")
        transform(name, [(before, after)])

    for name, out, dtype, wide in (
        ("ranknf64suffix_local", "v74", "v72", "v73"),
        ("ranknf64prefix_leaf", "v9", "v7", "v8"),
        ("ranknf64prefix_previous_ranknf64suffix_graph", "v9", "v7", "v8"),
        ("ranknf64prefix_previous_ranknf64suffix_chain", "v16", "v14", "v15"),
        ("ranknmmad3128_node", "v12", "v10", "v11"),
        ("ranknf64partialversion_allocate_admit", "v8", "v6", "v7"),
        ("partial_command", "v31", "v29", "v30"),
    ):
        dtype_gate(name, out, dtype, wide)

    def dispatch(name, suffix, argument_names, selected_argument, single_target):
        previous = clone(name, "previous_" + suffix)
        f = F("dispatch_" + suffix, args(*argument_names))
        values = f.start
        state = values[argument_names.index("s")]
        node = values[argument_names.index(selected_argument)]
        dtype = f.call("tensor_dtype", state, node)
        f.branch(f.op("compare.eq", dtype, f.const(0)), "single", values,
                 "previous", values)
        values = f.block("single", args(*argument_names))
        f.ret(f.call(single_target, *values))
        values = f.block("previous", args(*argument_names))
        f.ret(f.call(previous, *values))
        body = f.done().replace("fn " + f.name + "(", "fn " + name + "(", 1)
        if name not in CHANGED or name in replaced:
            raise ValueError("unique numerical dispatch replacement")
        replaced[name] = body
        inverses.append(dict(original_name=name, emitted_name=name,
            original=pin(old[name]), emitted=pin(body), complete_original=old[name],
            fallback=previous, whole_original_body_preserved_under_alias=True))

    # A real F32 fill uses the existing checked dtype-width address calculation,
    # a native F32 word kernel, and a four-byte store. No F64 conversion occurs.
    f = F("forward_fill", args("s", "source", "unused", "output", "operation"))
    s, source, unused, output, operation = f.start
    valid = allof(f,
        f.op("compare.eq", f.call("tensor_dtype", s, source), f.const(0)),
        f.op("compare.eq", f.call("tensor_dtype", s, output), f.const(0)),
        f.op("compare.eq", f.call("ranknmmad3128_shape_equal", s, source, output), f.const(1)),
        f.op("bool.or", f.op("compare.eq", operation, f.const(14)),
             f.op("compare.eq", operation, f.const(15))))
    f.branch(valid, "begin", [s, source, output, operation], "bad", [s])
    s, source, output, operation = f.block("begin", args("s", "source", "output", "operation"))
    count = f.load(s, f.call("dptr", s, source), 8)
    f.jump("loop", [s, source, output, operation, count, f.const(0)])
    s, source, output, operation, count, index = f.block("loop", args("s", "source", "output", "operation", "count", "index"))
    f.branch(f.op("compare.lt", index, count), "read", [s, source, output, operation, count, index], "one", [])
    s, source, output, operation, count, index = f.block("read", args("s", "source", "output", "operation", "count", "index"))
    word = f.call("ranknmmad3128_linear_word", s, source, index)
    status = f.call("getw", s, f.const(0))
    f.branch(f.op("compare.eq", status, f.const(0)), "write", [s, source, output, operation, count, index, word], "zero", [])
    s, source, output, operation, count, index, word = f.block("write", args("s", "source", "output", "operation", "count", "index", "word"))
    value = f.call(MATH + "forward_word", operation, word)
    written = f.call("ranknmm_restore_v1_store", s, output, index, value, f.const(0))
    f.branch(f.op("compare.eq", written, f.const(1)), "loop",
             [s, source, output, operation, count, f.op("int.add.wrap", index, f.const(1))], "zero", [])
    result(f, "one", 1)
    result(f, "zero", 0)
    error(f, "bad", 9)
    add(f)

    single = clone("ranknf64suffix_forward", "forward", [
        ('  dtype:u64 = const() {"value":4}', '  dtype:u64 = const() {"value":0}'),
        ('"function":"rankn_f64_binary_layout"', '"function":"rankn_f32_binary_layout"'),
        ('"function":"ranknf64suffix_forward_fill"', '"function":"' + PREFIX + 'forward_fill"'),
    ])
    dispatch("ranknf64suffix_forward", "forward", ["s", "left", "right", "action"], "left", single)

    for original, suffix, mathematical_word in (
        ("ranknf64suffix_step", "step", True),
        ("ranknf64partial_copy_seed", "copy_seed", False),
        ("ranknf64partialversion_unary_step", "private_unary_step", True),
    ):
        edits = [
            ('  v16:u64 = const() {"value":4607182418800017408}',
             '  v16:u64 = const() {"value":1065353216}'),
            ('  v20:u64 = const() {"value":4}', '  v20:u64 = const() {"value":0}'),
        ]
        if mathematical_word:
            edits.append(('"function":"f64ad_vjp_word"', '"function":"' + MATH + 'vjp_word"'))
        single = clone(original, suffix, edits)
        dispatch(original, suffix, ["s", "node", "seed"], "node", single)

    dispatch("ranknf64partialversion_words", "words", ["s", "a", "b", "output", "add"],
             "a", MATH + "words")
    if len(new) != 13 or set(replaced) != CHANGED:
        raise ValueError(("exact new and modified function census", len(new), set(replaced)))
    for name, body in {**new, **replaced}.items():
        names = set(re.findall(r'\b([A-Za-z_][A-Za-z_0-9]*):(?:u64|bool|mutbuf|readbuf|usize)\b', body))
        if len(names) > 2048:
            raise ValueError(("original native SSA slot ceiling", name, len(names)))
    return new, replaced, inverses
