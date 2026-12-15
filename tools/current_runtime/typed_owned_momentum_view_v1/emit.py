#!/usr/bin/env python3
"""Author strict no-AD view gateways for owned typed momentum roots."""
import hashlib
import importlib.util
from pathlib import Path

HERE = Path(__file__).resolve().parent
AUTHOR = HERE.parent / "typed_owned_sgd_v1/emit.py"
AUTHOR_SHA = "6012453db666db371c626a7265666c9e69b1f3cbdd42b5014beb1f043ecfe75a"


def builder():
    raw = AUTHOR.read_bytes()
    if hashlib.sha256(raw).hexdigest() != AUTHOR_SHA:
        raise ValueError("complete fixed parent HIA author")
    spec = importlib.util.spec_from_file_location("momentum_view_fixed_author", AUTHOR)
    module = importlib.util.module_from_spec(spec)
    exec(compile(raw, str(AUTHOR), "exec", dont_inherit=True, optimize=0), module.__dict__)
    if AUTHOR.read_bytes() != raw:
        raise ValueError("parent HIA author changed")
    return module.F


def named(F, name, types):
    f = F(name, types)
    before = "fn tosgd_" + name + "("
    if not f.rows[0].startswith(before):
        raise ValueError("fixed author function header")
    f.rows[0] = f.rows[0].replace(before, "fn " + name + "(", 1)
    return f


def base_private(F):
    f = named(F, "rankn_views_base_private", ["mutbuf", "u64", "u64"])
    s, node, inc = f.args
    original = f.call("tmv_previous_views_base_private", s, node, inc)
    f.br(f.cmp("ne", original, f.c(0)), "original", [original], "owned", [s, node, inc])
    p, = f.block("original", ["u64"])
    f.ret(p)
    s, node, inc = f.block("owned", ["mutbuf", "u64", "u64"])
    p = f.call("rankn_previous_private_tensor", s, node, inc)
    s, node, p = f.req(f.cmp("ne", p, f.c(0)), [s, node, p])
    s, node, p = f.req(f.cmp("eq", f.call("tosgd_family", s), f.c(1)), [s, node, p])
    s, node, p = f.req(f.cmp("eq", f.call("tosgd_typed_node", s, node), f.c(1)), [s, node, p])
    s, p = f.req(f.cmp("eq", f.call("tosgd_momentum_valid", s, node), f.c(1)), [s, p])
    held = f.get(s, p, 600)
    # A base referenced through a true view must really have a retained child.
    f.ret(f.val("u64", "select", f.cmp("gt", held, f.c(0)), p, f.c(0)))
    return f.finish()


def admit(F):
    f = named(F, "rankn_views_admit", ["mutbuf", "u64"])
    s, node = f.args
    typed = f.call("tosgd_typed_node", s, node)
    f.br(f.cmp("eq", typed, f.c(1)), "typed", [s, node], "previous", [s, node])
    s, node = f.block("typed", ["mutbuf", "u64"])
    p = f.call("dptr", s, node)
    owned = f.get(s, p, 312)
    f.br(f.cmp("gt", owned, f.c(0)), "owned", [s, node, p], "previous", [s, node])
    s, node, p = f.block("owned", ["mutbuf", "u64", "u64"])
    # Do not admit AD leaves, gradients, malformed state or transient audit state.
    s, node, p = f.req(f.cmp("eq", f.call("tosgd_family", s), f.c(1)),
                      [s, node, p], bad="error7", badargs=[s])
    s, p = f.req(f.cmp("eq", f.call("tosgd_momentum_valid", s, node), f.c(1)),
                [s, p], bad="error7", badargs=[s])
    clean = f.both(f.cmp("eq", f.get(s, p, 336), f.c(0)),
                   f.cmp("eq", f.get(s, p, 616), f.c(0)))
    f.br(clean, "yes", [], "error7", [s])
    s, node = f.block("previous", ["mutbuf", "u64"])
    f.ret(f.call("tmv_previous_views_admit", s, node))
    return f.finish()


def build():
    F = builder()
    return base_private(F) + admit(F)


if __name__ == "__main__":
    print(build(), end="")
