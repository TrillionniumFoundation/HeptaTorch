#!/usr/bin/env python3
"""Native state predicates for a separate rank-N F32/F64 leaf matmul graph.

All predicates read the actual Owner-backed descriptor and original rank-N
geometry. Existing validators are retained unchanged by the composer.
"""
PREFIX = "ranknmmad3128_"

def emit_state(B):
    B.PREFIX = PREFIX
    F, args, result = B.Function, B.args, B.result
    out = {}
    def add(f):
        if f.name in out: raise ValueError("duplicate state function")
        out[f.name] = f.done()
    def yes(f, condition):
        return f.choose(condition, f.const(1), f.const(0))
    def allof(f, *conditions):
        if not conditions: return f.op("compare.eq", f.const(0), f.const(0))
        value = conditions[0]
        for condition in conditions[1:]: value = f.op("bool.and", value, condition)
        return value
    def zero_fields(f, s, p, fields):
        merged = f.const(0)
        for field in fields: merged = f.op("bit.or", merged, f.load(s, p, field))
        return f.op("compare.eq", merged, f.const(0))

    f = F("dtype", args("dtype")); dtype, = f.start
    f.ret(yes(f, f.op("bool.or", f.op("compare.eq", dtype, f.const(0)),
                     f.op("compare.eq", dtype, f.const(4)))))
    add(f)

    f = F("basic", args("s", "node")); s, node = f.start
    checked = f.own("geometry", s, node)
    f.branch(f.op("compare.eq", checked, f.const(1)), "metadata", [s, node], "no", [])
    s, node = f.block("metadata", args("s", "node"))
    p = f.call("dptr", s, node)
    rank, dtype = f.load(s, p), f.load(s, p, 576)
    # None of these fields is used by the new leaf-only graph. In particular
    # this scope does not admit rebased views, optimizers, unary/clone input
    # histories, retained output gradients or private owned accumulators.
    clean = zero_fields(f, s, p, (
        24,160,168,176,184,248,256,264,272,296,312,336,344,352,368,376,
        408,416,424,432,440,448,456,464,472,480,488,496,504,512,520,
        528,536,544,552,560,568,584,592,600,608,616,624,632,640,648,656,664))
    public = f.load(s, p, 200)
    count = f.call("native_softmin_protocol_public_count", public)
    public_valid = f.op("bool.or", f.op("compare.eq", public, f.const(0)),
                        f.op("compare.gt", count, f.const(0)))
    version = f.call("so_version_live", s, f.load(s, p, 224))
    accepted = allof(f, clean, public_valid,
        f.op("compare.eq", f.own("dtype", dtype), f.const(1)),
        f.op("compare.ge", rank, f.const(1)),
        f.op("compare.le", rank, f.const(64)),
        f.op("compare.eq", f.load(s, p, 64), node),
        f.op("compare.le", f.load(s, p, 32), f.const(1)),
        f.op("compare.le", f.load(s, p, 208), f.const(0xffffffff)),
        f.op("compare.le", f.load(s, p, 88), f.load(s, p, 208)),
        f.op("compare.le", f.load(s, p, 400), f.const(1)),
        f.op("compare.gt", version, f.const(0)),
        f.op("compare.gt", f.load(s, p, 320), f.const(0)))
    f.ret(yes(f, accepted)); result(f, "no", 0); add(f)

    f = F("plain", args("s", "node")); s, node = f.start
    checked = f.own("basic", s, node)
    f.branch(f.op("compare.eq", checked, f.const(1)), "state", [s, node], "no", [])
    s, node = f.block("state", args("s", "node")); p = f.call("dptr", s, node)
    accepted = allof(f, zero_fields(f, s, p, (32,40,48,56,72,80,88,280,288,328,360,384,392)),
                    f.op("compare.ge", f.load(s, p, 208), f.load(s, p, 400)))
    f.ret(yes(f, accepted)); result(f, "no", 0); add(f)

    f = F("gradient", args("s", "node", "scratch")); s, node, scratch = f.start
    checked = f.own("plain", s, node)
    f.branch(allof(f, f.op("compare.eq", checked, f.const(1)),
                  f.op("compare.eq", scratch, f.const(0))), "state", [s, node], "no", [])
    s, node = f.block("state", args("s", "node")); p = f.call("dptr", s, node)
    f.ret(yes(f, f.op("compare.eq", f.load(s, p, 208), f.load(s, p, 400))))
    result(f, "no", 0); add(f)

    f = F("shape_equal", args("s", "a", "b")); s, a, b = f.start
    ap, bp = f.call("dptr", s, a), f.call("dptr", s, b)
    ar, br = f.load(s, ap), f.load(s, bp)
    accepted = allof(f, f.op("compare.eq", ar, br),
                    f.op("compare.eq", f.load(s, ap, 576), f.load(s, bp, 576)),
                    f.op("compare.eq", f.load(s, ap, 8), f.load(s, bp, 8)))
    f.branch(accepted, "begin", [s, a, b, ar], "no", [])
    s, a, b, rank = f.block("begin", args("s", "a", "b", "rank"))
    ashape, bshape = f.call("rankn_shape_base", s, a), f.call("rankn_shape_base", s, b)
    f.jump("loop", [s, ashape, bshape, rank, f.const(0)])
    s, ashape, bshape, rank, axis = f.block("loop", args("s", "ashape", "bshape", "rank", "axis"))
    f.branch(f.op("compare.lt", axis, rank), "axis", [s, ashape, bshape, rank, axis], "yes", [])
    s, ashape, bshape, rank, axis = f.block("axis", args("s", "ashape", "bshape", "rank", "axis"))
    delta = f.op("int.mul.wrap", axis, f.const(8))
    left = f.call("getw", s, f.op("int.add.wrap", ashape, delta))
    right = f.call("getw", s, f.op("int.add.wrap", bshape, delta))
    f.branch(f.op("compare.eq", left, right), "loop",
             [s, ashape, bshape, rank, f.op("int.add.wrap", axis, f.const(1))], "no", [])
    result(f, "yes", 1); result(f, "no", 0); add(f)

    f = F("leaf", args("s", "node")); s, node = f.start
    checked = f.own("basic", s, node)
    f.branch(f.op("compare.eq", checked, f.const(1)), "state", [s, node], "no", [])
    s, node = f.block("state", args("s", "node")); p = f.call("dptr", s, node)
    accepted = allof(f,
        zero_fields(f, s, p, (40,48,56,72,80,280,288,328,400)),
        f.op("compare.eq", f.load(s, p, 32), f.const(1)),
        f.op("compare.eq", f.load(s, p, 208), f.load(s, p, 88)))
    f.branch(accepted, "binding", [s, node], "no", [])
    s, node = f.block("binding", args("s", "node"))
    f.ret(f.own("binding", s, node)); result(f, "no", 0); add(f)

    f = F("input", args("s", "node")); s, node = f.start
    valid = f.call("rankn_previous_valid", s, node)
    f.branch(f.op("compare.eq", valid, f.const(1)), "classify", [s, node], "no", [])
    s, node = f.block("classify", args("s", "node")); p = f.call("dptr", s, node)
    f.branch(f.op("compare.eq", f.load(s, p, 32), f.const(1)), "leaf",
             [s, node], "plain", [s, node])
    s, node = f.block("leaf", args("s", "node")); f.ret(f.own("leaf", s, node))
    s, node = f.block("plain", args("s", "node")); p = f.call("dptr", s, node)
    checked = f.own("plain", s, node)
    f.ret(yes(f, allof(f, f.op("compare.eq", checked, f.const(1)),
                         f.op("compare.eq", f.load(s, p, 400), f.const(0)))))
    result(f, "no", 0); add(f)

    f = F("admit", args("s", "node", "dtype")); s, node, dtype = f.start
    checked = f.own("input", s, node)
    f.branch(f.op("compare.eq", checked, f.const(1)), "dtype", [s, node, dtype], "bad", [s])
    s, node, dtype = f.block("dtype", args("s", "node", "dtype"))
    actual = f.call("tensor_dtype", s, node)
    f.branch(f.op("compare.eq", dtype, actual), "yes", [], "bad", [s])
    result(f, "yes", 1); B.error(f, "bad", 7); add(f)

    f = F("allocate_admit", args("s", "node")); s, node = f.start
    valid = f.own("input", s, node)
    f.branch(f.op("compare.eq", valid, f.const(1)), "yes", [], "bad", [s])
    result(f, "yes", 1); B.error(f, "bad", 7); add(f)

    # Cheap, nonrecursive selector for newly supported graph roots. Every
    # execution/publication path follows this with node() and full geometry.
    f = F("selected", args("s", "node")); s, node = f.start
    valid = f.call("rankn_previous_valid", s, node)
    f.branch(f.op("compare.eq", valid, f.const(1)), "kind", [s, node], "no", [])
    s, node = f.block("kind", args("s", "node")); p = f.call("dptr", s, node)
    accepted = allof(f, f.op("compare.eq", f.load(s, p, 40), f.const(25)),
                    f.op("compare.eq", f.load(s, p, 32), f.const(1)),
                    f.op("compare.eq", f.own("dtype", f.load(s, p, 576)), f.const(1)))
    f.branch(accepted, "parents", [s, node, p], "no", [])
    s, node, p = f.block("parents", args("s", "node", "p"))
    a, b = f.load(s, p, 48), f.load(s, p, 56)
    accepted = allof(f, f.op("compare.gt", a, f.const(0)), f.op("compare.lt", a, node),
                    f.op("compare.gt", b, f.const(0)), f.op("compare.lt", b, node))
    f.branch(accepted, "ranks", [s, a, b], "no", [])
    s, a, b = f.block("ranks", args("s", "a", "b"))
    ar, br = f.load(s, f.call("dptr", s, a)), f.load(s, f.call("dptr", s, b))
    f.ret(yes(f, f.op("bool.or", f.op("compare.gt", ar, f.const(4)), f.op("compare.gt", br, f.const(4)))))
    result(f, "no", 0); add(f)

    f = F("batch_dim", args("s", "node", "batchrank", "axis")); s, node, brank, axis = f.start
    rank = f.load(s, f.call("dptr", s, node))
    ownrank = f.choose(f.op("compare.gt", rank, f.const(2)),
                      f.op("int.sub.wrap", rank, f.const(2)), f.const(0))
    gap = f.op("int.sub.wrap", brank, ownrank)
    f.branch(f.op("compare.lt", axis, gap), "one", [], "read", [s, node, axis, gap])
    s, node, axis, gap = f.block("read", args("s", "node", "axis", "gap"))
    shape = f.call("rankn_shape_base", s, node)
    delta = f.op("int.mul.wrap", f.op("int.sub.wrap", axis, gap), f.const(8))
    f.ret(f.call("getw", s, f.op("int.add.wrap", shape, delta)))
    result(f, "one", 1); add(f)

    f = F("output_shape", args("s", "output", "a", "b")); s, y, a, b = f.start
    ap, bp, yp = f.call("dptr", s, a), f.call("dptr", s, b), f.call("dptr", s, y)
    ar, br, yr = f.load(s, ap), f.load(s, bp), f.load(s, yp)
    am, bm = f.op("compare.gt", ar, f.const(1)), f.op("compare.gt", br, f.const(1))
    abr = f.choose(f.op("compare.gt", ar, f.const(2)), f.op("int.sub.wrap", ar, f.const(2)), f.const(0))
    bbr = f.choose(f.op("compare.gt", br, f.const(2)), f.op("int.sub.wrap", br, f.const(2)), f.const(0))
    batchrank = f.choose(f.op("compare.gt", abr, bbr), abr, bbr)
    expected_rank = f.op("int.add.wrap", batchrank,
        f.op("int.add.wrap", f.choose(am, f.const(1), f.const(0)), f.choose(bm, f.const(1), f.const(0))))
    f.branch(f.op("compare.eq", expected_rank, yr), "dimensions", [s, y, a, b, ar, br, batchrank], "no", [])
    s, y, a, b, ar, br, brank = f.block("dimensions", args("s", "output", "a", "b", "ar", "br", "batchrank"))
    ashape, bshape, yshape = f.call("rankn_shape_base", s, a), f.call("rankn_shape_base", s, b), f.call("rankn_shape_base", s, y)
    ka = f.call("getw", s, f.op("int.add.wrap", ashape,
                f.op("int.mul.wrap", f.op("int.sub.wrap", ar, f.const(1)), f.const(8))))
    kb_axis = f.choose(f.op("compare.gt", br, f.const(1)), f.op("int.sub.wrap", br, f.const(2)), f.const(0))
    kb = f.call("getw", s, f.op("int.add.wrap", bshape, f.op("int.mul.wrap", kb_axis, f.const(8))))
    f.branch(f.op("compare.eq", ka, kb), "batch", [s, y, a, b, ar, br, brank, ashape, bshape, yshape, f.const(0)], "no", [])
    s, y, a, b, ar, br, brank, ashape, bshape, yshape, axis = f.block(
        "batch", args("s", "output", "a", "b", "ar", "br", "batchrank", "ashape", "bshape", "yshape", "axis"))
    f.branch(f.op("compare.lt", axis, brank), "axis",
             [s, y, a, b, ar, br, brank, ashape, bshape, yshape, axis],
             "rows", [s, ar, br, brank, ashape, bshape, yshape])
    s, y, a, b, ar, br, brank, ashape, bshape, yshape, axis = f.block(
        "axis", args("s", "output", "a", "b", "ar", "br", "batchrank", "ashape", "bshape", "yshape", "axis"))
    ad, bd = f.own("batch_dim", s, a, brank, axis), f.own("batch_dim", s, b, brank, axis)
    compatible = f.op("bool.or", f.op("compare.eq", ad, bd),
        f.op("bool.or", f.op("compare.eq", ad, f.const(1)), f.op("compare.eq", bd, f.const(1))))
    expected = f.choose(f.op("compare.eq", ad, f.const(1)), bd, ad)
    actual = f.call("getw", s, f.op("int.add.wrap", yshape, f.op("int.mul.wrap", axis, f.const(8))))
    f.branch(allof(f, compatible, f.op("compare.eq", actual, expected)), "batch",
             [s, y, a, b, ar, br, brank, ashape, bshape, yshape, f.op("int.add.wrap", axis, f.const(1))], "no", [])
    s, ar, br, brank, ashape, bshape, yshape = f.block(
        "rows", args("s", "ar", "br", "batchrank", "ashape", "bshape", "yshape"))
    f.branch(f.op("compare.gt", ar, f.const(1)), "row",
             [s, ar, br, brank, ashape, bshape, yshape], "columns", [s, br, brank, bshape, yshape])
    s, ar, br, brank, ashape, bshape, yshape = f.block(
        "row", args("s", "ar", "br", "batchrank", "ashape", "bshape", "yshape"))
    expected = f.call("getw", s, f.op("int.add.wrap", ashape,
        f.op("int.mul.wrap", f.op("int.sub.wrap", ar, f.const(2)), f.const(8))))
    actual = f.call("getw", s, f.op("int.add.wrap", yshape, f.op("int.mul.wrap", brank, f.const(8))))
    f.branch(f.op("compare.eq", expected, actual), "columns",
             [s, br, f.op("int.add.wrap", brank, f.const(1)), bshape, yshape], "no", [])
    s, br, axis, bshape, yshape = f.block("columns", args("s", "br", "axis", "bshape", "yshape"))
    f.branch(f.op("compare.gt", br, f.const(1)), "column", [s, br, axis, bshape, yshape], "yes", [])
    s, br, axis, bshape, yshape = f.block("column", args("s", "br", "axis", "bshape", "yshape"))
    expected = f.call("getw", s, f.op("int.add.wrap", bshape,
        f.op("int.mul.wrap", f.op("int.sub.wrap", br, f.const(1)), f.const(8))))
    actual = f.call("getw", s, f.op("int.add.wrap", yshape, f.op("int.mul.wrap", axis, f.const(8))))
    f.ret(yes(f, f.op("compare.eq", expected, actual)))
    result(f, "yes", 1); result(f, "no", 0); add(f)

    # Saved storage identity and range are checked during structural reads.
    # Version numbers are checked by the original graph_saved_check only at
    # backward, so querying a graph after input mutation stays well-defined.
    f = F("saved_side", args("s", "saved", "parent", "needed", "released"))
    s, saved, parent, needed, released = f.start
    absent = f.op("bool.or", f.op("compare.eq", needed, f.const(0)), f.op("compare.eq", released, f.const(1)))
    f.branch(absent, "absent", [saved], "live", [s, saved, parent])
    saved, = f.block("absent", args("saved"))
    f.ret(yes(f, f.op("compare.eq", saved, f.const(0))))
    s, saved, parent = f.block("live", args("s", "saved", "parent"))
    row = f.call("so_saved_live", s, saved)
    f.branch(f.op("compare.ne", row, f.const(0)), "identity", [s, row, parent], "no", [])
    s, row, parent = f.block("identity", args("s", "row", "parent")); p = f.call("dptr", s, parent)
    storage = f.load(s, p, 216); version = f.load(s, p, 224); offset = f.load(s, p, 232)
    sr = f.call("so_storage_live", s, storage)
    length = f.call("so_uget", s, f.at(sr, 24))
    within = f.op("compare.le", offset, length)
    empty = f.op("compare.eq", f.load(s, p, 8), f.const(0))
    bounded = f.op("bool.or", within, empty)
    wanted = f.choose(within, f.op("int.sub.wrap", length, offset), f.const(0))
    accepted = allof(f, bounded,
        f.op("compare.eq", f.call("so_uget", s, f.at(row, 16)), storage),
        f.op("compare.eq", f.call("so_uget", s, f.at(row, 24)), version),
        f.op("compare.eq", f.call("so_uget", s, f.at(row, 40)), offset),
        f.op("compare.eq", f.call("so_uget", s, f.at(row, 48)), wanted),
        f.op("compare.eq", f.call("so_uget", s, f.at(row, 56)), f.const(0)))
    f.ret(yes(f, accepted)); result(f, "no", 0); add(f)

    f = F("node", args("s", "node")); s, node = f.start
    selected = f.own("selected", s, node)
    f.branch(f.op("compare.eq", selected, f.const(1)), "basic", [s, node], "no", [])
    s, node = f.block("basic", args("s", "node"))
    valid = f.own("basic", s, node)
    f.branch(f.op("compare.eq", valid, f.const(1)), "state", [s, node], "no", [])
    s, node = f.block("state", args("s", "node")); p = f.call("dptr", s, node)
    clean = zero_fields(f, s, p, (88,208,360,384,392,400))
    released = f.load(s, p, 328)
    f.branch(allof(f, clean, f.op("compare.le", released, f.const(1))),
             "parents", [s, node, p, released], "no", [])
    s, node, p, released = f.block("parents", args("s", "node", "p", "released"))
    a, b = f.load(s, p, 48), f.load(s, p, 56)
    valid = allof(f, f.op("compare.eq", f.own("input", s, a), f.const(1)),
                    f.op("compare.eq", f.own("input", s, b), f.const(1)))
    f.branch(valid, "edges", [s, node, p, released, a, b], "no", [])
    s, node, p, released, a, b = f.block("edges", args("s", "node", "p", "released", "a", "b"))
    ap, bp = f.call("dptr", s, a), f.call("dptr", s, b)
    ar, br = f.load(s, ap, 32), f.load(s, bp, 32)
    dtype = f.load(s, p, 576)
    accepted = allof(f,
        f.op("compare.gt", f.op("bit.or", ar, br), f.const(0)),
        f.op("compare.eq", f.load(s, p, 72), ar),
        f.op("compare.eq", f.load(s, p, 80), br),
        f.op("compare.eq", f.load(s, ap, 576), dtype),
        f.op("compare.eq", f.load(s, bp, 576), dtype),
        f.op("compare.eq", f.own("output_shape", s, node, a, b), f.const(1)),
        f.op("compare.eq", f.own("saved_side", s, f.load(s, p, 280), a, br, released), f.const(1)),
        f.op("compare.eq", f.own("saved_side", s, f.load(s, p, 288), b, ar, released), f.const(1)))
    f.ret(yes(f, accepted)); result(f, "no", 0); add(f)

    f = F("any", args("s", "node")); s, node = f.start
    valid = f.own("leaf", s, node)
    f.branch(f.op("compare.eq", valid, f.const(1)), "yes", [], "graph", [s, node])
    s, node = f.block("graph", args("s", "node")); valid = f.own("node", s, node)
    f.branch(f.op("compare.eq", valid, f.const(1)), "yes", [], "plain", [s, node])
    s, node = f.block("plain", args("s", "node"))
    # A no-grad input retained by the new graph has incoming > 0 without a
    # gradient binding. It remains a fully checked plain tensor; it is not a
    # private gradient contribution, which has its stricter separate predicate.
    f.ret(f.own("plain", s, node))
    result(f, "yes", 1); add(f)
    return out
