#!/usr/bin/env python3
"""Add no-AD signed Int64 matmul on the complete frozen 2846 HIA parent."""
import argparse
import ast
import hashlib
import json
from pathlib import Path
import re
import stat
import sys

HERE = Path(__file__).resolve().parent
PREFIX = "int64mm_v1_"
PARENT = dict(bytes=9476461, sha256="7654b3317000efa70cb543ddb22d7bccce29790913794edd132b26bbd2eff252")
DSL = dict(bytes=50301, sha256="22d882f38c00fed7d62746eb9d5c7f59826d900a4ba9f0cd84e7d7998a7c1e77")


def need(value, message):
    if not value:
        raise ValueError(message)


def pin(value):
    if isinstance(value, str):
        value = value.encode()
    return dict(bytes=len(value), sha256=hashlib.sha256(value).hexdigest())


def read(path):
    path = Path(path)
    before = path.lstat()
    need(stat.S_ISREG(before.st_mode) and not path.is_symlink(), "complete ordinary input")
    raw = path.read_bytes()
    after = path.lstat()
    need(len(raw) == before.st_size and all(getattr(before, name) == getattr(after, name)
         for name in ("st_dev", "st_ino", "st_mode", "st_size", "st_mtime_ns", "st_ctime_ns")),
         "whole source remained unchanged during read")
    return raw


def functions(text):
    matches = list(re.finditer(r"^fn (\w+)\([^\n]*\n[\s\S]*?^end\n", text, re.M))
    result = {m[1]: m[0] for m in matches}
    need(len(matches) == len(result) == len(re.findall(r"^fn ", text, re.M)), "exact unique function census")
    return result


def derive(old):
    basis = read(HERE / "basis-hia-dsl.py")
    need(pin(basis) == DSL, "complete fixed HIA DSL")
    tree = ast.parse(basis)
    nodes = [n for n in tree.body if isinstance(n, (ast.FunctionDef, ast.ClassDef))
             and n.name in ("need", "args", "Function", "result", "error")]
    env = dict(json=json, PREFIX=PREFIX)
    exec(compile(ast.Module(body=nodes, type_ignores=[]), str(HERE / "basis-hia-dsl.py"), "exec"), env)
    F, args, result, error = [env[name] for name in ("Function", "args", "result", "error")]
    new, replaced, inverses = {}, {}, []

    def add(f):
        need(f.name not in old and f.name not in new, "unique new HIA function")
        new[f.name] = f.done()

    def clone(name, suffix, edits=()):
        target = PREFIX + suffix
        original = old[name]
        derived = original
        changes = []
        for before, after in [("fn " + name + "(", "fn " + target + "("), *edits]:
            count = derived.count(before)
            need(count > 0 and before != after and after not in derived, ("unambiguous complete-source edit", name, before))
            derived = derived.replace(before, after)
            changes.append(dict(before=before, after=after, count=count))
        inverse = derived
        for edit in reversed(changes):
            need(inverse.count(edit["after"]) == edit["count"], "whole cloned body inverse count")
            inverse = inverse.replace(edit["after"], edit["before"])
        need(inverse == original and target not in old and target not in new, "whole original body recovered")
        new[target] = derived
        inverses.append(dict(original=name, derived=target, original_pin=pin(original), derived_pin=pin(derived),
                             edits=changes, complete_original_inverse=True))

    def eq(f, value, constant):
        return f.op("compare.eq", value, f.const(constant))

    # Descriptor and family admission stay independent of arithmetic. The original
    # Int64 gate checks both gradient fields; the unchanged view gate is retained.
    f = F("admit", args("s", "node", "dtype"))
    s, node, dtype = f.start
    f.branch(eq(f, f.call("rankn_descriptor_valid", s, node), 1), "integer", [s, node], "corrupt", [s])
    s, node = f.block("integer", args("s", "node"))
    f.branch(eq(f, f.call("rankn_i64_binary_admit", s, node), 1), "view", [s, node], "zero", [])
    s, node = f.block("view", args("s", "node"))
    f.ret(f.call("rankn_views_admit", s, node))
    error(f, "corrupt", 9)
    result(f, "zero", 0)
    add(f)

    # Original checked offsets, broadcast geometry and dtype_width loads are
    # unchanged; only the capacity reader is selected for eight-byte Int64.
    clone("matmulrankn2791_value", "value", [
        ('call(start_s,start_node,start_dtype) {"function":"matmulrankn2791_available"}',
         'call(start_s,start_node) {"function":"rankn_i64_binary_available"}')])
    clone("matmulrankn2791_point", "point", [
        ('"function":"matmulrankn2791_value"', '"function":"' + PREFIX + 'value"'),
        ('call(wide_left,wide_right) {"function":"mul64"}', 'int.mul.wrap(wide_left,wide_right)'),
        ('call(wide_total,v13) {"function":"add64"}', 'int.add.wrap(wide_total,v13)'),
        ('call(single_left,single_right) {"function":"mulf"}', 'int.mul.wrap(single_left,single_right)'),
        ('call(single_total,v17) {"function":"addf"}', 'int.add.wrap(single_total,v17)')])
    clone("rankn_f64_binary_store", "store", [
        ('"function":"rankn_f64_binary_available"', '"function":"rankn_i64_binary_available"')])
    clone("matmulrankn2791_fill", "fill", [
        ('"function":"matmulrankn2791_point"', '"function":"' + PREFIX + 'point"'),
        ('call(store_s,store_output,store_i,store_value,store_dtype) {"function":"matmulrankn2791_store"}',
         'call(store_s,store_output,store_i,store_value) {"function":"' + PREFIX + 'store"}')])
    clone("matmulrankn2791_tensor", "tensor", [
        ('v10:u64 = const() {"value":0}', 'v10:u64 = const() {"value":2}'),
        ('v12:u64 = const() {"value":4}', 'v12:u64 = const() {"value":2}'),
        ('"function":"matmulrankn2791_admit"', '"function":"' + PREFIX + 'admit"'),
        ('"function":"matmulrankn2791_fill"', '"function":"' + PREFIX + 'fill"')])

    # Both old public entry functions survive byte for byte under fresh names.
    clone("matmul", "previous_matmul")
    f = F("matmul", args("s", "a", "b"))
    s, a, b = f.start
    f.branch(eq(f, f.call("rankn_previous_valid", s, a), 1), "dtype", [s, a, b], "zero", [])
    s, a, b = f.block("dtype", args("s", "a", "b"))
    f.branch(eq(f, f.call("tensor_dtype", s, a), 2), "integer", [s, a, b], "previous", [s, a, b])
    s, a, b = f.block("integer", args("s", "a", "b"))
    f.ret(f.own("tensor", s, a, b))
    s, a, b = f.block("previous", args("s", "a", "b"))
    f.ret(f.own("previous_matmul", s, a, b))
    result(f, "zero", 0)
    replaced["matmul"] = f.done().replace("fn " + PREFIX + "matmul(", "fn matmul(")

    clone("command_argument", "previous_argument")
    f = F("argument", args("s", "opcode", "position", "raw"))
    s, op, position, raw = f.start
    operand = f.op("bool.or", eq(f, position, 1), eq(f, position, 2))
    f.branch(f.op("bool.and", eq(f, op, 32), operand), "lookup", [s, op, position, raw],
             "previous", [s, op, position, raw])
    s, op, position, raw = f.block("lookup", args("s", "opcode", "position", "raw"))
    node = f.call("rankn_previous_public_node", s, raw)
    f.branch(eq(f, node, 0), "zero", [], "dtype", [s, op, position, raw, node])
    s, op, position, raw, node = f.block("dtype", args("s", "opcode", "position", "raw", "node"))
    f.branch(eq(f, f.call("tensor_dtype", s, node), 2), "descriptor", [s, node],
             "previous", [s, op, position, raw])
    s, node = f.block("descriptor", args("s", "node"))
    f.branch(eq(f, f.call("rankn_descriptor_valid", s, node), 1), "done", [node], "corrupt", [s])
    node, = f.block("done", args("node"))
    f.ret(node)
    s, op, position, raw = f.block("previous", args("s", "opcode", "position", "raw"))
    f.ret(f.own("previous_argument", s, op, position, raw))
    error(f, "corrupt", 9)
    result(f, "zero", 0)
    replaced["command_argument"] = f.done().replace("fn " + PREFIX + "argument(", "fn command_argument(")
    need(len(new) == 8 and set(replaced) == {"matmul", "command_argument"}, "six integer helpers and two whole aliases only")
    return new, replaced, inverses


def check_calls(old, current):
    arity = {name: len(re.match(r"^fn \w+\(([^)]*)\)", body)[1].split(","))
             if re.match(r"^fn \w+\(([^)]*)\)", body)[1] else 0 for name, body in current.items()}
    edges = {name: set() for name in current}
    external, original_external = {}, {}
    for name, body in current.items():
        for match in re.finditer(r'\bcall\(([^\n)]*)\) \{"function":"(\w+)"\}', body):
            count = len(match[1].split(",")) if match[1] else 0
            target = match[2]
            if target in current:
                need(arity[target] == count, ("complete native call arity", name, target, count, arity[target]))
                edges[name].add(target)
            else:
                external.setdefault(target, set()).add(count)
    for body in old.values():
        for match in re.finditer(r'\bcall\(([^\n)]*)\) \{"function":"(\w+)"\}', body):
            if match[2] not in old:
                original_external.setdefault(match[2], set()).add(len(match[1].split(",")) if match[1] else 0)
    need(external == original_external, "unchanged exact external dependency set")
    active, done = set(), set()
    def visit(name):
        need(name not in active, ("native call graph is acyclic", name))
        if name in done:
            return
        active.add(name)
        for target in sorted(edges[name]):
            visit(target)
        active.remove(name)
        done.add(name)
    for name in current:
        visit(name)
    return {name: sorted(values) for name, values in external.items()}


def main():
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,
         "real isolated source producer with assertions")
    parser = argparse.ArgumentParser(allow_abbrev=False)
    parser.add_argument("--parent", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    raw = read(args.parent)
    need(pin(raw) == PARENT, "complete frozen 2846 parent bytes")
    text = raw.decode()
    old = functions(text)
    need(len(old) == 2846 and PREFIX not in text, "original 2846 census and fresh integer namespace")
    fixed = json.loads(read(HERE / "original-functions.json"))
    for name, body in fixed["functions"].items():
        need(old[name] == body, "complete original arithmetic dependency " + name)
    new, replaced, inverses = derive(old)
    emitted = text
    for name, body in replaced.items():
        need(emitted.count(old[name]) == 1, "one complete entry replacement")
        emitted = emitted.replace(old[name], body)
    for body in new.values():
        emitted += body
    recovered = emitted
    for body in reversed(list(new.values())):
        need(recovered.endswith(body), "complete new suffix inverse")
        recovered = recovered[:-len(body)]
    for name, body in replaced.items():
        need(recovered.count(body) == 1, "complete entry inverse count")
        recovered = recovered.replace(body, old[name])
    need(recovered == text, "every original parent byte recovered")
    current = functions(emitted)
    need(len(current) == 2854 and all(current[name] == body for name, body in old.items() if name not in replaced),
         "all 2844 other original bodies unchanged")
    external = check_calls(old, current)
    args.output.mkdir(parents=True, exist_ok=False)
    (args.output / "aggregate.hepta").write_bytes(emitted.encode())
    (args.output / "complete-delta.hepta").write_text("\n".join([*replaced.values(), *new.values()]))
    report = dict(schema="heptatorch.int64-matmul-rank1-64.source.v1", status="PASS_COMPLETE_SOURCE_INVERSE",
                  parent=pin(raw), source=pin(emitted), functions=len(current), added_functions=list(new),
                  changed_functions=list(replaced), original_unchanged_functions=2844,
                  complete_parent_inverse=True, whole_parent_inverse=True,
                  clone_inverses=inverses, whole_changed_original_bodies={name: old[name] for name in replaced},
                  native_call_arity_checked=True, native_call_DAG_checked=True, external_calls=external,
                  supported_dtype=2, supported_ranks=[1, 64], integer_arithmetic="native modulo-2^64 multiply and add",
                  gradient_supported=False, other_dtype_routes_unchanged=True,
                  native_executed=False, numerical_qualified=False, full_pytorch_rewrite_complete=False)
    (args.output / "source-admission.json").write_text(json.dumps(report, sort_keys=True, indent=2) + "\n")
    need(read(args.parent) == raw, "whole parent unchanged after composition")
    print(json.dumps({name: report[name] for name in ("status", "source", "functions", "changed_functions", "added_functions")}), flush=True)


if __name__ == "__main__":
    main()
