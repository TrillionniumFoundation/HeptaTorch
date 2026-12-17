#!/usr/bin/env python3
"""Native graph operations for direct-leaf rank-N F32/F64 matmul.

No Python numeric implementation participates in this emission. Each old graph,
publication, allocator, gradient binding and release function is retained by
the companion composer with a full-body inverse.
"""
PREFIX = "ranknmmad3128_"

def emit_graph(B):
    B.PREFIX = PREFIX
    F, args, result, error = B.Function, B.args, B.result, B.error
    out = {}
    def add(f):
        if f.name in out:
            raise ValueError("duplicate graph function")
        out[f.name] = f.done()
    def allof(f, *conditions):
        value = conditions[0]
        for condition in conditions[1:]:
            value = f.op("bool.and", value, condition)
        return value

    # Saved references retain the original input Storage/Version. The admitted
    # inputs are direct leaves, so no low-rank flatten-and-copy path is needed.
    f = F("copy_side", args("s", "a", "b", "side"))
    f.ret(f.const(0)); add(f)

    f = F("make", args("s", "a", "b")); s, a, b = f.start
    av, bv = f.own("input", s, a), f.own("input", s, b)
    valid = allof(f, f.op("compare.eq", av, f.const(1)),
                    f.op("compare.eq", bv, f.const(1)))
    f.branch(valid, "requires", [s, a, b], "unsupported", [s])
    s, a, b = f.block("requires", args("s", "a", "b"))
    ap, bp = f.call("dptr", s, a), f.call("dptr", s, b)
    any_required = f.op("bit.or", f.load(s, ap, 32), f.load(s, bp, 32))
    dtype_equal = f.op("compare.eq", f.load(s, ap, 576), f.load(s, bp, 576))
    high = f.op("bool.or", f.op("compare.gt", f.load(s, ap), f.const(4)),
                          f.op("compare.gt", f.load(s, bp), f.const(4)))
    selected = allof(f, dtype_equal, high, f.op("compare.eq", any_required, f.const(1)))
    f.branch(selected, "forward", [s, a, b], "unsupported", [s])
    s, a, b = f.block("forward", args("s", "a", "b"))
    y = f.own("tensor", s, a, b)
    f.branch(f.op("compare.ne", y, f.const(0)), "record", [s, a, b, y], "zero", [])
    s, a, b, y = f.block("record", args("s", "a", "b", "output"))
    yp = f.call("dptr", s, y); f.put(s, yp, 32, f.const(1))
    recorded = f.own("record", s, y, f.const(25), a, b)
    f.branch(f.op("compare.eq", recorded, y), "validate", [s, y], "zero", [])
    s, y = f.block("validate", args("s", "output"))
    valid = f.own("node", s, y)
    f.branch(f.op("compare.eq", valid, f.const(1)), "done", [y], "corrupt", [s])
    y, = f.block("done", args("output")); f.ret(y)
    result(f, "zero", 0); error(f, "unsupported", 7); error(f, "corrupt", 9); add(f)

    # Used only with full gradient geometry/shape checks by accumulate().
    # Existing gradient buffers preserve their Storage and Version identities.
    f = F("accumulate_fill", args("s", "a", "b", "output", "action"))
    s, a, b, y, action = f.start
    selected = allof(f, f.op("compare.eq", a, y),
                    f.op("compare.eq", action, f.const(1)),
                    f.op("compare.eq", f.own("shape_equal", s, a, b), f.const(1)))
    f.branch(selected, "begin", [s, a, b], "bad", [s])
    s, a, b = f.block("begin", args("s", "a", "b"))
    p = f.call("dptr", s, a); count = f.load(s, p, 8); dtype = f.load(s, p, 576)
    f.jump("loop", [s, a, b, dtype, count, f.const(0)])
    s, a, b, dtype, count, index = f.block("loop", args("s", "a", "b", "dtype", "count", "index"))
    f.branch(f.op("compare.lt", index, count), "words", [s, a, b, dtype, count, index], "yes", [])
    s, a, b, dtype, count, index = f.block("words", args("s", "a", "b", "dtype", "count", "index"))
    aw, bw = f.own("linear_word", s, a, index), f.own("linear_word", s, b, index)
    f.branch(f.op("compare.eq", dtype, f.const(4)), "wide",
             [s, a, b, dtype, count, index, aw, bw],
             "single", [s, a, b, dtype, count, index, aw, bw])
    s, a, b, dtype, count, index, aw, bw = f.block(
        "wide", args("s", "a", "b", "dtype", "count", "index", "aw", "bw"))
    summed = f.call("add64", aw, bw)
    f.jump("write", [s, a, b, dtype, count, index, summed])
    s, a, b, dtype, count, index, aw, bw = f.block(
        "single", args("s", "a", "b", "dtype", "count", "index", "aw", "bw"))
    summed = f.call("scalar_add_preserving_bits", aw, bw)
    f.jump("write", [s, a, b, dtype, count, index, summed])
    s, a, b, dtype, count, index, summed = f.block(
        "write", args("s", "a", "b", "dtype", "count", "index", "summed"))
    done = f.call("ranknmm_restore_v1_store", s, a, index, summed, dtype)
    f.branch(f.op("compare.eq", done, f.const(1)), "loop",
             [s, a, b, dtype, count, f.op("int.add.wrap", index, f.const(1))], "zero", [])
    result(f, "yes", 1); result(f, "zero", 0); error(f, "bad", 9); add(f)

    f = F("seed", args("s", "output", "seed")); s, y, seed = f.start
    f.branch(f.op("compare.eq", seed, f.const(0)), "implicit", [s, y],
             "explicit", [s, y, seed])
    s, y = f.block("implicit", args("s", "output"))
    count = f.load(s, f.call("dptr", s, y), 8)
    f.branch(f.op("compare.eq", count, f.const(1)), "yes", [], "shape_error", [s])
    s, y, seed = f.block("explicit", args("s", "output", "seed"))
    valid = f.own("input", s, seed)
    f.branch(f.op("compare.eq", valid, f.const(1)), "plain", [s, y, seed], "shape_error", [s])
    s, y, seed = f.block("plain", args("s", "output", "seed"))
    p = f.call("dptr", s, seed)
    accepted = allof(f, f.op("compare.eq", f.load(s, p, 32), f.const(0)),
                    f.op("compare.eq", f.own("shape_equal", s, y, seed), f.const(1)))
    f.branch(accepted, "yes", [], "shape_error", [s])
    result(f, "yes", 1); error(f, "shape_error", 2); add(f)

    # If A and B are the same leaf, the two edge contributions are combined
    # before binding. A single leaf accumulation therefore causes one Version
    # transition per backward, not one transition per matmul input edge.
    f = F("accumulate_pair", args("s", "a", "b", "ga", "gb"))
    s, a, b, ga, gb = f.start
    shared = allof(f, f.op("compare.eq", a, b),
                  f.op("compare.ne", ga, f.const(0)), f.op("compare.ne", gb, f.const(0)))
    f.branch(shared, "merge", [s, a, ga, gb], "left", [s, a, b, ga, gb])
    s, a, ga, gb = f.block("merge", args("s", "a", "ga", "gb"))
    merged = f.own("accumulate_fill", s, ga, gb, ga, f.const(1))
    f.branch(f.op("compare.eq", merged, f.const(1)), "merged", [s, a, ga, gb], "zero", [])
    s, a, ga, gb = f.block("merged", args("s", "a", "ga", "gb"))
    f.put(s, f.call("dptr", s, gb), 200, f.const(0))
    f.ret(f.own("accumulate", s, a, ga))
    s, a, b, ga, gb = f.block("left", args("s", "a", "b", "ga", "gb"))
    f.branch(f.op("compare.ne", ga, f.const(0)), "left_add",
             [s, a, b, ga, gb], "right", [s, b, gb])
    s, a, b, ga, gb = f.block("left_add", args("s", "a", "b", "ga", "gb"))
    accepted = f.own("accumulate", s, a, ga)
    f.branch(f.op("compare.eq", accepted, f.const(1)), "right", [s, b, gb], "zero", [])
    s, b, gb = f.block("right", args("s", "b", "gb"))
    f.branch(f.op("compare.ne", gb, f.const(0)), "right_add", [s, b, gb], "yes", [])
    s, b, gb = f.block("right_add", args("s", "b", "gb"))
    f.ret(f.own("accumulate", s, b, gb))
    result(f, "yes", 1); result(f, "zero", 0); add(f)

    f = F("backward", args("s", "output", "seed", "retain"))
    s, y, seed, retain = f.start
    valid = f.own("node", s, y)
    accepted = allof(f, f.op("compare.eq", valid, f.const(1)),
                    f.op("compare.le", retain, f.const(1)))
    f.branch(accepted, "released", [s, y, seed, retain], "unsupported", [s])
    s, y, seed, retain = f.block("released", args("s", "output", "seed", "retain"))
    released = f.load(s, f.call("dptr", s, y), 328)
    f.branch(f.op("compare.eq", released, f.const(0)), "seed", [s, y, seed, retain], "unsupported", [s])
    s, y, seed, retain = f.block("seed", args("s", "output", "seed", "retain"))
    accepted = f.own("seed", s, y, seed)
    f.branch(f.op("compare.eq", accepted, f.const(1)), "saved", [s, y, seed, retain], "zero", [])
    s, y, seed, retain = f.block("saved", args("s", "output", "seed", "retain"))
    p = f.call("dptr", s, y)
    accepted = f.call("graph_saved_check", s, f.load(s, p, 280))
    f.branch(f.op("compare.eq", accepted, f.const(1)), "saved_right", [s, y, seed, retain], "zero", [])
    s, y, seed, retain = f.block("saved_right", args("s", "output", "seed", "retain"))
    p = f.call("dptr", s, y)
    accepted = f.call("graph_saved_check", s, f.load(s, p, 288))
    f.branch(f.op("compare.eq", accepted, f.const(1)), "begin", [s, y, seed, retain], "zero", [])
    s, y, seed, retain = f.block("begin", args("s", "output", "seed", "retain"))
    startnode = f.call("getw", s, f.const(8))
    p = f.call("dptr", s, y)
    a, b = f.load(s, p, 48), f.load(s, p, 56)
    needed = f.load(s, p, 72)
    f.branch(f.op("compare.eq", needed, f.const(1)), "left",
             [s, y, seed, retain, startnode, a, b], "right_gate",
             [s, y, seed, retain, startnode, a, b, f.const(0)])
    s, y, seed, retain, startnode, a, b = f.block(
        "left", args("s", "output", "seed", "retain", "startnode", "a", "b"))
    ga = f.own("contribution", s, a, b, y, seed, f.const(0))
    f.branch(f.op("compare.ne", ga, f.const(0)), "right_gate",
             [s, y, seed, retain, startnode, a, b, ga], "zero", [])
    s, y, seed, retain, startnode, a, b, ga = f.block(
        "right_gate", args("s", "output", "seed", "retain", "startnode", "a", "b", "ga"))
    needed = f.load(s, f.call("dptr", s, y), 80)
    f.branch(f.op("compare.eq", needed, f.const(1)), "right",
             [s, y, seed, retain, startnode, a, b, ga], "accumulate",
             [s, y, retain, startnode, a, b, ga, f.const(0)])
    s, y, seed, retain, startnode, a, b, ga = f.block(
        "right", args("s", "output", "seed", "retain", "startnode", "a", "b", "ga"))
    gb = f.own("contribution", s, a, b, y, seed, f.const(1))
    f.branch(f.op("compare.ne", gb, f.const(0)), "accumulate",
             [s, y, retain, startnode, a, b, ga, gb], "zero", [])
    s, y, retain, startnode, a, b, ga, gb = f.block(
        "accumulate", args("s", "output", "retain", "startnode", "a", "b", "ga", "gb"))
    done = f.own("accumulate_pair", s, a, b, ga, gb)
    f.branch(f.op("compare.eq", done, f.const(1)), "save_policy",
             [s, y, retain, startnode], "zero", [])
    s, y, retain, startnode = f.block("save_policy", args("s", "output", "retain", "startnode"))
    f.branch(f.op("compare.eq", retain, f.const(0)), "release_saved",
             [s, y, startnode], "finish", [s, startnode])
    s, y, startnode = f.block("release_saved", args("s", "output", "startnode"))
    released = f.call("release_backward_saved_body", s, y)
    f.branch(f.op("compare.eq", released, f.const(1)), "finish", [s, startnode], "zero", [])
    s, startnode = f.block("finish", args("s", "startnode"))
    f.ret(f.call("finish_command", s, startnode))
    result(f, "zero", 0); error(f, "unsupported", 7); add(f)
    return out
