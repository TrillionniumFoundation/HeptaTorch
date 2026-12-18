#!/usr/bin/env python3
"""Six explicit complete-function wrappers; all prior bodies retained as aliases."""
import importlib.util
from pathlib import Path

WRAPPED = ("classnll3410_admit", "classnll3410_nll", "classnll3410_cross_entropy",
           "classweight3471_nll", "classweight3471_cross_entropy", "classnll3410_backward")

def derive(old):
    spec = importlib.util.spec_from_file_location("classnd_emit", Path(__file__).with_name("emit.py"))
    E = importlib.util.module_from_spec(spec); spec.loader.exec_module(E)
    D = E.load_dsl(); F, args, P = D.Function, D.args, E.PREFIX
    added, replaced, inverses = {}, {}, []
    for name in WRAPPED:
        alias = P + "previous_" + name
        before, after = "fn " + name + "(", "fn " + alias + "("
        if old[name].count(before) != 1 or after in old[name] or alias in old:
            raise ValueError("unique complete predecessor declaration: " + name)
        body = old[name].replace(before, after, 1)
        if body.replace(after, before, 1) != old[name]:
            raise ValueError("whole predecessor alias inverse: " + name)
        added[alias] = body
        inverses.append(dict(original=name, alias=alias, before=before, after=after,
                             complete_original_inverse=True))

    def wrap(name, f):
        raw = f.done()
        if raw.count("fn " + f.name + "(") != 1:
            raise ValueError("one generated wrapper")
        replaced[name] = raw.replace("fn " + f.name + "(", "fn " + name + "(", 1)

    for name in WRAPPED[:-1]:
        weighted = name.startswith("classweight")
        names = ("s", "input", "target") + (("weight",) if weighted else ()) + ("reduction", "ignore")
        f = F("dispatch_" + name, args(*names))
        state = f.start; s, x = state[:2]
        f.branch(f.op("compare.ne", f.call("valid_f32", s, x), f.const(0)), "rank", state, "zero", [])
        state = f.block("rank", args(*names)); s, x = state[:2]
        rank = f.load(s, f.call("dptr", s, x))
        f.branch(f.op("compare.gt", rank, f.const(2)), "spatial", state, "previous", state)
        state = f.block("spatial", args(*names))
        if name == "classnll3410_admit":
            f.ret(f.own("admit", *state))
        else:
            suffix = "cross_entropy" if name.endswith("cross_entropy") else "nll"
            if weighted:
                f.ret(f.own(suffix, *state))
            else:
                s, x, t, red, ig = state
                f.ret(f.own(suffix, s, x, t, f.const(0), red, ig))
        state = f.block("previous", args(*names)); f.ret(f.own("previous_" + name, *state))
        f.block("zero", []); f.ret(f.const(0)); wrap(name, f)

    # This entry is reached through the unchanged generic partial/ordinary
    # graph checks. The spatial kernel itself repeats the complete old check.
    name = "classnll3410_backward"
    f = F("dispatch_backward", args("s", "node")); s, node = f.start
    parent = f.load(s, f.call("dptr", s, node), 48)
    rank = f.load(s, f.call("dptr", s, parent))
    f.branch(f.op("compare.gt", rank, f.const(2)), "spatial", [s, node], "previous", [s, node])
    s, node = f.block("spatial", args("s", "node")); f.ret(f.own("backward", s, node))
    s, node = f.block("previous", args("s", "node")); f.ret(f.own("previous_" + name, s, node))
    wrap(name, f)
    return added, replaced, inverses
