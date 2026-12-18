#!/usr/bin/env python3
"""Versioned public weighted dispatch with complete original function aliases."""
import importlib.util
from pathlib import Path


def derive(old):
    spec = importlib.util.spec_from_file_location("classweight_emit", Path(__file__).with_name("emit.py"))
    E = importlib.util.module_from_spec(spec); spec.loader.exec_module(E)
    D = E.load_dsl(); F, args, P = D.Function, D.args, E.PREFIX
    new, replaced, inverses = {}, {}, []

    def add(f):
        if f.name in old or f.name in new:
            raise ValueError("fresh weighted function")
        new[f.name] = f.done()

    def wrap(name, f):
        body = f.done()
        replaced[name] = body.replace("fn " + f.name + "(", "fn " + name + "(", 1)

    def zero(f):
        f.block("zero", []); f.ret(f.const(0))

    for name in ("classnll3410_backward", "classnll3410_backward_check", "classnll3410_wire"):
        alias = P + "previous_" + name
        before, after = "fn " + name + "(", "fn " + alias + "("
        if old[name].count(before) != 1 or after in old[name]:
            raise ValueError("unique whole original declaration")
        new[alias] = old[name].replace(before, after, 1)
        if new[alias].replace(after, before, 1) != old[name]:
            raise ValueError("complete original alias inverse")
        inverses.append(dict(original=name, alias=alias, before=before, after=after,
                             complete_original_inverse=True))

    f = F("backward_dispatch", args("s", "node")); s, node = f.start
    p = f.call("dptr", s, node)
    f.branch(f.op("compare.ne", f.load(s, p, 296), f.const(0)), "weighted", [s, node], "previous", [s, node])
    s, node = f.block("weighted", args("s", "node")); f.ret(f.own("backward", s, node))
    s, node = f.block("previous", args("s", "node")); f.ret(f.own("previous_classnll3410_backward", s, node))
    wrap("classnll3410_backward", f)

    f = F("check_dispatch", args("s", "node")); s, node = f.start
    original = f.own("previous_classnll3410_backward_check", s, node)
    f.branch(f.op("compare.ne", original, f.const(0)), "weight", [s, node, original], "zero", [])
    s, node, original = f.block("weight", args("s", "node", "original"))
    saved = f.load(s, f.call("dptr", s, node), 296)
    f.branch(f.op("compare.ne", saved, f.const(0)), "check", [s, saved], "done", [original])
    s, saved = f.block("check", args("s", "saved")); f.ret(f.call("graph_saved_check", s, saved))
    original, = f.block("done", args("original")); f.ret(original)
    zero(f); wrap("classnll3410_backward_check", f)

    # All version-one records execute the complete original wire function.
    # Version two requires a real weight handle; the original version-two
    # missing-weight refusals remain refusals with the same status and frame.
    f = F("wire_dispatch", args("r", "o", "s", "rec", "at", "floor"))
    r, o, s, rec, at, floor = f.start
    version = f.call("getr", r, f.at(rec, 8))
    f.branch(f.op("compare.eq", version, f.const(2)), "weighted", [r, o, s, rec, at, floor],
             "previous", [r, o, s, rec, at, floor])
    r, o, s, rec, at, floor = f.block("weighted", args("r", "o", "s", "rec", "at", "floor"))
    f.ret(f.own("wire", r, o, s, rec, at, floor))
    r, o, s, rec, at, floor = f.block("previous", args("r", "o", "s", "rec", "at", "floor"))
    f.ret(f.own("previous_classnll3410_wire", r, o, s, rec, at, floor))
    wrap("classnll3410_wire", f)

    f = F("wire", args("r", "o", "s", "rec", "at", "floor"))
    r, o, s, rec, at, floor = f.start
    op = f.call("getr", r, rec)
    space = f.call("rankn_response_space", s, o, at, f.const(0))
    f.branch(f.op("compare.ne", space, f.const(0)), "header", [r, o, s, rec, at, op], "no_space", [at])
    r, o, s, rec, at, op = f.block("header", args("r", "o", "s", "rec", "at", "op"))
    version = f.call("getr", r, f.at(rec, 8))
    weight = f.call("getr", r, f.at(rec, 48))
    tail = f.call("getr", r, f.at(rec, 56))
    okay = f.op("bool.and", f.op("compare.eq", version, f.const(2)), f.op("compare.ne", weight, f.const(0)))
    okay = f.op("bool.and", okay, f.op("compare.eq", tail, f.const(0)))
    f.branch(okay, "input", [r, o, s, rec, at, op], "format", [s, o, at, op])
    r, o, s, rec, at, op = f.block("input", args("r", "o", "s", "rec", "at", "op"))
    start = f.load(s, f.const(8)); x = f.call("wire_node", r, s, f.at(rec, 16))
    f.branch(f.op("compare.ne", x, f.const(0)), "target", [r, o, s, rec, at, op, start, x], "failed", [s, o, at, op])
    r, o, s, rec, at, op, start, x = f.block("target", args("r", "o", "s", "rec", "at", "op", "startnode", "input"))
    t = f.call("wire_node", r, s, f.at(rec, 24))
    f.branch(f.op("compare.ne", t, f.const(0)), "weight", [r, o, s, rec, at, op, start, x, t], "failed", [s, o, at, op])
    r, o, s, rec, at, op, start, x, t = f.block("weight", args("r", "o", "s", "rec", "at", "op", "startnode", "input", "target"))
    w = f.call("wire_node", r, s, f.at(rec, 48))
    f.branch(f.op("compare.ne", w, f.const(0)), "kernel", [r, o, s, rec, at, op, start, x, t, w], "failed", [s, o, at, op])
    r, o, s, rec, at, op, start, x, t, w = f.block("kernel", args("r", "o", "s", "rec", "at", "op", "startnode", "input", "target", "weight"))
    red, ig = f.call("getr", r, f.at(rec, 32)), f.call("getr", r, f.at(rec, 40))
    f.branch(f.op("compare.eq", op, f.const(63270)), "nll", [s, o, at, op, start, x, t, w, red, ig],
             "ce", [s, o, at, op, start, x, t, w, red, ig])
    names = ("s", "o", "at", "op", "startnode", "input", "target", "weight", "reduction", "ignore")
    s, o, at, op, start, x, t, w, red, ig = f.block("nll", args(*names))
    out = f.own("nll", s, x, t, w, red, ig); f.jump("publish", [s, o, at, op, start, out])
    s, o, at, op, start, x, t, w, red, ig = f.block("ce", args(*names))
    out = f.own("cross_entropy", s, x, t, w, red, ig); f.jump("publish", [s, o, at, op, start, out])
    s, o, at, op, start, out = f.block("publish", args("s", "o", "at", "op", "startnode", "out"))
    f.branch(f.op("compare.ne", out, f.const(0)), "promote", [s, o, at, op, start, out], "failed", [s, o, at, op])
    s, o, at, op, start, out = f.block("promote", args("s", "o", "at", "op", "startnode", "out"))
    published = f.call("publish_tensor", s, out)
    f.branch(f.op("compare.ne", published, f.const(0)), "finish", [s, o, at, op, start, out], "failed", [s, o, at, op])
    s, o, at, op, start, out = f.block("finish", args("s", "o", "at", "op", "startnode", "out"))
    handle = f.call("rankn_created_result", s, out, start); f.jump("response", [s, o, at, op, handle])
    s, o, at, op = f.block("format", args("s", "o", "at", "op"))
    f.call("terror", s, f.const(7)); f.jump("failed", [s, o, at, op])
    s, o, at, op = f.block("failed", args("s", "o", "at", "op"))
    f.jump("response", [s, o, at, op, f.const(0)])
    s, o, at, op, handle = f.block("response", args("s", "o", "at", "op", "handle"))
    f.branch(f.op("compare.eq", op, f.const(63270)), "nll_response", [s, o, at, handle], "ce_response", [s, o, at, handle])
    s, o, at, handle = f.block("nll_response", args("s", "o", "at", "handle"))
    f.ret(f.call("classnll3410_nll_response", s, o, at, handle, f.const(0)))
    s, o, at, handle = f.block("ce_response", args("s", "o", "at", "handle"))
    f.ret(f.call("classnll3410_ce_response", s, o, at, handle, f.const(0)))
    at, = f.block("no_space", args("at")); f.ret(at); add(f)
    return new, replaced, inverses
