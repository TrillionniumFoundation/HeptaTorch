#!/usr/bin/env python3
"""Compose native F64 matmul VJPs through existing unary and clone input chains."""
import argparse
import ast
import hashlib
import json
from pathlib import Path
import re

HERE = Path(__file__).resolve().parent
PARENT_SHA = "454104bf3d053f63a24ebf3604c83a5ecfe63b0385398beb0d1afac8db7b05d5"
PARENT_BYTES = 9470239
PREFIX = "f64mmunary2845_"
MM = "f64mmad2806_"
DSL_SHA = "22d882f38c00fed7d62746eb9d5c7f59826d900a4ba9f0cd84e7d7998a7c1e77"


def need(value, message):
    if not value:
        raise ValueError(message)


def pin(value):
    raw = value.encode() if isinstance(value, str) else value
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())


def main():
    parser = argparse.ArgumentParser(allow_abbrev=False)
    parser.add_argument("--parent", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--dsl", type=Path, default=HERE / "basis-hia-dsl.py")
    options = parser.parse_args()
    raw = options.parent.read_bytes()
    need(pin(raw) == dict(bytes=PARENT_BYTES, sha256=PARENT_SHA), "exact complete 2845 parent")
    text = raw.decode()
    pattern = r"^fn (\w+)\([^\n]*\n[\s\S]*?^end\n"
    matches = list(re.finditer(pattern, text, re.M))
    old = {match[1]: match[0] for match in matches}
    need(len(matches) == len(old) == 2845 and PREFIX not in text, "unique exact parent functions")
    dsl = options.dsl.read_bytes()
    need(pin(dsl) == dict(bytes=50301, sha256=DSL_SHA), "unchanged native HIA authoring DSL")
    tree = ast.parse(dsl)
    nodes = [node for node in tree.body if isinstance(node, (ast.FunctionDef, ast.ClassDef))
             and node.name in ("need", "args", "Function", "result", "error")]
    scope = dict(json=json, PREFIX=PREFIX)
    exec(compile(ast.Module(body=nodes, type_ignores=[]), str(options.dsl), "exec"), scope)
    Function, args, result, error = [scope[key] for key in ("Function", "args", "result", "error")]
    added, changed, originals = {}, {}, {}

    def eq(f, word, value):
        return f.op("compare.eq", word, f.const(value))

    def nz(f, word):
        return f.op("compare.ne", word, f.const(0))

    def add(f):
        need(f.name not in old and f.name not in added, "unique new helper")
        added[f.name] = f.done()

    def replace(name, f):
        need(name in old and name not in changed, "one existing function replacement")
        changed[name] = f.done().replace("fn " + f.name + "(", "fn " + name + "(", 1)
        alias = PREFIX + "previous_" + name
        originals[name] = old[name]
        added[alias] = old[name].replace("fn " + name + "(", "fn " + alias + "(", 1)

    # Structural admission permits only existing leaf/unary nodes and exact
    # clone nodes. Every parent edge is already required to descend by handle.
    f = Function("input_root", args("s", "node")); s, n = f.start
    f.jump("loop", [s, n])
    s, n = f.block("loop", args("s", "node"))
    f.branch(eq(f, f.call(MM + "previous_f64ad_node_valid", s, n), 1),
             "kind", [s, n], "clone", [s, n])
    s, n = f.block("kind", args("s", "node")); p = f.call("dptr", s, n)
    f.branch(eq(f, f.load(s, p, 40), 0), "done", [n], "parent", [s, p])
    s, n = f.block("clone", args("s", "node"))
    f.branch(eq(f, f.call(MM + "clone_valid", s, n), 1), "clone_parent", [s, n], "no", [])
    s, n = f.block("clone_parent", args("s", "node")); p = f.call("dptr", s, n)
    f.jump("parent", [s, p])
    s, p = f.block("parent", args("s", "p")); f.jump("loop", [s, f.load(s, p, 48)])
    n, = f.block("done", args("node")); f.ret(n)
    result(f, "no", 0); replace(MM + "leaf_base", f)

    # The complete chain is checked before the backward path allocates or
    # updates gradients. Forward admission does not require a live backward
    # graph: using a previously freed unary result is a valid forward action.
    f = Function("input_check", args("s", "node")); s, n = f.start
    f.jump("loop", [s, n])
    s, n = f.block("loop", args("s", "node"))
    f.branch(eq(f, f.call(MM + "previous_f64ad_node_valid", s, n), 1),
             "kind", [s, n], "clone", [s, n])
    s, n = f.block("kind", args("s", "node")); p = f.call("dptr", s, n); op = f.load(s, p, 40)
    f.branch(eq(f, op, 0), "yes", [], "live", [s, p, op])
    s, p, op = f.block("live", args("s", "p", "operation"))
    f.branch(eq(f, f.load(s, p, 328), 0), "saved", [s, p, op], "freed", [s])
    s, p, op = f.block("saved", args("s", "p", "operation"))
    token = f.choose(eq(f, op, 13), f.load(s, p, 280), f.load(s, p, 296))
    f.branch(eq(f, f.call("graph_saved_check", s, token), 1), "parent", [s, p], "zero", [])
    s, n = f.block("clone", args("s", "node"))
    f.branch(eq(f, f.call(MM + "clone_valid", s, n), 1), "clone_parent", [s, n], "unsupported", [s])
    s, n = f.block("clone_parent", args("s", "node")); p = f.call("dptr", s, n)
    f.jump("parent", [s, p])
    s, p = f.block("parent", args("s", "p")); f.jump("loop", [s, f.load(s, p, 48)])
    result(f, "yes", 1); result(f, "zero", 0)
    error(f, "freed", 5); error(f, "unsupported", 7); add(f)

    f = Function("preflight", args("s", "node")); s, n = f.start
    previous = PREFIX + "previous_" + MM + "preflight"
    f.branch(eq(f, f.call(previous, s, n), 1), "left", [s, n], "zero", [])
    s, n = f.block("left", args("s", "node")); p = f.call("dptr", s, n)
    f.branch(eq(f, f.own("input_check", s, f.load(s, p, 48)), 1), "right", [s, p], "zero", [])
    s, p = f.block("right", args("s", "p")); f.ret(f.own("input_check", s, f.load(s, p, 56)))
    result(f, "zero", 0); replace(MM + "preflight", f)

    # The native unary VJP allocates a new contribution. Retained input-node
    # gradients observe the incoming contribution before this edge's VJP.
    f = Function("unary_step", args("s", "node", "gradient", "retain")); s, n, g, retain = f.start
    following = f.call("f64ad_step", s, n, g)
    f.branch(nz(f, following), "row", [s, n, g, retain, following], "zero", [])
    s, n, g, retain, following = f.block("row", args("s", "node", "gradient", "retain", "following"))
    row = f.call("retained_row", s, n)
    f.branch(nz(f, row), "flag", [s, n, g, retain, following, row], "bad", [s])
    s, n, g, retain, following, row = f.block("flag", args("s", "node", "gradient", "retain", "following", "row"))
    flags = f.op("bit.and", f.call("so_uget", s, f.at(row, 56)), f.const(1))
    f.branch(eq(f, flags, 1), "copy_retained", [s, n, g, retain, following], "release", [s, n, retain, following])
    s, n, g, retain, following = f.block("copy_retained", args("s", "node", "gradient", "retain", "following"))
    # retain_grad owns an independent copy even when an InputBuffer merge has
    # already incremented the incoming contribution's Version.
    retained_copy = f.call("f64ad_seed", s, n, g)
    f.branch(nz(f, retained_copy), "accumulate", [s, n, retained_copy, retain, following], "zero", [])
    s, n, g, retain, following = f.block("accumulate", args("s", "node", "gradient", "retain", "following"))
    f.branch(eq(f, f.call("f64ad_accumulate", s, n, g), 1), "release", [s, n, retain, following], "zero", [])
    s, n, retain, following = f.block("release", args("s", "node", "retain", "following"))
    f.branch(eq(f, retain, 0), "drop", [s, n, following], "done", [following])
    s, n, following = f.block("drop", args("s", "node", "following"))
    f.branch(eq(f, f.call("release_backward_saved", s, n), 1), "done", [following], "zero", [])
    following, = f.block("done", args("following")); f.ret(following)
    result(f, "zero", 0); error(f, "bad", 9); add(f)

    # Reverse topological order ensures two branches merge before their shared
    # unary edge is evaluated and before any of its saved tensors are released.
    f = Function("input_backward", args("s", "left", "right", "lg", "rg", "retain"))
    s, left, right, lg, rg, retain = f.start
    left = f.choose(nz(f, lg), left, f.const(0)); right = f.choose(nz(f, rg), right, f.const(0))
    f.jump("loop", [s, left, right, lg, rg, retain])
    s, left, right, lg, rg, retain = f.block("loop", args("s", "left", "right", "lg", "rg", "retain"))
    f.branch(eq(f, f.op("bit.or", left, right), 0), "yes", [], "same", [s, left, right, lg, rg, retain])
    s, left, right, lg, rg, retain = f.block("same", args("s", "left", "right", "lg", "rg", "retain"))
    f.branch(f.op("compare.eq", left, right), "merge", [s, left, lg, rg, retain], "order", [s, left, right, lg, rg, retain])
    s, n, lg, rg, retain = f.block("merge", args("s", "node", "lg", "rg", "retain"))
    merged = f.call(MM + "shared_sum", s, n, lg, rg)
    f.branch(nz(f, merged), "loop", [s, n, f.const(0), merged, f.const(0), retain], "zero", [])
    s, left, right, lg, rg, retain = f.block("order", args("s", "left", "right", "lg", "rg", "retain"))
    choose_left = f.op("compare.gt", left, right)
    n = f.choose(choose_left, left, right); g = f.choose(choose_left, lg, rg)
    side = f.choose(choose_left, f.const(0), f.const(1)); p = f.call("dptr", s, n); op = f.load(s, p, 40)
    f.branch(eq(f, op, 0), "leaf", [s, left, right, lg, rg, retain, n, g, side],
             "edge", [s, left, right, lg, rg, retain, n, g, side, p, op])
    s, left, right, lg, rg, retain, n, g, side = f.block("leaf", args("s", "left", "right", "lg", "rg", "retain", "node", "gradient", "side"))
    f.branch(eq(f, f.call(MM + "leaf_accumulate", s, n, g), 1),
             "next", [s, left, right, lg, rg, retain, side, f.const(0), g], "zero", [])
    s, left, right, lg, rg, retain, n, g, side, p, op = f.block("edge", args("s", "left", "right", "lg", "rg", "retain", "node", "gradient", "side", "p", "operation"))
    f.branch(eq(f, op, 17), "clone", [s, left, right, lg, rg, retain, n, g, side],
             "unary", [s, left, right, lg, rg, retain, n, g, side, f.load(s, p, 48)])
    s, left, right, lg, rg, retain, n, g, side = f.block("clone", args("s", "left", "right", "lg", "rg", "retain", "node", "gradient", "side"))
    parent = f.call(MM + "clone_step", s, n, g, retain)
    f.branch(nz(f, parent), "next", [s, left, right, lg, rg, retain, side, parent, g], "zero", [])
    s, left, right, lg, rg, retain, n, g, side, parent = f.block("unary", args("s", "left", "right", "lg", "rg", "retain", "node", "gradient", "side", "parent"))
    following = f.own("unary_step", s, n, g, retain)
    f.branch(nz(f, following), "next", [s, left, right, lg, rg, retain, side, parent, following], "zero", [])
    s, left, right, lg, rg, retain, side, parent, following = f.block("next", args("s", "left", "right", "lg", "rg", "retain", "side", "parent", "following"))
    choose_left = eq(f, side, 0)
    left = f.choose(choose_left, parent, left); right = f.choose(choose_left, right, parent)
    lg = f.choose(choose_left, following, lg); rg = f.choose(choose_left, rg, following)
    f.jump("loop", [s, left, right, lg, rg, retain])
    result(f, "yes", 1); result(f, "zero", 0); replace(MM + "input_backward", f)

    emitted = text
    for name, body in changed.items():
        need(emitted.count(old[name]) == 1, "whole original replacement")
        emitted = emitted.replace(old[name], body, 1)
    emitted += "".join(added.values())
    inverse = emitted
    for body in reversed(list(added.values())):
        need(inverse.endswith(body), "exact appended helper inverse")
        inverse = inverse[:-len(body)]
    for name, body in changed.items():
        need(inverse.count(body) == 1, "whole replacement inverse")
        inverse = inverse.replace(body, old[name], 1)
    need(inverse == text, "complete 2845 source recovered")
    result_matches = list(re.finditer(pattern, emitted, re.M))
    bodies = {match[1]: match[0] for match in result_matches}
    need(len(result_matches) == len(bodies) == 2850, "all 2850 unique native functions")
    arities = {name: len(re.match(r"^fn \w+\(([^)]*)\)", body)[1].split(","))
               if re.match(r"^fn \w+\(([^)]*)\)", body)[1] else 0 for name, body in bodies.items()}
    edges = {name: set() for name in bodies}; external = {}
    for name, body in bodies.items():
        for match in re.finditer(r'\bcall\(([^\n)]*)\) \{"function":"(\w+)"\}', body):
            count = len(match[1].split(",")) if match[1] else 0
            target = match[2]
            if target in bodies:
                need(count == arities[target], ("native call arity", name, target))
                edges[name].add(target)
            else:
                external.setdefault(target, set()).add(count)
    active, done = set(), set()
    def visit(name):
        need(name not in active, ("native call cycle", name))
        if name in done:
            return
        active.add(name)
        for target in edges[name]:
            visit(target)
        active.remove(name); done.add(name)
    for name in bodies:
        visit(name)
    options.output.mkdir(parents=True, exist_ok=False)
    (options.output / "aggregate.hepta").write_text(emitted)
    (options.output / "complete-delta.hepta").write_text("\n".join([*changed.values(), *added.values()]))
    report = dict(schema="heptatorch.f64-unary-input-matmul.source.v1", status="PASS_COMPLETE_SOURCE_INVERSE",
                  parent=pin(raw), source=pin(emitted), functions=len(bodies), added_functions=len(added),
                  changed_functions=list(changed), whole_parent_inverse=True,
                  whole_changed_original_bodies=originals, native_call_arity_checked=True,
                  native_call_DAG_checked=True, external_calls={key: sorted(value) for key, value in external.items()},
                  native_executed=False, full_pytorch_rewrite_complete=False)
    (options.output / "source-admission.json").write_text(json.dumps(report, sort_keys=True, indent=2) + "\n")
    print(json.dumps({key: report[key] for key in ("status", "source", "functions", "added_functions", "changed_functions")}), flush=True)


if __name__ == "__main__":
    main()
