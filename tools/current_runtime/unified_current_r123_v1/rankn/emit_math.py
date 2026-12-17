#!/usr/bin/env python3
"""Emit native rank-N F32/F64 leaf-matmul VJP arithmetic.

This module only authors HIA. It computes no Tensor values in Python. The
companion composer owns complete input/seed/Saved/Owner admission, allocation,
gradient binding, version transitions and public dispatch. Forward kernels and
all old arithmetic bodies remain unchanged.
"""
PREFIX = "ranknmmad3128_"

def emit_math(B):
    """B is the complete pinned HIA Function/args/result/error authoring module."""
    B.PREFIX = PREFIX
    F, args, result, error = B.Function, B.args, B.result, B.error
    emitted = {}
    def add(f):
        source = f.done()
        if f.name in emitted:
            raise ValueError("duplicate arithmetic function")
        emitted[f.name] = source

    f = F("muladd", args("dtype", "accumulator", "left", "right"))
    dtype, accumulator, left, right = f.start
    f.branch(f.op("compare.eq", dtype, f.const(4)), "wide",
             [accumulator, left, right], "single", [accumulator, left, right])
    accumulator, left, right = f.block("wide", args("accumulator", "left", "right"))
    product = f.call("mul64", left, right)
    f.ret(f.call("add64", accumulator, product))
    accumulator, left, right = f.block("single", args("accumulator", "left", "right"))
    product = f.call("mulf", left, right)
    f.ret(f.call("addf", accumulator, product))
    add(f)

    # Logical indexing is always resolved through complete rank-N shape/stride
    # arrays and the original bounded-offset helpers. Storage offsets remain
    # included in descriptor.data; no flat contiguous input assumption is made.
    f = F("linear_word", args("s", "node", "index"))
    s, node, index = f.start
    p = f.call("dptr", s, node)
    dtype = f.load(s, p, 576)
    available = f.call("ranknmm_restore_v1_available", s, node, dtype)
    f.branch(f.op("compare.ne", available, f.const(0)), "offset",
             [s, node, index, p, dtype, available], "corrupt", [s])
    s, node, index, p, dtype, available = f.block(
        "offset", args("s", "node", "index", "p", "dtype", "available"))
    rank = f.load(s, p)
    shape = f.call("rankn_shape_base", s, node)
    strides = f.call("rankn_stride_base", s, node)
    encoded = f.call("rankn_checked_linear_offset", s, rank, shape, strides, index, available)
    f.branch(f.op("compare.ne", encoded, f.const(0)), "load",
             [s, p, dtype, encoded], "corrupt", [s])
    s, p, dtype, encoded = f.block("load", args("s", "p", "dtype", "encoded"))
    width = f.call("dtype_width", dtype)
    offset = f.op("int.mul.wrap", f.op("int.sub.wrap", encoded, f.const(1)), width)
    address = f.op("int.add.wrap", f.load(s, p, 16), offset)
    f.ret(f.call("typed_load", s, address, width))
    error(f, "corrupt", 9)
    add(f)

    # Called only for a newly allocated private contribution with validated
    # compact/nonoverlapping preserved layout and storage_count == numel.
    f = F("zero_fill", args("s", "left", "right", "output", "mode"))
    s, left, right, output, mode = f.start
    p = f.call("dptr", s, output)
    count = f.load(s, p, 8)
    width = f.call("dtype_width", f.load(s, p, 576))
    f.call("memory_fill", s, f.load(s, p, 16),
           f.op("int.mul.wrap", count, width), f.const(0))
    status = f.call("getw", s, f.const(0))
    f.ret(f.choose(f.op("compare.eq", status, f.const(0)), f.const(1), f.const(0)))
    add(f)

    # Context fields: A, B, Y, seed, dInput, side, dtype, K, batchrank,
    # M, N, output_shape, output_count. Context is a normal held allocation,
    # explicitly released by contribution(); it never owns tensor handles.
    f = F("scatter", args("s", "context", "batch", "row", "column", "inner", "seed_word"))
    s, c, batch, row, column, inner, seed_word = f.start
    side = f.load(s, c, 40)
    f.branch(f.op("compare.eq", side, f.const(0)), "left",
             [s, c, batch, row, column, inner, seed_word],
             "right", [s, c, batch, row, column, inner, seed_word])
    s, c, batch, row, column, inner, seed_word = f.block(
        "left", args("s", "context", "batch", "row", "column", "inner", "seed_word"))
    dtype = f.load(s, c, 48)
    brank = f.load(s, c, 64)
    shape = f.load(s, c, 88)
    b = f.load(s, c, 8)
    value = f.call("ranknmm_restore_v1_value", s, b, brank, shape, batch,
                   inner, column, f.const(1), dtype)
    gradient = f.load(s, c, 32)
    address = f.own("matrix_address", s, gradient, brank, shape, batch,
                    row, inner, f.const(0), dtype)
    f.jump("write", [s, dtype, address, seed_word, value])
    s, c, batch, row, column, inner, seed_word = f.block(
        "right", args("s", "context", "batch", "row", "column", "inner", "seed_word"))
    dtype = f.load(s, c, 48)
    brank = f.load(s, c, 64)
    shape = f.load(s, c, 88)
    a = f.load(s, c)
    value = f.call("ranknmm_restore_v1_value", s, a, brank, shape, batch,
                   row, inner, f.const(0), dtype)
    gradient = f.load(s, c, 32)
    address = f.own("matrix_address", s, gradient, brank, shape, batch,
                    inner, column, f.const(1), dtype)
    f.jump("write", [s, dtype, address, seed_word, value])
    s, dtype, address, seed_word, value = f.block(
        "write", args("s", "dtype", "address", "seed_word", "value"))
    state = f.call("getw", s, f.const(0))
    f.branch(f.op("compare.eq", state, f.const(0)), "sum",
             [s, dtype, address, seed_word, value], "zero", [])
    s, dtype, address, seed_word, value = f.block(
        "sum", args("s", "dtype", "address", "seed_word", "value"))
    width = f.call("dtype_width", dtype)
    previous = f.call("typed_load", s, address, width)
    total = f.own("muladd", dtype, previous, seed_word, value)
    f.call("typed_store", s, address, width, total)
    state = f.call("getw", s, f.const(0))
    f.ret(f.choose(f.op("compare.eq", state, f.const(0)), f.const(1), f.const(0)))
    result(f, "zero", 0)
    add(f)

    f = F("contract", args("s", "context"))
    s, c = f.start
    f.jump("output", [s, c, f.const(0)])
    s, c, index = f.block("output", args("s", "context", "index"))
    count = f.load(s, c, 96)
    f.branch(f.op("compare.lt", index, count), "coordinates",
             [s, c, index], "yes", [])
    s, c, index = f.block("coordinates", args("s", "context", "index"))
    rows, columns = f.load(s, c, 72), f.load(s, c, 80)
    # No division executes for an empty output: output_count == 0 branches above.
    batch = f.op("int.div.checked", index, f.op("int.mul.wrap", rows, columns))
    row = f.op("int.rem.checked", f.op("int.div.checked", index, columns), rows)
    column = f.op("int.rem.checked", index, columns)
    seed = f.load(s, c, 24)
    f.branch(f.op("compare.eq", seed, f.const(0)), "implicit",
             [s, c, index, batch, row, column],
             "explicit", [s, c, index, batch, row, column, seed])
    s, c, index, batch, row, column = f.block(
        "implicit", args("s", "context", "index", "batch", "row", "column"))
    dtype = f.load(s, c, 48)
    one = f.choose(f.op("compare.eq", dtype, f.const(4)),
                   f.const(0x3ff0000000000000), f.const(0x3f800000))
    f.jump("inner", [s, c, index, batch, row, column, one, f.const(0)])
    s, c, index, batch, row, column, seed = f.block(
        "explicit", args("s", "context", "index", "batch", "row", "column", "seed"))
    word = f.own("linear_word", s, seed, index)
    f.jump("inner", [s, c, index, batch, row, column, word, f.const(0)])
    s, c, index, batch, row, column, word, inner = f.block(
        "inner", args("s", "context", "index", "batch", "row", "column", "word", "inner"))
    k = f.load(s, c, 56)
    f.branch(f.op("compare.lt", inner, k), "step",
             [s, c, index, batch, row, column, word, inner],
             "output", [s, c, f.op("int.add.wrap", index, f.const(1))])
    s, c, index, batch, row, column, word, inner = f.block(
        "step", args("s", "context", "index", "batch", "row", "column", "word", "inner"))
    done = f.own("scatter", s, c, batch, row, column, inner, word)
    f.branch(f.op("compare.eq", done, f.const(1)), "inner",
             [s, c, index, batch, row, column, word, f.op("int.add.wrap", inner, f.const(1))],
             "zero", [])
    result(f, "yes", 1)
    result(f, "zero", 0)
    add(f)

    f = F("contribution", args("s", "a", "b", "output", "seed", "side"))
    s, a, b, output, seed, side = f.start
    source = f.choose(f.op("compare.eq", side, f.const(0)), a, b)
    dense = f.call("rankn_i64_default_dense", s, source)
    mode = f.choose(f.op("compare.eq", dense, f.const(1)), f.const(0), f.const(1))
    gradient = f.own("allocate", s, source, source, mode)
    f.branch(f.op("compare.ne", gradient, f.const(0)), "context",
             [s, a, b, output, seed, side, gradient], "zero", [])
    s, a, b, output, seed, side, gradient = f.block(
        "context", args("s", "a", "b", "output", "seed", "side", "gradient"))
    c = f.call("alloc", s, f.const(104))
    state = f.call("getw", s, f.const(0))
    f.branch(f.op("compare.eq", state, f.const(0)), "prepare",
             [s, a, b, output, seed, side, gradient, c], "zero", [])
    s, a, b, output, seed, side, gradient, c = f.block(
        "prepare", args("s", "a", "b", "output", "seed", "side", "gradient", "context"))
    hold = f.call("getw", s, f.const(80))
    ap, bp, yp = f.call("dptr", s, a), f.call("dptr", s, b), f.call("dptr", s, output)
    ar, br = f.load(s, ap), f.load(s, bp)
    ashape, bshape = f.call("rankn_shape_base", s, a), f.call("rankn_shape_base", s, b)
    ai = f.op("int.sub.wrap", ar, f.const(1))
    k = f.call("getw", s, f.op("int.add.wrap", ashape, f.op("int.mul.wrap", ai, f.const(8))))
    a_matrix = f.op("compare.gt", ar, f.const(1))
    b_matrix = f.op("compare.gt", br, f.const(1))
    a_row_axis = f.choose(a_matrix, f.op("int.sub.wrap", ar, f.const(2)), f.const(0))
    rows = f.call("getw", s, f.op("int.add.wrap", ashape, f.op("int.mul.wrap", a_row_axis, f.const(8))))
    rows = f.choose(a_matrix, rows, f.const(1))
    b_col_axis = f.op("int.sub.wrap", br, f.const(1))
    columns = f.call("getw", s, f.op("int.add.wrap", bshape, f.op("int.mul.wrap", b_col_axis, f.const(8))))
    columns = f.choose(b_matrix, columns, f.const(1))
    abr = f.choose(f.op("compare.gt", ar, f.const(2)), f.op("int.sub.wrap", ar, f.const(2)), f.const(0))
    bbr = f.choose(f.op("compare.gt", br, f.const(2)), f.op("int.sub.wrap", br, f.const(2)), f.const(0))
    brank = f.choose(f.op("compare.gt", abr, bbr), abr, bbr)
    fields = [a, b, output, seed, gradient, side, f.load(s, yp, 576), k,
              brank, rows, columns, f.call("rankn_shape_base", s, output), f.load(s, yp, 8)]
    for field, value in enumerate(fields):
        f.put(s, c, 8 * field, value)
    done = f.own("contract", s, c)
    released = f.call("hold_release", s, hold)
    clean = f.op("bool.and", f.op("compare.eq", done, f.const(1)),
                 f.op("compare.eq", released, f.const(1)))
    f.ret(f.choose(clean, gradient, f.const(0)))
    result(f, "zero", 0)
    add(f)
    return emitted
