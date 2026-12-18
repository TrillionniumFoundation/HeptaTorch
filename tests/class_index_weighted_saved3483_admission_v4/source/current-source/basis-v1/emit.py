#!/usr/bin/env python3
"""Emit CPU F32 class-index weighted NLL and CE; all arithmetic runs in HIA."""
import importlib.util
from pathlib import Path

PREFIX = "classweight3471_"
GRAPH_KIND = 63270


def load_dsl():
    spec = importlib.util.spec_from_file_location(
        "classweight_original_dsl", Path(__file__).with_name("basis-hia-dsl.py"))
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    module.PREFIX = PREFIX
    return module


def generate_core():
    dsl = load_dsl()
    F, args = dsl.Function, dsl.args
    emitted = []

    def add(f):
        emitted.append(f.done())

    def result(f, label, value):
        f.block(label, [])
        f.ret(f.const(value))

    def error(f, label, status):
        s, = f.block(label, args("s"))
        f.ret(f.call("terror", s, f.const(status)))

    def shape(f, s, x):
        p = f.call("dptr", s, x)
        rank = f.load(s, p)
        single = f.op("compare.eq", rank, f.const(1))
        count = f.choose(single, f.const(1), f.load(s, p, 96))
        classes = f.choose(single, f.load(s, p, 96), f.load(s, p, 104))
        return rank, count, classes

    def reduction_at(f, s, p):
        return f.op("bit.and", f.load(s, p, 184), f.const(3))

    def total_at(f, s, p):
        return f.op("int.shr.checked", f.load(s, p, 184), f.const(2))

    def set_total(f, s, p, value):
        packed = f.op("bit.or", reduction_at(f, s, p),
                      f.op("int.shl.checked", value, f.const(2)))
        f.put(s, p, 184, packed)

    # The complete original label/input/reduction admission is still executed.
    f = F("admit", args("s", "input", "target", "weight", "reduction", "ignore"))
    s, x, t, w, red, ig = f.start
    old = f.call("classnll3410_admit", s, x, t, red, ig)
    f.branch(f.op("compare.ne", old, f.const(0)), "weight", [s, x, w], "zero", [])
    s, x, w = f.block("weight", args("s", "input", "weight"))
    f.branch(f.op("compare.ne", f.call("valid_f32", s, w), f.const(0)),
             "shape", [s, x, w], "zero", [])
    s, x, w = f.block("shape", args("s", "input", "weight"))
    wp = f.call("dptr", s, w)
    _, _, classes = shape(f, s, x)
    okay = f.op("bool.and", f.op("compare.eq", f.load(s, wp), f.const(1)),
                f.op("compare.eq", f.load(s, wp, 96), classes))
    okay = f.op("bool.and", okay, f.op("compare.eq", f.load(s, wp, 8), classes))
    f.branch(okay, "constant", [s, w], "shape_error", [s])
    s, w = f.block("constant", args("s", "weight"))
    f.branch(f.op("compare.eq", f.load(s, f.call("dptr", s, w), 32), f.const(0)),
             "yes", [], "unsupported", [s])
    result(f, "yes", 1); result(f, "zero", 0)
    error(f, "shape_error", 2); error(f, "unsupported", 7); add(f)

    f = F("forward_none", args("s", "input", "target", "weight", "out", "ignore"))
    s, x, t, w, out, ig = f.start
    names = ("s", "input", "target", "weight", "out", "ignore", "row")
    f.jump("loop", [s, x, t, w, out, ig, f.const(0)])
    state = f.block("loop", args(*names)); s, x, t, w, out, ig, row = state
    _, count, _ = shape(f, s, x)
    f.branch(f.op("compare.lt", row, count), "label", state, "done", [s, out])
    state = f.block("label", args(*names)); s, x, t, w, out, ig, row = state
    label = f.call("tget", s, t, row)
    f.branch(f.op("compare.eq", label, ig), "write", state + [f.const(0)],
             "selected", state + [label])
    s, x, t, w, out, ig, row, label = f.block("selected", args(*names, "label"))
    _, _, classes = shape(f, s, x)
    i = f.op("int.add.wrap", f.op("int.mul.wrap", row, classes), label)
    value = f.call("native_softmax_exact_mul", f.call("negf", f.call("tget", s, x, i)),
                   f.call("tget", s, w, label))
    f.jump("write", [s, x, t, w, out, ig, row, value])
    s, x, t, w, out, ig, row, value = f.block("write", args(*names, "value"))
    data = f.load(s, f.call("dptr", s, out), 16)
    f.call("put4", s, f.op("int.add.wrap", data, f.op("int.mul.wrap", row, f.const(4))), value)
    f.jump("loop", [s, x, t, w, out, ig, f.op("int.add.wrap", row, f.const(1))])
    s, out = f.block("done", args("s", "out"))
    set_total(f, s, f.call("dptr", s, out), f.const(0))
    f.ret(f.const(1)); add(f)

    # Two independent eight-level cascades preserve each scalar accumulation
    # order without exceeding the original sixteen-argument native ABI.
    f = F("cascade", args("s", "input", "target", "weight", "ignore", "weight_only"))
    s, x, t, w, ig, only = f.start
    names = ("s", "input", "target", "weight", "ignore", "weight_only", "row")
    fields = names + tuple("p" + str(i) for i in range(8))
    f.jump("loop", [s, x, t, w, ig, only, f.const(0)] + [f.const(0) for _ in range(8)])
    state = f.block("loop", args(*fields)); s, x, t, w, ig, only, row, *sums = state
    _, count, _ = shape(f, s, x)
    f.branch(f.op("compare.lt", row, count), "label", state, "finish", sums)
    state = f.block("label", args(*fields)); s, x, t, w, ig, only, row, *sums = state
    label = f.call("tget", s, t, row)
    f.branch(f.op("compare.eq", label, ig), "next", state, "which", state)
    state = f.block("which", args(*fields)); s, x, t, w, ig, only, row, *sums = state
    f.branch(f.op("compare.ne", only, f.const(0)), "weight", state, "loss", state)
    state = f.block("weight", args(*fields)); s, x, t, w, ig, only, row, *sums = state
    label = f.call("tget", s, t, row)
    sums[0] = f.call("native_softmax_exact_add", sums[0], f.call("tget", s, w, label))
    f.jump("cascade0", [s, x, t, w, ig, only, row] + sums)
    state = f.block("loss", args(*fields)); s, x, t, w, ig, only, row, *sums = state
    label = f.call("tget", s, t, row); _, _, classes = shape(f, s, x)
    i = f.op("int.add.wrap", f.op("int.mul.wrap", row, classes), label)
    product = f.call("native_softmax_exact_mul", f.call("tget", s, x, i), f.call("tget", s, w, label))
    sums[0] = f.call("native_softmax_exact_sub", sums[0], product)
    f.jump("cascade0", [s, x, t, w, ig, only, row] + sums)
    for j in range(7):
        state = f.block("cascade" + str(j), args(*fields)); s, x, t, w, ig, only, row, *sums = state
        _, count, _ = shape(f, s, x)
        mask = f.call("classnll3410_batch_mask", count, f.const(j))
        f.branch(f.op("compare.eq", f.op("bit.and", row, mask), f.const(0)),
                 "carry" + str(j), state, "next", state)
        state = f.block("carry" + str(j), args(*fields)); s, x, t, w, ig, only, row, *sums = state
        sums[j + 1] = f.call("native_softmax_exact_add", sums[j + 1], sums[j])
        sums[j] = f.const(0)
        f.jump("cascade" + str(j + 1) if j < 6 else "next", [s, x, t, w, ig, only, row] + sums)
    state = f.block("next", args(*fields)); s, x, t, w, ig, only, row, *sums = state
    f.jump("loop", [s, x, t, w, ig, only, f.op("int.add.wrap", row, f.const(1))] + sums)
    sums = f.block("finish", args(*(f"p{i}" for i in range(8))))
    value = f.const(0)
    for part in sums:
        value = f.call("native_softmax_exact_add", value, part)
    f.ret(value); add(f)

    f = F("forward_reduced", args("s", "input", "target", "weight", "out", "ignore", "reduction"))
    s, x, t, w, out, ig, red = f.start
    _, count, _ = shape(f, s, x)
    f.branch(f.op("compare.eq", count, f.const(0)), "empty", [s, out, red],
             "sum", [s, x, t, w, out, ig, red])
    s, x, t, w, out, ig, red = f.block("sum", args("s", "input", "target", "weight", "out", "ignore", "reduction"))
    value = f.own("cascade", s, x, t, w, ig, f.const(0))
    total = f.own("cascade", s, x, t, w, ig, f.const(1))
    set_total(f, s, f.call("dptr", s, out), total)
    f.branch(f.op("compare.eq", red, f.const(1)), "mean", [s, out, value, total], "write", [s, out, value])
    s, out, value, total = f.block("mean", args("s", "out", "value", "total"))
    f.jump("write", [s, out, f.call("native_softmax_exact_div", value, total)])
    s, out, red = f.block("empty", args("s", "out", "reduction"))
    set_total(f, s, f.call("dptr", s, out), f.const(0))
    value = f.choose(f.op("compare.eq", red, f.const(1)), f.const(0x7fc00000), f.const(0))
    f.jump("write", [s, out, value])
    s, out, value = f.block("write", args("s", "out", "value"))
    f.call("put4", s, f.load(s, f.call("dptr", s, out), 16), value)
    f.ret(f.const(1)); add(f)

    f = F("nll", args("s", "input", "target", "weight", "reduction", "ignore"))
    s, x, t, w, red, ig = f.start
    names = ("s", "input", "target", "weight", "reduction", "ignore")
    f.branch(f.op("compare.ne", f.own("admit", s, x, t, w, red, ig), f.const(0)),
             "create", [s, x, t, w, red, ig], "zero", [])
    s, x, t, w, red, ig = f.block("create", args(*names))
    xp = f.call("dptr", s, x)
    vector = f.op("bool.and", f.op("compare.eq", f.load(s, xp), f.const(2)), f.op("compare.eq", red, f.const(0)))
    out = f.call("tnew", s, f.choose(vector, f.const(1), f.const(0)), f.at(xp, 96), f.load(s, xp, 32))
    f.branch(f.op("compare.ne", out, f.const(0)), "forward", [s, x, t, w, red, ig, out], "zero", [])
    s, x, t, w, red, ig, out = f.block("forward", args(*names, "out"))
    p = f.call("dptr", s, out); f.put(s, p, 176, ig); f.put(s, p, 184, red)
    vector = f.op("bool.and", f.op("compare.eq", f.load(s, f.call("dptr", s, x)), f.const(2)),
                  f.op("compare.eq", red, f.const(0)))
    f.branch(vector, "none", [s, x, t, w, red, ig, out], "reduced", [s, x, t, w, red, ig, out])
    s, x, t, w, red, ig, out = f.block("none", args(*names, "out"))
    f.own("forward_none", s, x, t, w, out, ig); f.jump("record", [s, x, t, w, out])
    s, x, t, w, red, ig, out = f.block("reduced", args(*names, "out"))
    f.own("forward_reduced", s, x, t, w, out, ig, red); f.jump("record", [s, x, t, w, out])
    s, x, t, w, out = f.block("record", args("s", "input", "target", "weight", "out"))
    recorded = f.call("record", s, out, f.const(GRAPH_KIND), x, t)
    f.branch(f.op("compare.ne", recorded, f.const(0)), "needs_saved", [s, x, t, w, out], "zero", [])
    s, x, t, w, out = f.block("needs_saved", args("s", "input", "target", "weight", "out"))
    f.branch(f.op("compare.ne", f.load(s, f.call("dptr", s, out), 32), f.const(0)),
             "save_input", [s, x, t, w, out], "done", [s, out])
    s, x, t, w, out = f.block("save_input", args("s", "input", "target", "weight", "out"))
    saved = f.call("saved_create", s, x, f.const(0)); f.put(s, f.call("dptr", s, out), 280, saved)
    f.branch(f.op("compare.ne", saved, f.const(0)), "save_target", [s, t, w, out], "zero", [])
    s, t, w, out = f.block("save_target", args("s", "target", "weight", "out"))
    saved = f.call("saved_create", s, t, f.const(0)); f.put(s, f.call("dptr", s, out), 288, saved)
    f.branch(f.op("compare.ne", saved, f.const(0)), "save_weight", [s, w, out], "zero", [])
    s, w, out = f.block("save_weight", args("s", "weight", "out"))
    # The existing Saved auxiliary word holds the admitted rank-one stride.
    # Saved retains the original Storage and Version, including a view offset.
    stride = f.load(s, f.call("dptr", s, w), 128)
    saved = f.call("saved_create", s, w, stride); f.put(s, f.call("dptr", s, out), 296, saved)
    f.branch(f.op("compare.ne", saved, f.const(0)), "done", [s, out], "zero", [])
    s, out = f.block("done", args("s", "out"))
    f.ret(f.choose(f.op("compare.eq", f.load(s, f.const(0)), f.const(0)), out, f.const(0)))
    result(f, "zero", 0); add(f)

    f = F("cross_entropy", args("s", "input", "target", "weight", "reduction", "ignore"))
    s, x, t, w, red, ig = f.start
    f.branch(f.op("compare.ne", f.own("admit", s, x, t, w, red, ig), f.const(0)),
             "log_softmax", [s, x, t, w, red, ig], "zero", [])
    s, x, t, w, red, ig = f.block("log_softmax", args(*names))
    axis = f.op("int.sub.wrap", f.load(s, f.call("dptr", s, x)), f.const(1))
    lp = f.call("softmax", s, f.const(21), x, axis)
    f.branch(f.op("compare.ne", lp, f.const(0)), "nll", [s, lp, t, w, red, ig], "zero", [])
    s, x, t, w, red, ig = f.block("nll", args(*names))
    f.ret(f.own("nll", s, x, t, w, red, ig)); result(f, "zero", 0); add(f)

    f = F("saved_weight", args("s", "node", "label")); s, node, label = f.start
    saved = f.load(s, f.call("dptr", s, node), 296)
    p = f.call("so_saved_live", s, saved)
    f.branch(f.op("compare.ne", p, f.const(0)), "span", [s, p, label], "bad", [s])
    s, p, label = f.block("span", args("s", "saved", "label"))
    span = f.call("so_uget", s, f.at(p, 48))
    f.branch(f.op("compare.ge", span, f.const(4)), "stride", [s, p, label, span], "bad", [s])
    s, p, label, span = f.block("stride", args("s", "saved", "label", "span"))
    stride = f.call("so_uget", s, f.at(p, 56))
    f.branch(f.op("compare.eq", label, f.const(0)), "read", [s, p, f.const(0)],
             "bound", [s, p, label, span, stride])
    s, p, label, span, stride = f.block("bound", args("s", "saved", "label", "span", "stride"))
    limit = f.op("int.div.checked", f.op("int.div.checked", f.op("int.sub.wrap", span, f.const(4)), f.const(4)), label)
    f.branch(f.op("compare.le", stride, limit), "offset", [s, p, label, stride], "bad", [s])
    s, p, label, stride = f.block("offset", args("s", "saved", "label", "stride"))
    relative = f.op("int.mul.wrap", f.op("int.mul.wrap", label, stride), f.const(4))
    f.jump("read", [s, p, relative])
    s, p, relative = f.block("read", args("s", "saved", "relative"))
    storage = f.call("so_storage_live", s, f.call("so_uget", s, f.at(p, 16)))
    data = f.call("so_uget", s, f.at(storage, 16))
    offset = f.call("so_uget", s, f.at(p, 40))
    address = f.op("int.add.wrap", f.op("int.add.wrap", data, offset), relative)
    address = f.op("int.add.wrap", f.const(1 << 63), address)
    f.ret(f.call("get4", s, address)); error(f, "bad", 9); add(f)

    f = F("backward", args("s", "node")); s, node = f.start
    f.branch(f.op("compare.ne", f.call("classnll3410_backward_check", s, node), f.const(0)),
             "loop", [s, node, f.const(0)], "zero", [])
    s, node, row = f.block("loop", args("s", "node", "row"))
    p = f.call("dptr", s, node); x = f.load(s, p, 48); _, count, _ = shape(f, s, x)
    f.branch(f.op("compare.lt", row, count), "label", [s, node, row], "yes", [])
    s, node, row = f.block("label", args("s", "node", "row"))
    p = f.call("dptr", s, node); label = f.call("tget", s, f.load(s, p, 56), row)
    f.branch(f.op("compare.eq", label, f.load(s, p, 176)), "next", [s, node, row],
             "selected", [s, node, row, label])
    s, node, row, label = f.block("selected", args("s", "node", "row", "label"))
    p = f.call("dptr", s, node); x = f.load(s, p, 48); red = reduction_at(f, s, p)
    rank, _, _ = shape(f, s, x)
    vector = f.op("bool.and", f.op("compare.eq", rank, f.const(2)), f.op("compare.eq", red, f.const(0)))
    pos = f.choose(vector, row, f.const(0))
    data = f.call("backward_getw", s, f.at(p, 160))
    grad = f.call("get4", s, f.op("int.add.wrap", data, f.op("int.mul.wrap", pos, f.const(4))))
    weight = f.own("saved_weight", s, node, label)
    f.branch(vector, "none", [s, node, row, label, grad, weight], "reduced", [s, node, row, label, grad, weight])
    names_b = ("s", "node", "row", "label", "grad", "weight")
    s, node, row, label, grad, weight = f.block("none", args(*names_b))
    value = f.call("native_softmax_exact_mul", f.call("negf", weight), grad)
    f.jump("accumulate", [s, node, row, label, value])
    s, node, row, label, grad, weight = f.block("reduced", args(*names_b))
    p = f.call("dptr", s, node)
    f.branch(f.op("compare.eq", reduction_at(f, s, p), f.const(1)),
             "mean", [s, node, row, label, grad, weight], "negate", [s, node, row, label, grad, weight])
    s, node, row, label, grad, weight = f.block("mean", args(*names_b))
    grad = f.call("native_softmax_exact_div", grad, total_at(f, s, f.call("dptr", s, node)))
    f.jump("negate", [s, node, row, label, grad, weight])
    s, node, row, label, grad, weight = f.block("negate", args(*names_b))
    value = f.call("native_softmax_exact_mul", weight, f.call("negf", grad))
    f.jump("accumulate", [s, node, row, label, value])
    s, node, row, label, value = f.block("accumulate", args("s", "node", "row", "label", "value"))
    x = f.load(s, f.call("dptr", s, node), 48); _, _, classes = shape(f, s, x)
    index = f.op("int.add.wrap", f.op("int.mul.wrap", row, classes), label)
    f.call("gadd", s, x, index, value)
    f.branch(f.op("compare.eq", f.load(s, f.const(0)), f.const(0)), "next", [s, node, row], "zero", [])
    s, node, row = f.block("next", args("s", "node", "row"))
    f.jump("loop", [s, node, f.op("int.add.wrap", row, f.const(1))])
    result(f, "yes", 1); result(f, "zero", 0); add(f)
    return emitted
