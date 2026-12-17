#!/usr/bin/env python3
"""Extend existing command 58 with native F64 matmul/unary partial backward."""
import argparse
import ast
import hashlib
import json
from pathlib import Path
import re

HERE = Path(__file__).resolve().parent
PARENT = dict(bytes=9482881, sha256="a570c2f9dcb71bb73c7267c05bf65973a8a4f93d492b731143e452795d8e990f")
PREFIX = "f64partial2850_"
MM = "f64mmad2806_"
DSL = dict(bytes=50301, sha256="22d882f38c00fed7d62746eb9d5c7f59826d900a4ba9f0cd84e7d7998a7c1e77")


def need(value, message):
    if not value:
        raise ValueError(message)


def pin(raw):
    raw = raw.encode() if isinstance(raw, str) else raw
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())


def main():
    parser = argparse.ArgumentParser(allow_abbrev=False)
    parser.add_argument("--parent", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--dsl", type=Path, default=HERE.parent / "f64_unary_input_matmul_ad_v1/basis-hia-dsl.py")
    options = parser.parse_args()
    raw = options.parent.read_bytes(); need(pin(raw) == PARENT, "complete exact unary-input parent")
    text = raw.decode(); pattern = r"^fn (\w+)\([^\n]*\n[\s\S]*?^end\n"
    matches = list(re.finditer(pattern, text, re.M)); old = {m[1]: m[0] for m in matches}
    need(len(matches) == len(old) == 2850 and PREFIX not in text, "complete 2850 parent functions")
    dsl = options.dsl.read_bytes(); need(pin(dsl) == DSL, "unchanged HIA authoring DSL")
    nodes = [n for n in ast.parse(dsl).body if isinstance(n, (ast.FunctionDef, ast.ClassDef))
             and n.name in ("need", "args", "Function", "result", "error")]
    scope = dict(json=json, PREFIX=PREFIX)
    exec(compile(ast.Module(body=nodes, type_ignores=[]), str(options.dsl), "exec"), scope)
    Function, args, result, error = [scope[n] for n in ("Function", "args", "result", "error")]
    added = {}

    def eq(f, word, value):
        return f.op("compare.eq", word, f.const(value))

    def nz(f, word):
        return f.op("compare.ne", word, f.const(0))

    def add(f):
        need(f.name not in old and f.name not in added, "unique helper")
        added[f.name] = f.done()

    # Retain hooks execute before the ready node's Saved-value check. They own a
    # separate copy, independent of the incoming buffer's identity and Version.
    f = Function("retain", args("s", "node", "gradient")); s, n, g = f.start
    row = f.call("retained_row", s, n)
    f.branch(nz(f, row), "flag", [s, n, g, row], "bad", [s])
    s, n, g, row = f.block("flag", args("s", "node", "gradient", "row"))
    flag = f.op("bit.and", f.call("so_uget", s, f.at(row, 56)), f.const(1))
    f.branch(eq(f, flag, 1), "copy", [s, n, g], "yes", [])
    s, n, g = f.block("copy", args("s", "node", "gradient")); copy = f.call("f64ad_seed", s, n, g)
    f.branch(nz(f, copy), "bind", [s, n, copy], "zero", [])
    s, n, copy = f.block("bind", args("s", "node", "copy")); f.ret(f.call("f64ad_accumulate", s, n, copy))
    result(f, "yes", 1); result(f, "zero", 0); error(f, "bad", 9); add(f)

    # Command 58 uses runtime error 10 for a released Saved role. Error 6 is an
    # actual Saved-Version mismatch; neither condition is preflighted globally.
    f = Function("check", args("s", "node")); s, n = f.start
    p = f.call("dptr", s, n)
    f.branch(eq(f, f.load(s, p, 328), 0), "kind", [s, n, p], "freed", [s])
    s, n, p = f.block("kind", args("s", "node", "p")); op = f.load(s, p, 40)
    f.branch(eq(f, op, 25), "matmul", [s, n], "unary", [s, p, op])
    s, n = f.block("matmul", args("s", "node"))
    f.ret(f.call("f64mmunary2845_previous_f64mmad2806_preflight", s, n))
    s, p, op = f.block("unary", args("s", "p", "operation"))
    token = f.choose(eq(f, op, 13), f.load(s, p, 280), f.load(s, p, 296))
    f.ret(f.call("graph_saved_check", s, token))
    error(f, "freed", 10); add(f)

    f = Function("unary", args("s", "node", "gradient", "retain")); s, n, g, retain = f.start
    f.branch(eq(f, f.own("retain", s, n, g), 1), "check", [s, n, g, retain], "zero", [])
    s, n, g, retain = f.block("check", args("s", "node", "gradient", "retain"))
    f.branch(eq(f, f.own("check", s, n), 1), "vjp", [s, n, g, retain], "zero", [])
    s, n, g, retain = f.block("vjp", args("s", "node", "gradient", "retain"))
    following = f.call("f64ad_step", s, n, g)
    f.branch(nz(f, following), "release", [s, n, following, retain], "zero", [])
    s, n, following, retain = f.block("release", args("s", "node", "following", "retain"))
    f.branch(eq(f, retain, 0), "drop", [s, n, following], "done", [following])
    s, n, following = f.block("drop", args("s", "node", "following"))
    f.branch(eq(f, f.call("release_backward_saved", s, n), 1), "done", [following], "zero", [])
    following, = f.block("done", args("following")); f.ret(following)
    result(f, "zero", 0); add(f)

    # With two nonbranching input chains, a leaf is ready when the other chain
    # cannot also reach it. Ready leaves get AccumulateGrad priority; other
    # nodes use descending construction order and merge at shared ancestors.
    f = Function("choose_left", args("s", "left", "right")); s, left, right = f.start
    f.branch(eq(f, left, 0), "no", [], "right", [s, left, right])
    s, left, right = f.block("right", args("s", "left", "right"))
    f.branch(eq(f, right, 0), "yes", [], "left_kind", [s, left, right])
    s, left, right = f.block("left_kind", args("s", "left", "right"))
    lp = f.call("dptr", s, left)
    f.branch(eq(f, f.load(s, lp, 40), 0), "left_ready", [s, left, right], "right_kind", [s, left, right])
    s, left, right = f.block("left_ready", args("s", "left", "right"))
    root = f.call(MM + "leaf_base", s, right)
    f.branch(f.op("compare.ne", root, left), "yes", [], "order", [left, right])
    s, left, right = f.block("right_kind", args("s", "left", "right"))
    rp = f.call("dptr", s, right)
    f.branch(eq(f, f.load(s, rp, 40), 0), "right_ready", [s, left, right], "order", [left, right])
    s, left, right = f.block("right_ready", args("s", "left", "right"))
    root = f.call(MM + "leaf_base", s, left)
    f.branch(f.op("compare.ne", root, right), "no", [], "order", [left, right])
    left, right = f.block("order", args("left", "right"))
    f.ret(f.choose(f.op("compare.gt", left, right), f.const(1), f.const(0)))
    result(f, "yes", 1); result(f, "no", 0); add(f)

    f = Function("count", args("o", "at", "leaf")); o, at, leaf = f.start
    f.put(o, at, 8, f.op("int.add.wrap", f.load(o, at, 8), f.const(1)))
    f.put(o, at, 16, f.op("int.add.wrap", f.load(o, at, 16), leaf)); f.ret(f.const(1)); add(f)

    f = Function("inputs", args("s", "o", "at", "left", "right", "lg", "rg", "retain"))
    s, o, at, left, right, lg, rg, retain = f.start
    left = f.choose(nz(f, lg), left, f.const(0)); right = f.choose(nz(f, rg), right, f.const(0))
    f.jump("loop", [s, o, at, left, right, lg, rg, retain])
    s, o, at, left, right, lg, rg, retain = f.block("loop", args("s", "o", "at", "left", "right", "lg", "rg", "retain"))
    f.branch(eq(f, f.op("bit.or", left, right), 0), "yes", [], "same", [s, o, at, left, right, lg, rg, retain])
    s, o, at, left, right, lg, rg, retain = f.block("same", args("s", "o", "at", "left", "right", "lg", "rg", "retain"))
    f.branch(f.op("compare.eq", left, right), "merge", [s, o, at, left, lg, rg, retain], "order", [s, o, at, left, right, lg, rg, retain])
    s, o, at, n, lg, rg, retain = f.block("merge", args("s", "o", "at", "node", "lg", "rg", "retain"))
    merged = f.call(MM + "shared_sum", s, n, lg, rg)
    f.branch(nz(f, merged), "loop", [s, o, at, n, f.const(0), merged, f.const(0), retain], "zero", [])
    s, o, at, left, right, lg, rg, retain = f.block("order", args("s", "o", "at", "left", "right", "lg", "rg", "retain"))
    choose = eq(f, f.own("choose_left", s, left, right), 1)
    n = f.choose(choose, left, right); g = f.choose(choose, lg, rg); side = f.choose(choose, f.const(0), f.const(1))
    p = f.call("dptr", s, n); op = f.load(s, p, 40)
    # Set the candidate failing opcode before execution; it is cleared only
    # when the entire backward traversal completes successfully.
    f.put(o, at, 24, op)
    f.branch(eq(f, op, 0), "leaf", [s, o, at, left, right, lg, rg, retain, n, g, side],
             "edge", [s, o, at, left, right, lg, rg, retain, n, g, side, p, op])
    s, o, at, left, right, lg, rg, retain, n, g, side = f.block("leaf", args("s", "o", "at", "left", "right", "lg", "rg", "retain", "node", "gradient", "side"))
    f.branch(eq(f, f.call(MM + "leaf_accumulate", s, n, g), 1), "leaf_count",
             [s, o, at, left, right, lg, rg, retain, side, g], "zero", [])
    s, o, at, left, right, lg, rg, retain, side, g = f.block("leaf_count", args("s", "o", "at", "left", "right", "lg", "rg", "retain", "side", "gradient"))
    f.own("count", o, at, f.const(1))
    f.jump("next", [s, o, at, left, right, lg, rg, retain, side, f.const(0), g])
    s, o, at, left, right, lg, rg, retain, n, g, side, p, op = f.block("edge", args("s", "o", "at", "left", "right", "lg", "rg", "retain", "node", "gradient", "side", "p", "operation"))
    parent = f.load(s, p, 48)
    f.branch(eq(f, op, 17), "clone", [s, o, at, left, right, lg, rg, retain, n, g, side],
             "unary", [s, o, at, left, right, lg, rg, retain, n, g, side, parent])
    s, o, at, left, right, lg, rg, retain, n, g, side = f.block("clone", args("s", "o", "at", "left", "right", "lg", "rg", "retain", "node", "gradient", "side"))
    parent = f.call(MM + "clone_step", s, n, g, retain)
    f.branch(nz(f, parent), "edge_count", [s, o, at, left, right, lg, rg, retain, side, parent, g], "zero", [])
    s, o, at, left, right, lg, rg, retain, n, g, side, parent = f.block("unary", args("s", "o", "at", "left", "right", "lg", "rg", "retain", "node", "gradient", "side", "parent"))
    following = f.own("unary", s, n, g, retain)
    f.branch(nz(f, following), "edge_count", [s, o, at, left, right, lg, rg, retain, side, parent, following], "zero", [])
    s, o, at, left, right, lg, rg, retain, side, parent, following = f.block("edge_count", args("s", "o", "at", "left", "right", "lg", "rg", "retain", "side", "parent", "following"))
    f.own("count", o, at, f.const(0))
    f.jump("next", [s, o, at, left, right, lg, rg, retain, side, parent, following])
    s, o, at, left, right, lg, rg, retain, side, parent, following = f.block("next", args("s", "o", "at", "left", "right", "lg", "rg", "retain", "side", "parent", "following"))
    choose = eq(f, side, 0)
    left = f.choose(choose, parent, left); right = f.choose(choose, right, parent)
    lg = f.choose(choose, following, lg); rg = f.choose(choose, rg, following)
    f.jump("loop", [s, o, at, left, right, lg, rg, retain])
    result(f, "yes", 1); result(f, "zero", 0); add(f)

    f = Function("matmul", args("s", "o", "at", "node", "seed", "retain")); s, o, at, n, g, retain = f.start
    f.put(o, at, 24, f.const(25))
    f.branch(eq(f, f.own("retain", s, n, g), 1), "check", [s, o, at, n, g, retain], "zero", [])
    s, o, at, n, g, retain = f.block("check", args("s", "o", "at", "node", "seed", "retain"))
    f.branch(eq(f, f.own("check", s, n), 1), "left_flag", [s, o, at, n, g, retain], "zero", [])
    s, o, at, n, g, retain = f.block("left_flag", args("s", "o", "at", "node", "seed", "retain"))
    p = f.call("dptr", s, n); a = f.load(s, p, 48); b = f.load(s, p, 56)
    f.branch(eq(f, f.load(s, p, 72), 1), "left_alloc", [s, o, at, n, g, retain, a, b],
             "right_flag", [s, o, at, n, g, retain, a, b, f.const(0)])
    s, o, at, n, g, retain, a, b = f.block("left_alloc", args("s", "o", "at", "node", "seed", "retain", "a", "b"))
    lg = f.call(MM + "zeros_like", s, a)
    f.branch(nz(f, lg), "right_flag", [s, o, at, n, g, retain, a, b, lg], "zero", [])
    s, o, at, n, g, retain, a, b, lg = f.block("right_flag", args("s", "o", "at", "node", "seed", "retain", "a", "b", "lg"))
    p = f.call("dptr", s, n)
    f.branch(eq(f, f.load(s, p, 80), 1), "right_alloc", [s, o, at, n, g, retain, a, b, lg],
             "compute", [s, o, at, n, g, retain, a, b, lg, f.const(0)])
    s, o, at, n, g, retain, a, b, lg = f.block("right_alloc", args("s", "o", "at", "node", "seed", "retain", "a", "b", "lg"))
    rg = f.call(MM + "zeros_like", s, b)
    f.branch(nz(f, rg), "compute", [s, o, at, n, g, retain, a, b, lg, rg], "zero", [])
    s, o, at, n, g, retain, a, b, lg, rg = f.block("compute", args("s", "o", "at", "node", "seed", "retain", "a", "b", "lg", "rg"))
    ok = f.call(MM + "vjp", s, n, g, lg, rg); contracted = f.call(MM + "right_contract", s, n, rg)
    valid = f.op("bool.and", eq(f, ok, 1), f.op("bool.or", eq(f, rg, 0), nz(f, contracted)))
    f.branch(valid, "release", [s, o, at, n, retain, a, b, lg, contracted], "zero", [])
    s, o, at, n, retain, a, b, lg, rg = f.block("release", args("s", "o", "at", "node", "retain", "a", "b", "lg", "rg"))
    f.branch(eq(f, retain, 0), "drop", [s, o, at, n, retain, a, b, lg, rg], "inputs", [s, o, at, retain, a, b, lg, rg])
    s, o, at, n, retain, a, b, lg, rg = f.block("drop", args("s", "o", "at", "node", "retain", "a", "b", "lg", "rg"))
    f.branch(eq(f, f.call("release_backward_saved", s, n), 1), "inputs", [s, o, at, retain, a, b, lg, rg], "zero", [])
    s, o, at, retain, a, b, lg, rg = f.block("inputs", args("s", "o", "at", "retain", "a", "b", "lg", "rg"))
    f.own("count", o, at, f.const(0)); f.ret(f.own("inputs", s, o, at, a, b, lg, rg, retain))
    result(f, "zero", 0); add(f)

    f = Function("execute", args("s", "o", "at", "node", "seed", "retain")); s, o, at, n, seed, retain = f.start
    floor = f.call("getw", s, f.const(8))
    for field in (0, 8, 16, 24):
        f.put(o, at, field, f.const(0))
    g = f.call("f64ad_seed", s, n, seed)
    f.branch(nz(f, g), "run", [s, o, at, n, g, retain, floor], "zero", [])
    s, o, at, n, g, retain, floor = f.block("run", args("s", "o", "at", "node", "seed", "retain", "floor"))
    ok = f.own("matmul", s, o, at, n, g, retain); status = f.call("getw", s, f.const(0))
    f.branch(eq(f, ok, 1), "success", [s, o, at, floor], "failure", [s, o, at, floor, status])
    s, o, at, floor = f.block("success", args("s", "o", "at", "floor"))
    f.put(o, at, 24, f.const(0)); f.jump("finish", [s, o, at, floor, f.const(0)])
    s, o, at, floor, status = f.block("failure", args("s", "o", "at", "floor", "status"))
    runtime = f.op("bool.or", eq(f, status, 6), eq(f, status, 10))
    f.branch(runtime, "runtime", [s, o, at, floor, status], "zero", [])
    s, o, at, floor, status = f.block("runtime", args("s", "o", "at", "floor", "status"))
    f.call("putw", s, f.const(0), f.const(0))
    f.jump("finish", [s, o, at, floor, status])
    s, o, at, floor, status = f.block("finish", args("s", "o", "at", "floor", "status"))
    f.branch(eq(f, f.call("finish_command", s, floor), 1), "payload", [o, at, status], "zero", [])
    o, at, status = f.block("payload", args("o", "at", "status")); f.put(o, at, 0, status); f.ret(status)
    result(f, "zero", 0); add(f)

    # The public 58 format, stop-on-runtime-error envelope, and existing F32
    # implementation are preserved. Only an admitted F64 matmul root is routed.
    f = Function("command", args("s", "o", "at", "handle", "seed_handle", "retain"))
    s, o, at, handle, seed_handle, retain = f.start
    f.branch(f.op("compare.le", retain, f.const(1)), "capacity", [s, o, at, handle, seed_handle, retain], "argument", [s])
    s, o, at, handle, seed_handle, retain = f.block("capacity", args("s", "o", "at", "handle", "seed_handle", "retain"))
    size = f.emit("usize", "buffer.len", o); size = f.emit("u64", "int.cast", size, attrs=dict(mode="wrap"))
    f.branch(f.op("compare.le", at, size), "room", [s, o, at, handle, seed_handle, retain, size], "capacity_error", [s])
    s, o, at, handle, seed_handle, retain, size = f.block("room", args("s", "o", "at", "handle", "seed_handle", "retain", "size"))
    f.branch(f.op("compare.ge", f.op("int.sub.wrap", size, at), f.const(32)), "node", [s, o, at, handle, seed_handle, retain], "capacity_error", [s])
    s, o, at, handle, seed_handle, retain = f.block("node", args("s", "o", "at", "handle", "seed_handle", "retain"))
    n = f.call("to_view_public", s, handle)
    f.branch(nz(f, n), "dtype", [s, o, at, handle, seed_handle, retain, n], "zero", [])
    s, o, at, handle, seed_handle, retain, n = f.block("dtype", args("s", "o", "at", "handle", "seed_handle", "retain", "node"))
    f.branch(eq(f, f.call("tensor_dtype", s, n), 4), "kind", [s, o, at, handle, seed_handle, retain, n], "previous", [s, o, at, handle, seed_handle, retain])
    s, o, at, handle, seed_handle, retain, n = f.block("kind", args("s", "o", "at", "handle", "seed_handle", "retain", "node"))
    p = f.call("dptr", s, n)
    f.branch(eq(f, f.load(s, p, 40), 25), "structure", [s, o, at, n, seed_handle, retain], "previous", [s, o, at, handle, seed_handle, retain])
    s, o, at, n, seed_handle, retain = f.block("structure", args("s", "o", "at", "node", "seed_handle", "retain"))
    f.branch(eq(f, f.call(MM + "node_valid", s, n), 1), "seed_handle", [s, o, at, n, seed_handle, retain], "argument", [s])
    s, o, at, n, seed_handle, retain = f.block("seed_handle", args("s", "o", "at", "node", "seed_handle", "retain"))
    seed = f.call("public_optional", s, seed_handle)
    f.branch(eq(f, f.call("getw", s, f.const(0)), 0), "seed_kind", [s, o, at, n, seed, retain], "zero", [])
    s, o, at, n, seed, retain = f.block("seed_kind", args("s", "o", "at", "node", "seed", "retain"))
    f.branch(eq(f, seed, 0), "implicit", [s, o, at, n, seed, retain], "explicit", [s, o, at, n, seed, retain])
    s, o, at, n, seed, retain = f.block("implicit", args("s", "o", "at", "node", "seed", "retain"))
    p = f.call("dptr", s, n)
    f.branch(eq(f, f.load(s, p, 8), 1), "execute", [s, o, at, n, seed, retain], "gradient", [s])
    s, o, at, n, seed, retain = f.block("explicit", args("s", "o", "at", "node", "seed", "retain"))
    valid = f.op("bool.and", eq(f, f.call("tensor_dtype", s, seed), 4), eq(f, f.call("gradient_shape_matches", s, n, seed), 1))
    f.branch(valid, "execute", [s, o, at, n, seed, retain], "shape", [s])
    s, o, at, n, seed, retain = f.block("execute", args("s", "o", "at", "node", "seed", "retain"))
    f.ret(f.own("execute", s, o, at, n, seed, retain))
    s, o, at, handle, seed_handle, retain = f.block("previous", args("s", "o", "at", "handle", "seed_handle", "retain"))
    f.ret(f.own("previous_partial_command", s, o, at, handle, seed_handle, retain))
    result(f, "zero", 0); error(f, "argument", 7); error(f, "capacity_error", 3); error(f, "shape", 2); error(f, "gradient", 5)
    changed = f.done().replace("fn " + f.name + "(", "fn partial_command(", 1)
    alias = PREFIX + "previous_partial_command"
    added[alias] = old["partial_command"].replace("fn partial_command(", "fn " + alias + "(", 1)
    emitted = text.replace(old["partial_command"], changed, 1) + "".join(added.values())
    inverse = emitted
    for body in reversed(list(added.values())):
        need(inverse.endswith(body), "whole appended helper inverse")
        inverse = inverse[:-len(body)]
    need(inverse.count(changed) == 1, "one whole command replacement")
    inverse = inverse.replace(changed, old["partial_command"], 1)
    need(inverse == text, "entire exact 2850 parent recovered")
    matches = list(re.finditer(pattern, emitted, re.M)); bodies = {m[1]: m[0] for m in matches}
    need(len(matches) == len(bodies) == len(old) + len(added), "all unique complete functions")
    arities = {}
    for name, body in bodies.items():
        arguments = re.match(r"^fn \w+\(([^)]*)\)", body)[1]
        arities[name] = len(arguments.split(",")) if arguments else 0
    edges = {name: set() for name in bodies}
    external, old_external = set(), set()
    for name, body in bodies.items():
        for match in re.finditer(r'\bcall\(([^\n)]*)\) \{"function":"(\w+)"\}', body):
            target = match[2]; count = len(match[1].split(",")) if match[1] else 0
            if target in bodies:
                need(count == arities[target], ("native call arity", name, target)); edges[name].add(target)
            else:
                external.add((target, count))
    for body in old.values():
        for match in re.finditer(r'\bcall\(([^\n)]*)\) \{"function":"(\w+)"\}', body):
            if match[2] not in old:
                old_external.add((match[2], len(match[1].split(",")) if match[1] else 0))
    need(external == old_external, "unchanged external native ABI")
    active, done = set(), set()
    def visit(name):
        need(name not in active, ("native call cycle", name))
        if name in done:
            return
        active.add(name)
        for child in edges[name]:
            visit(child)
        active.remove(name); done.add(name)
    for name in bodies:
        visit(name)
    options.output.mkdir(parents=True, exist_ok=False)
    (options.output / "aggregate.hepta").write_text(emitted)
    (options.output / "complete-delta.hepta").write_text(changed + "".join(added.values()))
    report = dict(schema="heptatorch.f64-partial-matmul.source.v1", status="PASS_COMPLETE_SOURCE_INVERSE",
                  parent=pin(raw), source=pin(emitted), functions=len(bodies), added_functions=list(added),
                  changed_functions=["partial_command"], whole_parent_inverse=True,
                  original_partial_command=old["partial_command"], native_call_arity_checked=True,
                  native_call_DAG_checked=True, external_ABI_unchanged=True, native_executed=False,
                  full_pytorch_rewrite_complete=False)
    (options.output / "source-admission.json").write_text(json.dumps(report, sort_keys=True, indent=2) + "\n")
    print(json.dumps({key: report[key] for key in ("status", "source", "functions", "changed_functions")}), flush=True)


if __name__ == "__main__":
    main()
