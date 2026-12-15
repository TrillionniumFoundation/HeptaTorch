#!/usr/bin/env python3
"""Author native finite-config dampening/Nesterov numeric paths for owned SGD.

The parent routes remain complete aliases. This file owns only numeric/config
functions; the composer and captured-result protocol are maintained separately.
"""
from pathlib import Path
import hashlib
import importlib.util

HERE = Path(__file__).resolve().parent
BASE = HERE.parent / "typed_owned_sgd_v1" / "emit.py"
BASE_SHA = "6012453db666db371c626a7265666c9e69b1f3cbdd42b5014beb1f043ecfe75a"
assert hashlib.sha256(BASE.read_bytes()).hexdigest() == BASE_SHA
spec = importlib.util.spec_from_file_location("options_numeric_base", BASE)
base = importlib.util.module_from_spec(spec)
spec.loader.exec_module(base)
F = base.F
P = "tosgd_"
OP = P + "options_"
SENTINEL = 4294967295


def word_valid():
    f = F("word_valid", ["u64", "u64"])
    index, word = f.args
    nonnegative = f.either(f.cmp("lt", index, f.c(2)), f.cmp("eq", index, f.c(3)))
    f.br(nonnegative, "nonnegative", [word], "other", [index, word])
    word, = f.block("nonnegative", ["u64"])
    good = f.either(f.cmp("le", word, f.c(2139095039)), f.cmp("eq", word, f.c(2147483648)))
    f.ret(f.val("u64", "select", good, f.c(1), f.c(0)))
    index, word = f.block("other", ["u64", "u64"])
    f.br(f.cmp("eq", index, f.c(2)), "dampening", [word], "boolean", [index, word])
    word, = f.block("dampening", ["u64"])
    good = f.both(f.cmp("le", word, f.c(4294967295)),
                  f.cmp("le", f.call("absf", word), f.c(2139095039)))
    f.ret(f.val("u64", "select", good, f.c(1), f.c(0)))
    index, word = f.block("boolean", ["u64", "u64"])
    good = f.both(f.cmp("le", index, f.c(5)), f.cmp("le", word, f.c(1)))
    f.ret(f.val("u64", "select", good, f.c(1), f.c(0)))
    return f.finish()


def config():
    f = F("config", ["mutbuf", "u64"])
    s, group = f.args
    good = f.cmp("eq", f.c(0), f.c(0))
    for index in range(6):
        word = f.get(s, group, index * 8)
        valid = f.call(P + "word_valid", f.c(index), word)
        good = f.both(good, f.cmp("eq", valid, f.c(1)))
    s, = f.req(good, [s], bad="error7", badargs=[s])
    f.ret(f.c(1))
    return f.finish()


def router(capture):
    name = "try_occurrence" if capture else "occurrence"
    previous = OP + ("previous_try_occurrence" if capture else "previous_occurrence")
    f = F(name, ["mutbuf", "u64", "u64"])
    s, group, plan = f.args
    dampening = f.get(s, group, 16)
    nesterov = f.get(s, group, 32)
    enabled = f.either(f.cmp("ne", f.call("absf", dampening), f.c(0)),
                       f.cmp("ne", nesterov, f.c(0)))
    f.br(enabled, "options", [s, group, plan], "previous", [s, group, plan])
    s, group, plan = f.block("options", ["mutbuf", "u64", "u64"])
    f.ret(f.call(OP + "occurrence", s, group, plan, f.c(capture)))
    s, group, plan = f.block("previous", ["mutbuf", "u64", "u64"])
    f.ret(f.call(previous, s, group, plan))
    return f.finish()


def dampening_alpha():
    f = F("options_dampening_alpha", ["u64"])
    dampening, = f.args
    wide = f.call("widen32", dampening)
    f.ret(f.call("half_addsub_f64", f.c(4607182418800017408), wide, f.c(2), f.c(0)))
    return f.finish()


def alpha64_valid():
    f = F("options_alpha64_valid", ["u64", "u64"])
    alpha, dtype = f.args
    half = f.cmp("eq", dtype, f.c(5))
    bf = f.cmp("eq", dtype, f.c(6))
    maximum32 = f.val("u64", "select", half, f.c(0x477fe000), f.c(0x7f7f0000))
    maximum64 = f.call("widen32", maximum32)
    magnitude = f.op("bit.and", alpha, f.c(9223372036854775807))
    good = f.both(f.either(half, bf), f.cmp("le", magnitude, maximum64))
    f.ret(f.val("u64", "select", good, f.c(1), f.c(0)))
    return f.finish()


def alpha_cast():
    f = F("options_alpha_cast", ["u64", "u64"])
    alpha64, dtype = f.args
    narrowed = f.call("half_mul_cast", alpha64, f.c(4), dtype, f.c(32704))
    f.ret(f.call("half_mul_to_f32", narrowed, dtype))
    return f.finish()


def alpha_error():
    f = F("options_alpha_error", ["mutbuf", "u64", "u64"])
    s, capture, code = f.args
    f.br(f.cmp("eq", capture, f.c(1)), "caught", [code], "error7", [s])
    code, = f.block("caught", ["u64"])
    f.ret(code)
    return f.finish()


def finish_optional():
    f = F("options_finish_optional", ["mutbuf", "u64", "u64"])
    s, temporary, result = f.args
    f.br(f.cmp("eq", temporary, f.c(0)), "unchanged", [result],
         "temporary", [s, temporary, result])
    result, = f.block("unchanged", ["u64"])
    f.ret(result)
    s, temporary, result = f.block("temporary", ["mutbuf", "u64", "u64"])
    # Result zero is a transport failure: the inherited frame rollback owns it.
    # Every successful or captured result releases this temporary public handle.
    f.ret(f.call(P + "try_finish_update", s, temporary, result))
    return f.finish()


def update():
    f = F("options_update", ["mutbuf"] + ["u64"] * 4)
    s, p, g, lr, capture = f.args
    f.br(f.cmp("eq", capture, f.c(1)), "caught", [s, p, g, lr],
         "atomic", [s, p, g, lr])
    s, p, g, lr = f.block("caught", ["mutbuf"] + ["u64"] * 3)
    f.ret(f.call(P + "try_update", s, p, g, lr))
    s, p, g, lr = f.block("atomic", ["mutbuf"] + ["u64"] * 3)
    f.ret(f.call("tsgd229_update", s, p, g, lr))
    return f.finish()


def multiply():
    f = F("options_multiply", ["mutbuf", "u64", "u64"])
    s, momentum, mu = f.args
    good = f.call(P + "momentum_valid", s, momentum)
    s, momentum, mu = f.req(f.cmp("eq", good, f.c(1)), [s, momentum, mu],
                            bad="error9", badargs=[s])
    can = f.call("version_can_bump", s, momentum, f.c(1))
    s, momentum, mu = f.req(f.cmp("eq", can, f.c(1)), [s, momentum, mu])
    mp = f.call("dptr", s, momentum)
    n, dtype, data = f.get(s, mp, 8), f.get(s, mp, 576), f.get(s, mp, 16)
    span = f.op("int.mul.wrap", f.op("int.div.checked", n, f.c(32)), f.c(32))
    f.jump("loop", [s, momentum, n, dtype, data, mu, span, f.c(0)])
    s, momentum, n, dtype, data, mu, span, i = f.block("loop", ["mutbuf"] + ["u64"] * 7)
    f.br(f.cmp("lt", i, n), "element", [s, momentum, n, dtype, data, mu, span, i],
         "done", [s, momentum])
    s, momentum, n, dtype, data, mu, span, i = f.block("element", ["mutbuf"] + ["u64"] * 7)
    at = f.op("int.add.wrap", data, f.op("int.mul.wrap", i, f.c(2)))
    old = f.call("typed_load", s, at, f.c(2))
    widened = f.call("half_mul_to_f32", old, dtype)
    product = f.call("half_mul_f32", widened, mu, f.c(0))
    nanfill = f.val("u64", "select", f.cmp("lt", i, span), f.c(65535), f.c(32704))
    value = f.call("half_mul_cast", product, f.c(0), dtype, nanfill)
    wrote = f.call("typed_store", s, at, f.c(2), value)
    carry = [s, momentum, n, dtype, data, mu, span, i]
    s, momentum, n, dtype, data, mu, span, i = f.req(f.cmp("eq", wrote, f.c(1)), carry)
    f.jump("loop", [s, momentum, n, dtype, data, mu, span, f.op("int.add.wrap", i, f.c(1))])
    s, momentum = f.block("done", ["mutbuf", "u64"])
    f.ret(f.call("bump_version", s, momentum))
    return f.finish()


def add_tensor(allocate):
    """A separate typed add; existing-buffer writes bump Version exactly once."""
    name = "options_add_out" if allocate else "options_add_buffer"
    f = F(name, ["mutbuf"] + ["u64"] * 3)
    s, left, right, alpha = f.args
    momentum = right if allocate else left
    valid = f.call(P + "momentum_valid", s, momentum)
    s, left, right, alpha = f.req(f.cmp("eq", valid, f.c(1)), [s, left, right, alpha],
                                 bad="error9", badargs=[s])
    match = f.call("tb220_shape_matches", s, left, right)
    s, left, right, alpha = f.req(f.cmp("eq", match, f.c(1)), [s, left, right, alpha],
                                 bad="error9", badargs=[s])
    lp, rp = f.call("dptr", s, left), f.call("dptr", s, right)
    n, dtype = f.get(s, lp, 8), f.get(s, lp, 576)
    la, ra = f.get(s, lp, 16), f.get(s, rp, 16)
    if allocate:
        out = f.call("te_output", s, left)
        s, out, n, dtype, la, ra, alpha = f.req(
            f.cmp("ne", out, f.c(0)), [s, out, n, dtype, la, ra, alpha])
        op = f.call("dptr", s, out)
        oa = f.get(s, op, 16)
    else:
        can = f.call("version_can_bump", s, left, f.c(1))
        s, left, n, dtype, la, ra, alpha = f.req(
            f.cmp("eq", can, f.c(1)), [s, left, n, dtype, la, ra, alpha])
        out, oa = left, la
    span = f.op("int.mul.wrap", f.op("int.div.checked", n, f.c(32)), f.c(32))
    f.jump("loop", [s, out, n, dtype, la, ra, oa, alpha, span, f.c(0)])
    s, out, n, dtype, la, ra, oa, alpha, span, i = f.block("loop", ["mutbuf"] + ["u64"] * 9)
    f.br(f.cmp("lt", i, n), "element", [s, out, n, dtype, la, ra, oa, alpha, span, i],
         "done", [s, out])
    s, out, n, dtype, la, ra, oa, alpha, span, i = f.block("element", ["mutbuf"] + ["u64"] * 9)
    offset = f.op("int.mul.wrap", i, f.c(2))
    lv = f.call("typed_load", s, f.op("int.add.wrap", la, offset), f.c(2))
    rv = f.call("typed_load", s, f.op("int.add.wrap", ra, offset), f.c(2))
    value = f.call("tsgd229_value", lv, rv, alpha, dtype, i, span)
    wrote = f.call("typed_store", s, f.op("int.add.wrap", oa, offset), f.c(2), value)
    carry = [s, out, n, dtype, la, ra, oa, alpha, span, i]
    s, out, n, dtype, la, ra, oa, alpha, span, i = f.req(f.cmp("eq", wrote, f.c(1)), carry)
    f.jump("loop", [s, out, n, dtype, la, ra, oa, alpha, span, f.op("int.add.wrap", i, f.c(1))])
    s, out = f.block("done", ["mutbuf", "u64"])
    f.ret(out if allocate else f.call("bump_version", s, out))
    return f.finish()


def momentum_update():
    f = F("options_momentum_update", ["mutbuf"] + ["u64"] * 5)
    s, momentum, gradient, mu, damping, capture = f.args
    valid = f.call(P + "momentum_valid", s, momentum)
    s, momentum, gradient, mu, damping, capture = f.req(
        f.cmp("eq", valid, f.c(1)), [s, momentum, gradient, mu, damping, capture],
        bad="error9", badargs=[s])
    match = f.call("tb220_shape_matches", s, momentum, gradient)
    s, momentum, gradient, mu, damping, capture = f.req(
        f.cmp("eq", match, f.c(1)), [s, momentum, gradient, mu, damping, capture],
        bad="error9", badargs=[s])
    can = f.call("version_can_bump", s, momentum, f.c(2))
    s, momentum, gradient, mu, damping, capture = f.req(
        f.cmp("eq", can, f.c(1)), [s, momentum, gradient, mu, damping, capture])
    multiplied = f.call(OP + "multiply", s, momentum, mu)
    s, momentum, gradient, damping, capture = f.req(
        f.cmp("eq", multiplied, f.c(1)), [s, momentum, gradient, damping, capture])
    mp = f.call("dptr", s, momentum)
    dtype = f.get(s, mp, 576)
    # Intentionally after the whole multiply and its Version increment.
    alpha64 = f.call(OP + "dampening_alpha", damping)
    valid = f.call(OP + "alpha64_valid", alpha64, dtype)
    f.br(f.cmp("eq", valid, f.c(1)), "add", [s, momentum, gradient, alpha64, dtype],
         "overflow", [s, capture])
    s, momentum, gradient, alpha64, dtype = f.block("add", ["mutbuf"] + ["u64"] * 4)
    alpha = f.call(OP + "alpha_cast", alpha64, dtype)
    f.ret(f.call(OP + "add_buffer", s, momentum, gradient, alpha))
    s, capture = f.block("overflow", ["mutbuf", "u64"])
    f.ret(f.call(OP + "alpha_error", s, capture, f.c(4)))
    return f.finish()


def nesterov_gradient():
    f = F("options_nesterov_gradient", ["mutbuf"] + ["u64"] * 4)
    s, gradient, momentum, mu, capture = f.args
    gp = f.call("dptr", s, gradient)
    dtype = f.get(s, gp, 576)
    valid = f.call(P + "checked_alpha", mu, dtype)
    f.br(f.cmp("eq", valid, f.c(1)), "gradient", [s, gradient, momentum, mu, dtype],
         "overflow", [s, capture])
    s, gradient, momentum, mu, dtype = f.block("gradient", ["mutbuf"] + ["u64"] * 4)
    alpha = f.call(OP + "alpha_cast", f.call("widen32", mu), dtype)
    f.ret(f.call(OP + "add_out", s, gradient, momentum, alpha))
    s, capture = f.block("overflow", ["mutbuf", "u64"])
    f.br(f.cmp("eq", capture, f.c(1)), "caught", [], "error7", [s])
    f.block("caught")
    f.ret(f.c(SENTINEL))
    return f.finish()


def occurrence():
    f = F("options_occurrence", ["mutbuf"] + ["u64"] * 3)
    s, group, plan, capture = f.args
    s, group, plan, capture = f.req(
        f.cmp("le", capture, f.c(1)), [s, group, plan, capture], bad="error7", badargs=[s])
    p = f.get(s, plan)
    f.br(f.cmp("eq", p, f.c(0)), "yes", [], "present", [s, group, plan, capture, p])
    s, group, plan, capture, p = f.block("present", ["mutbuf"] + ["u64"] * 4)
    valid = f.call(P + "parameter_valid", s, p)
    s, group, plan, capture, p = f.req(
        f.cmp("eq", valid, f.c(1)), [s, group, plan, capture, p], bad="error7", badargs=[s])
    family = f.call("ua_family", s)
    s, group, plan, capture, p = f.req(
        f.cmp("eq", family, f.c(220)), [s, group, plan, capture, p], bad="error7", badargs=[s])
    g = f.call("gradient_binding", s, p)
    s, group, plan, capture, p, g = f.req(
        f.cmp("ne", g, f.c(0)), [s, group, plan, capture, p, g], bad="error9", badargs=[s])
    bound, grad = f.call("tb220_bound_base_valid", s, p), f.call("tb220_grad_valid", s, g)
    s, group, plan, capture, p, g = f.req(
        f.both(f.cmp("eq", bound, f.c(1)), f.cmp("eq", grad, f.c(1))),
        [s, group, plan, capture, p, g], bad="error7", badargs=[s])
    checked = f.call(P + "config", s, group)
    s, group, plan, capture, p, g = f.req(
        f.cmp("eq", checked, f.c(1)), [s, group, plan, capture, p, g])
    lr, mu = f.get(s, group), f.get(s, group, 8)
    damping, wd = f.get(s, group, 16), f.get(s, group, 24)
    nest, maximize = f.get(s, group, 32), f.get(s, group, 40)
    f.br(f.cmp("eq", f.call("absf", wd), f.c(0)), "without_decay",
         [s, plan, p, g, lr, mu, damping, nest, capture, maximize],
         "decay", [s, plan, p, g, lr, mu, damping, nest, capture, wd, maximize])
    s, plan, p, g, lr, mu, damping, nest, capture, wd, maximize = f.block(
        "decay", ["mutbuf"] + ["u64"] * 10)
    temporary = f.call(P + "try_weight_gradient", s, p, g, wd, maximize)
    s, plan, p, lr, mu, damping, nest, capture, temporary = f.req(
        f.cmp("ne", temporary, f.c(0)), [s, plan, p, lr, mu, damping, nest, capture, temporary])
    f.br(f.cmp("eq", temporary, f.c(SENTINEL)), "weight_error", [s, capture],
         "prepared", [s, plan, p, temporary, lr, mu, damping, nest, capture, temporary])
    s, capture = f.block("weight_error", ["mutbuf", "u64"])
    f.ret(f.call(OP + "alpha_error", s, capture, f.c(2)))
    s, plan, p, g, lr, mu, damping, nest, capture, maximize = f.block(
        "without_decay", ["mutbuf"] + ["u64"] * 9)
    f.br(f.cmp("eq", maximize, f.c(0)), "prepared",
         [s, plan, p, g, lr, mu, damping, nest, capture, f.c(0)],
         "maximize", [s, plan, p, g, lr, mu, damping, nest, capture])
    s, plan, p, g, lr, mu, damping, nest, capture = f.block(
        "maximize", ["mutbuf"] + ["u64"] * 8)
    temporary = f.call(P + "max_negative_gradient", s, g)
    s, plan, p, lr, mu, damping, nest, capture, temporary = f.req(
        f.cmp("ne", temporary, f.c(0)), [s, plan, p, lr, mu, damping, nest, capture, temporary])
    f.jump("prepared", [s, plan, p, temporary, lr, mu, damping, nest, capture, temporary])
    s, plan, p, g, lr, mu, damping, nest, capture, temporary = f.block(
        "prepared", ["mutbuf"] + ["u64"] * 9)
    f.br(f.cmp("eq", f.call("absf", mu), f.c(0)), "plain",
         [s, p, g, lr, capture, temporary],
         "momentum", [s, plan, p, g, lr, mu, damping, nest, capture, temporary])
    s, p, g, lr, capture, temporary = f.block("plain", ["mutbuf"] + ["u64"] * 5)
    result = f.call(OP + "update", s, p, g, lr, capture)
    f.ret(f.call(OP + "finish_optional", s, temporary, result))
    s, plan, p, g, lr, mu, damping, nest, capture, temporary = f.block(
        "momentum", ["mutbuf"] + ["u64"] * 9)
    m = f.get(s, plan, 8)
    f.br(f.cmp("eq", m, f.c(0)), "first",
         [s, plan, p, g, lr, mu, nest, capture, temporary],
         "later", [s, p, g, lr, mu, damping, nest, capture, temporary, m])
    s, plan, p, g, lr, mu, nest, capture, temporary = f.block(
        "first", ["mutbuf"] + ["u64"] * 8)
    m = f.call(P + "new_momentum", s, p, g)
    s, plan, p, g, lr, mu, nest, capture, temporary, m = f.req(
        f.cmp("ne", m, f.c(0)), [s, plan, p, g, lr, mu, nest, capture, temporary, m])
    f.put(s, plan, 8, m)
    f.put(s, plan, 24, f.c(1))
    f.jump("with_momentum", [s, p, g, lr, mu, nest, capture, temporary, m])
    s, p, g, lr, mu, damping, nest, capture, temporary, m = f.block(
        "later", ["mutbuf"] + ["u64"] * 9)
    result = f.call(OP + "momentum_update", s, m, g, mu, damping, capture)
    f.br(f.cmp("eq", result, f.c(1)), "with_momentum",
         [s, p, g, lr, mu, nest, capture, temporary, m], "finish", [s, temporary, result])
    s, p, g, lr, mu, nest, capture, temporary, m = f.block(
        "with_momentum", ["mutbuf"] + ["u64"] * 8)
    f.br(f.cmp("eq", nest, f.c(0)), "ordinary", [s, p, m, lr, capture, temporary],
         "nesterov", [s, p, g, m, lr, mu, capture, temporary])
    s, p, m, lr, capture, temporary = f.block("ordinary", ["mutbuf"] + ["u64"] * 5)
    result = f.call(OP + "update", s, p, m, lr, capture)
    f.jump("finish", [s, temporary, result])
    s, p, g, m, lr, mu, capture, temporary = f.block("nesterov", ["mutbuf"] + ["u64"] * 7)
    ng = f.call(OP + "nesterov_gradient", s, g, m, mu, capture)
    s, p, lr, capture, temporary, ng = f.req(
        f.cmp("ne", ng, f.c(0)), [s, p, lr, capture, temporary, ng])
    f.br(f.cmp("eq", ng, f.c(SENTINEL)), "nesterov_error", [s, temporary],
         "nesterov_update", [s, p, lr, capture, temporary, ng])
    s, temporary = f.block("nesterov_error", ["mutbuf", "u64"])
    f.jump("finish", [s, temporary, f.c(5)])
    s, p, lr, capture, temporary, ng = f.block(
        "nesterov_update", ["mutbuf"] + ["u64"] * 5)
    released = f.call(OP + "finish_optional", s, temporary, f.c(1))
    s, p, lr, capture, ng = f.req(
        f.cmp("eq", released, f.c(1)), [s, p, lr, capture, ng])
    result = f.call(OP + "update", s, p, ng, lr, capture)
    f.jump("finish", [s, ng, result])
    s, temporary, result = f.block("finish", ["mutbuf", "u64", "u64"])
    f.ret(f.call(OP + "finish_optional", s, temporary, result))
    return f.finish()


def authored():
    changed = [word_valid(), config(), router(0), router(1)]
    added = [dampening_alpha(), alpha64_valid(), alpha_cast(), alpha_error(),
             finish_optional(), update(), multiply(), add_tensor(False),
             add_tensor(True), momentum_update(), nesterov_gradient(), occurrence()]
    def table(items):
        return {text.split("(", 1)[0].removeprefix("fn "): text.encode() for text in items}
    return table(changed), table(added)


def main():
    changed, added = authored()
    (HERE / "numeric-changes.hepta").write_bytes(b"".join(changed.values()))
    (HERE / "numeric-kernels.hepta").write_bytes(b"".join(added.values()))


if __name__ == "__main__":
    main()
