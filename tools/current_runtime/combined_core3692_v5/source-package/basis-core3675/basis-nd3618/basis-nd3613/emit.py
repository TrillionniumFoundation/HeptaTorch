#!/usr/bin/env python3
"""Emit normal CPU F32 rank3/rank4 class-index NLL and cross entropy."""
import importlib.util
from pathlib import Path

PREFIX = "classnd3595_"
GRAPH_KIND = 63270

def load_dsl():
    p = Path(__file__).with_name("basis-hia-dsl.py")
    spec = importlib.util.spec_from_file_location("classnd_original_hia_dsl", p)
    module = importlib.util.module_from_spec(spec); spec.loader.exec_module(module)
    module.PREFIX = PREFIX
    return module

def generate_core():
    D = load_dsl(); F, args = D.Function, D.args; emitted = []
    def add(f): emitted.append(f.done())
    def result(f, label, value):
        f.block(label, []); f.ret(f.const(value))
    def error(f, label, status):
        s, = f.block(label, args("s")); f.ret(f.call("terror", s, f.const(status)))
    def count(f, s, t): return f.load(s, f.call("dptr", s, t), 8)
    def spatial(f, s, x):
        p = f.call("dptr", s, x); rank = f.load(s, p)
        second = f.choose(f.op("compare.eq", rank, f.const(4)), f.load(s, p, 120), f.const(1))
        return f.op("int.mul.wrap", f.load(s, p, 112), second)
    def classes(f, s, x): return f.load(s, f.call("dptr", s, x), 104)
    def index(f, s, x, row, label):
        inner = spatial(f, s, x)
        batch, rest = f.op("int.div.checked", row, inner), f.op("int.rem.checked", row, inner)
        return f.op("int.add.wrap", f.op("int.mul.wrap",
            f.op("int.add.wrap", f.op("int.mul.wrap", batch, classes(f, s, x)), label), inner), rest)
    def reduction(f, s, p): return f.op("bit.and", f.load(s, p, 184), f.const(3))
    def set_total(f, s, p, total):
        f.put(s, p, 184, f.op("bit.or", reduction(f, s, p), f.op("int.shl.checked", total, f.const(2))))

    f = F("admit", args("s", "input", "target", "reduction", "ignore"))
    s, x, t, red, ig = f.start
    f.branch(f.op("compare.ne", f.call("valid_f32", s, x), f.const(0)),
             "target", [s, x, t, red, ig], "zero", [])
    s, x, t, red, ig = f.block("target", args("s", "input", "target", "reduction", "ignore"))
    f.branch(f.op("compare.ne", f.call("valid", s, t), f.const(0)),
             "dtype", [s, x, t, red, ig], "zero", [])
    s, x, t, red, ig = f.block("dtype", args("s", "input", "target", "reduction", "ignore"))
    tp = f.call("dptr", s, t)
    good = f.op("bool.and", f.op("compare.eq", f.call("tensor_dtype", s, t), f.const(2)),
                f.op("compare.eq", f.load(s, tp, 32), f.const(0)))
    good = f.op("bool.and", good, f.op("compare.le", red, f.const(2)))
    f.branch(good, "rank", [s, x, t, ig], "unsupported", [s])
    s, x, t, ig = f.block("rank", args("s", "input", "target", "ignore"))
    xp, tp = f.call("dptr", s, x), f.call("dptr", s, t)
    rank, tr = f.load(s, xp), f.load(s, tp)
    good = f.op("bool.and", f.op("compare.ge", rank, f.const(3)), f.op("compare.le", rank, f.const(4)))
    good = f.op("bool.and", good, f.op("compare.eq", tr, f.op("int.sub.wrap", rank, f.const(1))))
    good = f.op("bool.and", good, f.op("compare.eq", f.load(s, xp, 96), f.load(s, tp, 96)))
    f.branch(good, "shape", [s, x, t, ig, f.const(1)], "shape_error", [s])
    s, x, t, ig, axis = f.block("shape", args("s", "input", "target", "ignore", "axis"))
    f.branch(f.op("compare.lt", axis, f.load(s, f.call("dptr", s, t))),
             "dimension", [s, x, t, ig, axis], "classes", [s, x, t, ig])
    s, x, t, ig, axis = f.block("dimension", args("s", "input", "target", "ignore", "axis"))
    xp, tp = f.call("dptr", s, x), f.call("dptr", s, t); offset = f.op("int.mul.wrap", axis, f.const(8))
    left = f.load(s, f.op("int.add.wrap", f.at(xp, 104), offset))
    right = f.load(s, f.op("int.add.wrap", f.at(tp, 96), offset))
    f.branch(f.op("compare.eq", left, right),
             "shape", [s, x, t, ig, f.op("int.add.wrap", axis, f.const(1))], "shape_error", [s])
    s, x, t, ig = f.block("classes", args("s", "input", "target", "ignore"))
    c = classes(f, s, x)
    f.branch(f.op("compare.gt", c, f.const(0)), "labels", [s, t, c, ig], "unsupported", [s])
    s, t, c, ig = f.block("labels", args("s", "target", "classes", "ignore"))
    f.ret(f.call("classnll3410_labels_valid", s, t, c, ig))
    result(f, "zero", 0); error(f, "unsupported", 7); error(f, "shape_error", 2); add(f)

    f = F("admit_optional", args("s", "input", "target", "weight", "reduction", "ignore"))
    state = f.start; s, x, t, w, red, ig = state
    f.branch(f.op("compare.ne", w, f.const(0)), "weighted", state, "plain", [s, x, t, red, ig])
    state = f.block("weighted", args("s", "input", "target", "weight", "reduction", "ignore"))
    f.ret(f.call("classweight3471_admit", *state))
    state = f.block("plain", args("s", "input", "target", "reduction", "ignore"))
    f.ret(f.own("admit", *state)); add(f)

    f = F("weight_word", args("s", "weight", "label")); s, w, label = f.start
    f.branch(f.op("compare.eq", w, f.const(0)), "unit", [], "weighted", [s, w, label])
    s, w, label = f.block("weighted", args("s", "weight", "label")); f.ret(f.call("tget", s, w, label))
    result(f, "unit", 0x3f800000); add(f)

    f = F("selected_value", args("s", "input", "weight", "row", "label")); s, x, w, row, label = f.start
    value = f.call("tget", s, x, index(f, s, x, row, label))
    f.branch(f.op("compare.eq", w, f.const(0)), "plain", [value], "weighted", [s, w, label, value])
    value, = f.block("plain", args("value")); f.ret(value)
    s, w, label, value = f.block("weighted", args("s", "weight", "label", "value"))
    f.ret(f.call("native_softmax_exact_mul", value, f.call("tget", s, w, label))); add(f)

    f = F("active_count", args("s", "target", "ignore")); s, t, ig = f.start
    names = ("s", "target", "ignore", "row", "kept")
    f.jump("loop", [s, t, ig, f.const(0), f.const(0)])
    s, t, ig, row, kept = f.block("loop", args(*names))
    f.branch(f.op("compare.lt", row, count(f, s, t)), "label", [s, t, ig, row, kept], "done", [kept])
    s, t, ig, row, kept = f.block("label", args(*names)); label = f.call("tget", s, t, row)
    one = f.choose(f.op("compare.ne", label, ig), f.const(1), f.const(0))
    f.jump("loop", [s, t, ig, f.op("int.add.wrap", row, f.const(1)), f.op("int.add.wrap", kept, one)])
    kept, = f.block("done", args("kept")); f.ret(f.call("fromu", kept)); add(f)

    f = F("forward_none", args("s", "input", "target", "weight", "out", "ignore"))
    s, x, t, w, out, ig = f.start
    names = ("s", "input", "target", "weight", "out", "ignore", "row")
    f.jump("loop", [s, x, t, w, out, ig, f.const(0)])
    state = f.block("loop", args(*names)); s, x, t, w, out, ig, row = state
    f.branch(f.op("compare.lt", row, count(f, s, t)), "label", state, "done", [s, out])
    state = f.block("label", args(*names)); s, x, t, w, out, ig, row = state
    label = f.call("tget", s, t, row)
    f.branch(f.op("compare.eq", label, ig), "write", state + [f.const(0)], "selected", state + [label])
    s, x, t, w, out, ig, row, label = f.block("selected", args(*names, "label"))
    value = f.call("native_softmax_exact_mul", f.call("negf", f.call("tget", s, x, index(f, s, x, row, label))),
                   f.own("weight_word", s, w, label))
    f.jump("write", [s, x, t, w, out, ig, row, value])
    s, x, t, w, out, ig, row, value = f.block("write", args(*names, "value"))
    data = f.load(s, f.call("dptr", s, out), 16)
    f.call("put4", s, f.op("int.add.wrap", data, f.op("int.mul.wrap", row, f.const(4))), value)
    f.jump("loop", [s, x, t, w, out, ig, f.op("int.add.wrap", row, f.const(1))])
    s, out = f.block("done", args("s", "out"))
    set_total(f, s, f.call("dptr", s, out), f.const(0)); f.ret(f.const(1)); add(f)

    # LossNLL2d uses eight F32 partials in row order; ignored positions do not carry.
    f = F("cascade", args("s", "input", "target", "weight", "ignore", "weight_only"))
    s, x, t, w, ig, only = f.start
    fields = ("s", "input", "target", "weight", "ignore", "weight_only", "row") + tuple("p" + str(i) for i in range(8))
    f.jump("loop", [s, x, t, w, ig, only, f.const(0)] + [f.const(0) for _ in range(8)])
    state = f.block("loop", args(*fields)); s, x, t, w, ig, only, row, *sums = state
    f.branch(f.op("compare.lt", row, count(f, s, t)), "label", state, "finish", sums)
    state = f.block("label", args(*fields)); s, x, t, w, ig, only, row, *sums = state
    label = f.call("tget", s, t, row)
    f.branch(f.op("compare.eq", label, ig), "next", state, "which", state)
    state = f.block("which", args(*fields)); s, x, t, w, ig, only, row, *sums = state
    f.branch(f.op("compare.ne", only, f.const(0)), "weight", state, "loss", state)
    state = f.block("weight", args(*fields)); s, x, t, w, ig, only, row, *sums = state
    sums[0] = f.call("native_softmax_exact_add", sums[0], f.call("tget", s, w, f.call("tget", s, t, row)))
    f.jump("cascade0", [s, x, t, w, ig, only, row] + sums)
    state = f.block("loss", args(*fields)); s, x, t, w, ig, only, row, *sums = state
    value = f.own("selected_value", s, x, w, row, f.call("tget", s, t, row))
    sums[0] = f.call("native_softmax_exact_sub", sums[0], value)
    f.jump("cascade0", [s, x, t, w, ig, only, row] + sums)
    for j in range(7):
        state = f.block("cascade" + str(j), args(*fields)); s, x, t, w, ig, only, row, *sums = state
        mask = f.call("classnll3410_batch_mask", count(f, s, t), f.const(j))
        f.branch(f.op("compare.eq", f.op("bit.and", row, mask), f.const(0)), "carry" + str(j), state, "next", state)
        state = f.block("carry" + str(j), args(*fields)); s, x, t, w, ig, only, row, *sums = state
        sums[j + 1] = f.call("native_softmax_exact_add", sums[j + 1], sums[j]); sums[j] = f.const(0)
        f.jump("cascade" + str(j + 1) if j < 6 else "next", [s, x, t, w, ig, only, row] + sums)
    state = f.block("next", args(*fields)); s, x, t, w, ig, only, row, *sums = state
    f.jump("loop", [s, x, t, w, ig, only, f.op("int.add.wrap", row, f.const(1))] + sums)
    sums = f.block("finish", args(*(f"p{i}" for i in range(8)))); value = f.const(0)
    for part in sums: value = f.call("native_softmax_exact_add", value, part)
    f.ret(value); add(f)

    f = F("forward_reduced", args("s", "input", "target", "weight", "out", "ignore", "reduction"))
    s, x, t, w, out, ig, red = f.start
    f.branch(f.op("compare.eq", count(f, s, t), f.const(0)), "empty", [s, out, red], "sum", [s, x, t, w, out, ig, red])
    s, x, t, w, out, ig, red = f.block("sum", args("s", "input", "target", "weight", "out", "ignore", "reduction"))
    value = f.own("cascade", s, x, t, w, ig, f.const(0))
    f.branch(f.op("compare.ne", w, f.const(0)), "weighted_total", [s, x, t, w, out, ig, red, value],
             "plain_total", [s, t, out, ig, red, value])
    s, x, t, w, out, ig, red, value = f.block("weighted_total", args("s", "input", "target", "weight", "out", "ignore", "reduction", "value"))
    total = f.own("cascade", s, x, t, w, ig, f.const(1)); f.jump("total", [s, out, red, value, total])
    s, t, out, ig, red, value = f.block("plain_total", args("s", "target", "out", "ignore", "reduction", "value"))
    total = f.own("active_count", s, t, ig); f.jump("total", [s, out, red, value, total])
    s, out, red, value, total = f.block("total", args("s", "out", "reduction", "value", "total"))
    set_total(f, s, f.call("dptr", s, out), total)
    f.branch(f.op("compare.eq", red, f.const(1)), "mean", [s, out, value, total], "write", [s, out, value])
    s, out, value, total = f.block("mean", args("s", "out", "value", "total"))
    f.jump("write", [s, out, f.call("native_softmax_exact_div", value, total)])
    s, out, red = f.block("empty", args("s", "out", "reduction"))
    set_total(f, s, f.call("dptr", s, out), f.const(0))
    f.jump("write", [s, out, f.choose(f.op("compare.eq", red, f.const(1)), f.const(0x7fc00000), f.const(0))])
    s, out, value = f.block("write", args("s", "out", "value"))
    f.call("put4", s, f.load(s, f.call("dptr", s, out), 16), value); f.ret(f.const(1)); add(f)

    f = F("nll", args("s", "input", "target", "weight", "reduction", "ignore"))
    state = f.start; s, x, t, w, red, ig = state
    f.branch(f.op("compare.ne", f.own("admit_optional", *state), f.const(0)), "create", state, "zero", [])
    s, x, t, w, red, ig = f.block("create", args("s", "input", "target", "weight", "reduction", "ignore"))
    xp, tp = f.call("dptr", s, x), f.call("dptr", s, t)
    out_rank = f.choose(f.op("compare.eq", red, f.const(0)), f.load(s, tp), f.const(0))
    out = f.call("tnew", s, out_rank, f.at(tp, 96), f.load(s, xp, 32))
    f.branch(f.op("compare.ne", out, f.const(0)), "forward", [s, x, t, w, red, ig, out], "zero", [])
    s, x, t, w, red, ig, out = f.block("forward", args("s", "input", "target", "weight", "reduction", "ignore", "out"))
    op = f.call("dptr", s, out); f.put(s, op, 176, ig); f.put(s, op, 184, red)
    f.branch(f.op("compare.eq", red, f.const(0)), "none", [s, x, t, w, out, ig], "reduced", [s, x, t, w, out, ig, red])
    s, x, t, w, out, ig = f.block("none", args("s", "input", "target", "weight", "out", "ignore"))
    f.own("forward_none", s, x, t, w, out, ig); f.jump("record", [s, x, t, w, out])
    s, x, t, w, out, ig, red = f.block("reduced", args("s", "input", "target", "weight", "out", "ignore", "reduction"))
    f.own("forward_reduced", s, x, t, w, out, ig, red); f.jump("record", [s, x, t, w, out])
    s, x, t, w, out = f.block("record", args("s", "input", "target", "weight", "out"))
    okay = f.call("record", s, out, f.const(GRAPH_KIND), x, t)
    f.branch(f.op("compare.ne", okay, f.const(0)), "needs_saved", [s, x, t, w, out], "zero", [])
    s, x, t, w, out = f.block("needs_saved", args("s", "input", "target", "weight", "out"))
    req = f.load(s, f.call("dptr", s, out), 32)
    f.branch(f.op("compare.ne", req, f.const(0)), "save_input", [s, x, t, w, out], "done", [s, out])
    s, x, t, w, out = f.block("save_input", args("s", "input", "target", "weight", "out"))
    saved = f.call("saved_create", s, x, f.const(0)); f.put(s, f.call("dptr", s, out), 280, saved)
    f.branch(f.op("compare.ne", saved, f.const(0)), "save_target", [s, t, w, out], "zero", [])
    s, t, w, out = f.block("save_target", args("s", "target", "weight", "out"))
    saved = f.call("saved_create", s, t, f.const(0)); f.put(s, f.call("dptr", s, out), 288, saved)
    f.branch(f.op("compare.ne", saved, f.const(0)), "weight_needed", [s, w, out], "zero", [])
    s, w, out = f.block("weight_needed", args("s", "weight", "out"))
    f.branch(f.op("compare.ne", w, f.const(0)), "save_weight", [s, w, out], "done", [s, out])
    s, w, out = f.block("save_weight", args("s", "weight", "out"))
    saved = f.call("save_public", s, w); f.put(s, f.call("dptr", s, out), 296, saved)
    f.branch(f.op("compare.ne", saved, f.const(0)), "done", [s, out], "zero", [])
    s, out = f.block("done", args("s", "out"))
    f.ret(f.choose(f.op("compare.eq", f.load(s, f.const(0)), f.const(0)), out, f.const(0)))
    result(f, "zero", 0); add(f)

    f = F("cross_entropy", args("s", "input", "target", "weight", "reduction", "ignore"))
    state = f.start
    f.branch(f.op("compare.ne", f.own("admit_optional", *state), f.const(0)), "log_softmax", state, "zero", [])
    s, x, t, w, red, ig = f.block("log_softmax", args("s", "input", "target", "weight", "reduction", "ignore"))
    logp = f.call("softmax", s, f.const(21), x, f.const(1))
    f.branch(f.op("compare.ne", logp, f.const(0)), "nll", [s, logp, t, w, red, ig], "zero", [])
    state = f.block("nll", args("s", "input", "target", "weight", "reduction", "ignore")); f.ret(f.own("nll", *state))
    result(f, "zero", 0); add(f)

    f = F("saved_weight", args("s", "node", "label")); s, node, label = f.start
    saved = f.load(s, f.call("dptr", s, node), 296)
    f.branch(f.op("compare.ne", saved, f.const(0)), "weighted", [s, node, label], "unit", [])
    s, node, label = f.block("weighted", args("s", "node", "label"))
    f.ret(f.call("classweight3471_saved_weight", s, node, label)); result(f, "unit", 0x3f800000); add(f)

    f = F("backward", args("s", "node")); s, node = f.start
    okay = f.call("classnll3410_backward_check", s, node)
    f.branch(f.op("compare.ne", okay, f.const(0)), "loop", [s, node, f.const(0)], "zero", [])
    s, node, row = f.block("loop", args("s", "node", "row"))
    p = f.call("dptr", s, node); t = f.load(s, p, 56)
    f.branch(f.op("compare.lt", row, count(f, s, t)), "label", [s, node, row], "yes", [])
    s, node, row = f.block("label", args("s", "node", "row"))
    p = f.call("dptr", s, node); label = f.call("tget", s, f.load(s, p, 56), row)
    f.branch(f.op("compare.eq", label, f.load(s, p, 176)), "next", [s, node, row], "selected", [s, node, row, label])
    s, node, row, label = f.block("selected", args("s", "node", "row", "label"))
    p = f.call("dptr", s, node); red = reduction(f, s, p)
    is_none = f.op("compare.eq", red, f.const(0)); grad_index = f.choose(is_none, row, f.const(0))
    grad_data = f.call("backward_getw", s, f.at(p, 160))
    grad = f.call("get4", s, f.op("int.add.wrap", grad_data, f.op("int.mul.wrap", grad_index, f.const(4))))
    f.branch(is_none, "none", [s, node, row, label, grad], "reduced", [s, node, row, label, grad])
    s, node, row, label, grad = f.block("none", args("s", "node", "row", "label", "grad"))
    value = f.call("native_softmax_exact_mul", f.call("negf", f.own("saved_weight", s, node, label)), grad)
    f.jump("accumulate", [s, node, row, label, value])
    s, node, row, label, grad = f.block("reduced", args("s", "node", "row", "label", "grad"))
    p = f.call("dptr", s, node)
    f.branch(f.op("compare.eq", reduction(f, s, p), f.const(1)), "mean", [s, node, row, label, grad],
             "negate", [s, node, row, label, grad])
    s, node, row, label, grad = f.block("mean", args("s", "node", "row", "label", "grad"))
    total = f.op("int.shr.checked", f.load(s, f.call("dptr", s, node), 184), f.const(2))
    grad = f.call("native_softmax_exact_div", grad, total); f.jump("negate", [s, node, row, label, grad])
    s, node, row, label, grad = f.block("negate", args("s", "node", "row", "label", "grad"))
    grad = f.call("negf", grad); saved = f.load(s, f.call("dptr", s, node), 296)
    f.branch(f.op("compare.ne", saved, f.const(0)), "weighted", [s, node, row, label, grad],
             "accumulate", [s, node, row, label, grad])
    s, node, row, label, grad = f.block("weighted", args("s", "node", "row", "label", "grad"))
    value = f.call("native_softmax_exact_mul", grad, f.own("saved_weight", s, node, label))
    f.jump("accumulate", [s, node, row, label, value])
    s, node, row, label, value = f.block("accumulate", args("s", "node", "row", "label", "value"))
    x = f.load(s, f.call("dptr", s, node), 48)
    f.call("gadd", s, x, index(f, s, x, row, label), value)
    f.branch(f.op("compare.eq", f.load(s, f.const(0)), f.const(0)), "next", [s, node, row], "zero", [])
    s, node, row = f.block("next", args("s", "node", "row")); f.jump("loop", [s, node, f.op("int.add.wrap", row, f.const(1))])
    result(f, "yes", 1); result(f, "zero", 0); add(f)
    return emitted
