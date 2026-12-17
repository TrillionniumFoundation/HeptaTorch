#!/usr/bin/env python3
"""Native F64 neg/square and right scalar multiplication with first-order AD.

All tensor values, Saved checks, gradients and ownership execute in HIA.
Python only composes exact native source and proves the complete old inverse.
"""
import hashlib
import importlib.util
from pathlib import Path
import re

PARENT = dict(bytes=9598198, sha256="24eef5224d67e63f34d02b4e2a72ac80ec3f65068683594ff56091f7dc4c0dd5")
PARENT_FUNCTIONS = 2946
PREFIX = "f64inplacead_"
WRAPPED = ("unary", "binary", "f64ad_node_valid", "f64ad_chain_check", "f64ad_step", "f64ad_accumulate", "typedclone2711_previous_tensor_row_release")
DSL = "tools/current_runtime/f64_unary_autograd_v1/emit.py"
DSL_IDENTITY = dict(bytes=37691, sha256="67ac190c307b1cd251f3739571d533bfbe50aac197fd1066718297449f8e1aa1")
FUNCTION = re.compile(rb"^fn (\w+)\([^\n]*\n[\s\S]*?^end\n", re.M)

def need(ok, message):
    if not ok:
        raise ValueError(message)

def identity(raw):
    if isinstance(raw, str):
        raw = raw.encode()
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())

def functions(raw):
    rows = list(FUNCTION.finditer(raw))
    result = {m[1].decode(): m[0] for m in rows}
    need(len(rows) == len(result) == len(re.findall(rb"^fn ", raw, re.M)), "whole unique function census")
    return result

def generate(parent, repository):
    need(identity(parent) == PARENT, "entire exact actual typed-training F64 clone2946 parent")
    old = functions(parent)
    need(len(old) == PARENT_FUNCTIONS and PREFIX.encode() not in parent, "parent census and fresh namespace")
    dsl_path = Path(repository).resolve(strict=True) / DSL
    dsl_raw = dsl_path.read_bytes()
    need(identity(dsl_raw) == DSL_IDENTITY, "whole fixed original native DSL")
    spec = importlib.util.spec_from_file_location("f64inplacead_original_native_DSL", dsl_path)
    dsl = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(dsl)
    dsl.PREFIX = PREFIX
    F, A = dsl.Function, dsl.args
    added, replacements, derivations = {}, {}, []

    def add(f, public=None):
        body = f.done().encode()
        if public is None:
            need(f.name not in old and f.name not in added, "fresh complete helper")
            added[f.name] = body
        else:
            need(public in WRAPPED and public not in replacements, "declared native wrapper")
            replacements[public] = body.replace(("fn " + f.name + "(").encode(),
                                                ("fn " + public + "(").encode(), 1)

    def derive(name, new_name, changes):
        original = old[name].decode()
        body = original
        steps = []
        if new_name != name:
            changes = [("fn " + name + "(", "fn " + new_name + "(", 1)] + list(changes)
        for before, after, count in changes:
            need(before != after and body.count(before) == count and after not in body,
                 "one exact body edit " + name)
            body = body.replace(before, after)
            steps.append(dict(before=before, after=after, occurrences=count))
        restored = body
        for step in reversed(steps):
            need(restored.count(step["after"]) == step["occurrences"], "whole inverse occurrence")
            restored = restored.replace(step["after"], step["before"])
        need(restored == original, "entire original function inverse " + name)
        row = dict(original_name=name, emitted_name=new_name, original=identity(original),
                   emitted=identity(body), edits=steps, complete_original_inverse=True)
        derivations.append(row)
        if new_name == name:
            need(name in WRAPPED and name not in replacements, "one exact public replacement")
            replacements[name] = body.encode()
        else:
            need(new_name not in old and new_name not in added, "one exact private derivation")
            added[new_name] = body.encode()

    def all_of(f, checks):
        result = checks[0]
        for check in checks[1:]:
            result = f.op("bool.and", result, check)
        return result

    def any_of(f, checks):
        result = checks[0]
        for check in checks[1:]:
            result = f.op("bool.or", result, check)
        return result

    def selected(f, op):
        return any_of(f, [f.op("compare.eq", op, f.const(n)) for n in (3, 6, 51)])

    def result(f, label, value):
        f.block(label, [])
        f.ret(f.const(value))

    def error(f, label, status):
        s, = f.block(label, A("s"))
        f.ret(f.call("terror", s, f.const(status)))

    # Both finite arithmetic and exact NaN/inner-run rules remain the original
    # complete implementation. Only this private helper permits a checked AD
    # operand; the public noAD kernel is unchanged.
    derive("half_mul_tensor", PREFIX + "multiply_tensor", [
        ('  needs_grad2:bool = compare.ne(grad2,zero2)\n',
         '  f64inplacead_limit:u64 = const() {"value":1}\n'
         '  needs_grad2:bool = compare.gt(grad2,f64inplacead_limit)\n', 1)])
    derive("opt_in_f64_unary", PREFIX + "unary_tensor", [
        ('  first:u64 = const() {"value":16}\n  last:u64 = const() {"value":18}\n',
         '  first:u64 = const() {"value":6}\n  last:u64 = const() {"value":16}\n', 1),
        ('  op_lo:bool = compare.ge(op,first)\n  op_hi:bool = compare.le(op,last)\n'
         '  op_ok:bool = bool.and(op_lo,op_hi)\n',
         '  op_lo:bool = compare.eq(op,first)\n  op_hi:bool = compare.eq(op,last)\n'
         '  op_ok:bool = bool.or(op_lo,op_hi)\n', 1),
        ('  grad_ok:bool = compare.eq(grad,zero)\n',
         '  f64inplacead_limit:u64 = const() {"value":1}\n'
         '  grad_ok:bool = compare.le(grad,f64inplacead_limit)\n', 1),
        ('{"function":"opt_in_f64_unary_word"}', '{"function":"' + PREFIX + 'unary_value"}', 1)])

    f = F("unary_value", A("word", "operation")); word, operation = f.start
    f.branch(f.op("compare.eq", operation, f.const(6)), "neg", [word], "square", [word])
    word, = f.block("neg", A("word"))
    f.ret(f.op("bit.xor", word, f.const(9223372036854775808)))
    word, = f.block("square", A("word"))
    f.ret(f.call("opt_in_f64_unary_word", word, f.const(16))); add(f)

    # The complete record wrapper still refreshes parents, calls the original
    # record_body/history edge retain path and refreshes its final snapshot.
    # Only the F32-only binary_saved_bind wrapper is omitted here. The original
    # record_body already creates the precise Saved right operand for left-AD
    # multiplication and retains BOTH real graph parents, including the noAD
    # constant. No public record function or its old callers change.
    derive("record", PREFIX + "record", [
        ('{"function":"view_previous_record"}', '{"function":"mixed_original_record"}', 1)])

    f = F("constant_valid", A("s", "node")); s, node = f.start
    good = f.call("f64clone_previous_f64ad_node_valid", s, node)
    f.branch(f.op("compare.eq", good, f.const(1)), "fields", [s, node], "no", [])
    s, node = f.block("fields", A("s", "node")); p = f.call("dptr", s, node)
    checks = [f.op("compare.eq", f.load(s, p), f.const(0)),
              f.op("compare.eq", f.load(s, p, 8), f.const(1))]
    for field in (32, 40, 360, 384, 392):
        checks.append(f.op("compare.eq", f.load(s, p, field), f.const(0)))
    f.ret(f.choose(all_of(f, checks), f.const(1), f.const(0)))
    result(f, "no", 0); add(f)

    # Strict owned direct-leaf edges. Every old reserved-word/binding/geometry
    # predicate is retained; only the exact new parent and Saved fields differ.
    f = F("node_valid", A("s", "node")); s, node = f.start
    good = f.call("f64ad_geometry", s, node)
    f.branch(f.op("compare.eq", good, f.const(1)), "fields", [s, node], "no", [])
    s, node = f.block("fields", A("s", "node")); p = f.call("dptr", s, node)
    forbidden = (24, 80, 88, 160, 168, 176, 184, 232, 248, 256, 264, 272, 296,
                 344, 352, 368, 376, 408, *range(416, 576, 8),
                 584, 592, 600, 608, 616, 624, 632, 640, 648, 656, 664)
    bits = f.const(0)
    for field in forbidden:
        bits = f.op("bit.or", bits, f.load(s, p, field))
    parent_node = f.load(s, p, 48); operation = f.load(s, p, 40)
    checks = [f.op("compare.eq", bits, f.const(0)), selected(f, operation),
              f.op("compare.eq", f.load(s, p, 32), f.const(1)),
              f.op("compare.eq", f.load(s, p, 72), f.const(1)),
              f.op("compare.le", f.load(s, p, 8), f.const(256)),
              f.op("compare.le", f.load(s, p, 328), f.const(1)),
              f.op("compare.le", f.load(s, p, 312), f.load(s, p, 208)),
              f.op("compare.gt", parent_node, f.const(0)),
              f.op("compare.lt", parent_node, node)]
    f.branch(all_of(f, checks), "binding", [s, node, p, parent_node, operation], "no", [])
    s, node, p, parent_node, operation = f.block("binding", A("s", "node", "p", "parent", "op"))
    good = f.call("f64ad_binding_valid", s, node)
    f.branch(f.op("compare.eq", good, f.const(1)), "parent", [s, node, p, parent_node, operation], "no", [])
    s, node, p, parent_node, operation = f.block("parent", A("s", "node", "p", "parent", "op"))
    good = f.call("f64clone_leaf_valid", s, parent_node)
    f.branch(f.op("compare.eq", good, f.const(1)), "shape", [s, node, p, parent_node, operation], "no", [])
    s, node, p, parent_node, operation = f.block("shape", A("s", "node", "p", "parent", "op"))
    pp = f.call("dptr", s, parent_node)
    checks = [f.op("compare.eq", f.call("gradient_shape_matches", s, node, parent_node), f.const(1)),
              f.op("compare.ne", f.load(s, p, 216), f.load(s, pp, 216)),
              f.op("compare.ne", f.load(s, p, 224), f.load(s, pp, 224))]
    f.branch(all_of(f, checks), "right", [s, node, p, parent_node, operation], "no", [])
    s, node, p, parent_node, operation = f.block("right", A("s", "node", "p", "parent", "op"))
    right = f.load(s, p, 56)
    f.branch(f.op("compare.eq", operation, f.const(3)), "constant", [s, node, p, parent_node, operation, right],
             "unary_right", [s, node, p, parent_node, operation, right])
    s, node, p, parent_node, operation, right = f.block("constant", A("s", "node", "p", "parent", "op", "right"))
    bounds = all_of(f, [f.op("compare.gt", right, f.const(0)), f.op("compare.lt", right, node)])
    f.branch(bounds, "constant_valid", [s, node, p, parent_node, operation, right], "no", [])
    s, node, p, parent_node, operation, right = f.block("constant_valid", A("s", "node", "p", "parent", "op", "right"))
    good = f.own("constant_valid", s, right)
    f.branch(f.op("compare.eq", good, f.const(1)), "saved", [s, node, p, parent_node, operation, right], "no", [])
    s, node, p, parent_node, operation, right = f.block("unary_right", A("s", "node", "p", "parent", "op", "right"))
    f.branch(f.op("compare.eq", right, f.const(0)), "saved", [s, node, p, parent_node, operation, right], "no", [])
    s, node, p, parent_node, operation, right = f.block("saved", A("s", "node", "p", "parent", "op", "right"))
    si, sb, freed = f.load(s, p, 280), f.load(s, p, 288), f.load(s, p, 328)
    f.branch(f.op("compare.eq", operation, f.const(6)), "neg", [si, sb, freed],
             "saved_state", [s, parent_node, operation, right, si, sb, freed])
    si, sb, freed = f.block("neg", A("si", "sb", "freed"))
    bits = f.op("bit.or", f.op("bit.or", si, sb), freed)
    f.ret(f.choose(f.op("compare.eq", bits, f.const(0)), f.const(1), f.const(0)))
    s, parent_node, operation, right, si, sb, freed = f.block("saved_state", A("s", "parent", "op", "right", "si", "sb", "freed"))
    f.branch(f.op("compare.eq", freed, f.const(1)), "freed", [si, sb],
             "live", [s, parent_node, operation, right, si, sb])
    si, sb = f.block("freed", A("si", "sb"))
    f.ret(f.choose(f.op("compare.eq", f.op("bit.or", si, sb), f.const(0)), f.const(1), f.const(0)))
    s, parent_node, operation, right, si, sb = f.block("live", A("s", "parent", "op", "right", "si", "sb"))
    square = f.op("compare.eq", operation, f.const(51))
    token = f.choose(square, si, sb); absent = f.choose(square, sb, si)
    saved_node = f.choose(square, parent_node, right)
    f.branch(f.op("compare.eq", absent, f.const(0)), "saved_valid", [s, token, saved_node], "no", [])
    s, token, saved_node = f.block("saved_valid", A("s", "token", "saved_node"))
    f.ret(f.call("f64ad_saved_valid", s, token, saved_node))
    result(f, "no", 0); add(f)

    f = F("saved_check", A("s", "node")); s, node = f.start
    good = f.own("node_valid", s, node)
    f.branch(f.op("compare.eq", good, f.const(1)), "kind", [s, node], "bad", [s])
    s, node = f.block("kind", A("s", "node")); p = f.call("dptr", s, node); operation = f.load(s, p, 40)
    f.branch(f.op("compare.eq", operation, f.const(6)), "yes", [], "state", [s, p, operation])
    s, p, operation = f.block("state", A("s", "p", "op"))
    f.branch(f.op("compare.eq", f.load(s, p, 328), f.const(0)), "live", [s, p, operation], "freed", [s])
    s, p, operation = f.block("live", A("s", "p", "op"))
    square = f.op("compare.eq", operation, f.const(51))
    token = f.choose(square, f.load(s, p, 280), f.load(s, p, 288))
    f.ret(f.call("graph_saved_check", s, token))
    result(f, "yes", 1); error(f, "bad", 7); error(f, "freed", 5); add(f)

    # A freshly computed private gradient can be adopted only if it obeys the
    # real leaf's gradient-layout contract. Compatible singleton strides remain
    # exactly those of that contribution. A required dense copy preserves EVERY
    # target stride and bumps its fresh Version once; non-dense copies remain
    # contiguous with Version zero. Existing leaf gradients keep their identity.
    f = F("gradient_layout", A("s", "target", "contribution")); s, target, contribution = f.start
    binding = f.call("gradient_binding", s, target)
    f.branch(f.op("compare.ne", binding, f.const(0)), "done", [contribution], "kind", [s, target, contribution])
    s, target, contribution = f.block("kind", A("s", "target", "contribution"))
    dense = f.call("is_dense", s, target)
    f.branch(f.op("compare.eq", dense, f.const(1)), "dense", [s, target, contribution],
             "ordinary", [s, target, contribution])
    s, target, contribution = f.block("dense", A("s", "target", "contribution"))
    matches = f.call("f64clone_contract_matches", s, target, contribution)
    f.branch(f.op("compare.eq", matches, f.const(1)), "done", [contribution], "copy", [s, target, contribution])
    s, target, contribution = f.block("ordinary", A("s", "target", "contribution"))
    contiguous = f.call("is_contiguous", s, contribution)
    f.branch(f.op("compare.eq", contiguous, f.const(1)), "done", [contribution], "copy", [s, target, contribution])
    s, target, contribution = f.block("copy", A("s", "target", "contribution"))
    f.ret(f.call("f64clone_gradient_copy", s, target, contribution, f.const(0)))
    contribution, = f.block("done", A("contribution")); f.ret(contribution); add(f)

    f = F("step", A("s", "node", "gradient")); s, node, gradient = f.start
    good = f.own("node_valid", s, node)
    f.branch(f.op("compare.eq", good, f.const(1)), "kind", [s, node, gradient], "bad", [s])
    s, node, gradient = f.block("kind", A("s", "node", "gradient"))
    p = f.call("dptr", s, node); target = f.load(s, p, 48); operation = f.load(s, p, 40)
    f.branch(f.op("compare.eq", operation, f.const(6)), "neg", [s, target, gradient],
             "multiply_kind", [s, target, gradient, p, operation])
    s, target, gradient = f.block("neg", A("s", "target", "gradient"))
    y = f.own("unary_tensor", s, gradient, f.const(6))
    f.jump("format", [s, target, y])
    s, target, gradient, p, operation = f.block("multiply_kind", A("s", "target", "gradient", "p", "op"))
    f.branch(f.op("compare.eq", operation, f.const(3)), "multiply", [s, target, gradient, p],
             "square_scalar", [s, target, gradient])
    s, target, gradient, p = f.block("multiply", A("s", "target", "gradient", "p"))
    constant = f.load(s, p, 56)
    y = f.call("half_mul_tensor", s, f.const(3), gradient, constant)
    f.jump("format", [s, target, y])
    s, target, gradient = f.block("square_scalar", A("s", "target", "gradient"))
    two = f.call("typed_descriptor", s, f.const(0), f.const(0), f.const(0), f.const(1), f.const(4))
    f.branch(f.op("compare.ne", two, f.const(0)), "square_value", [s, target, gradient, two], "zero", [])
    s, target, gradient, two = f.block("square_value", A("s", "target", "gradient", "two"))
    address = f.call("taddr", s, two, f.const(0))
    written = f.call("typed_store", s, address, f.const(8), f.const(4611686018427387904))
    f.branch(f.op("compare.eq", written, f.const(1)), "square_first", [s, target, gradient, two], "zero", [])
    s, target, gradient, two = f.block("square_first", A("s", "target", "gradient", "two"))
    scaled = f.own("multiply_tensor", s, f.const(3), target, two)
    f.branch(f.op("compare.ne", scaled, f.const(0)), "square_second", [s, target, gradient, scaled], "zero", [])
    s, target, gradient, scaled = f.block("square_second", A("s", "target", "gradient", "scaled"))
    y = f.call("half_mul_tensor", s, f.const(3), gradient, scaled)
    f.jump("format", [s, target, y])
    s, target, contribution = f.block("format", A("s", "target", "contribution"))
    f.branch(f.op("compare.ne", contribution, f.const(0)), "layout", [s, target, contribution], "zero", [])
    s, target, contribution = f.block("layout", A("s", "target", "contribution"))
    f.ret(f.own("gradient_layout", s, target, contribution))
    result(f, "zero", 0); error(f, "bad", 7); add(f)

    f = F("wrap_unary", A("s", "operation", "node")); s, operation, node = f.start
    valid = f.call("valid", s, node)
    f.branch(f.op("compare.ne", valid, f.const(0)), "kind", [s, operation, node], "zero", [])
    s, operation, node = f.block("kind", A("s", "operation", "node")); p = f.call("dptr", s, node)
    checks = [f.op("compare.eq", f.load(s, p, 576), f.const(4)),
              f.op("compare.eq", f.load(s, p, 32), f.const(1)),
              any_of(f, [f.op("compare.eq", operation, f.const(n)) for n in (6, 16)])]
    f.branch(all_of(f, checks), "admit", [s, operation, node], "previous", [s, operation, node])
    s, operation, node = f.block("admit", A("s", "operation", "node"))
    good = f.call("f64clone_leaf_valid", s, node)
    f.branch(f.op("compare.eq", good, f.const(1)), "compute", [s, operation, node], "previous", [s, operation, node])
    s, operation, node = f.block("compute", A("s", "operation", "node"))
    y = f.own("unary_tensor", s, node, operation)
    f.branch(f.op("compare.ne", y, f.const(0)), "record", [s, operation, node, y], "zero", [])
    s, operation, node, y = f.block("record", A("s", "operation", "node", "y"))
    p = f.call("dptr", s, y); f.put(s, p, 32, f.const(1))
    graph_op = f.choose(f.op("compare.eq", operation, f.const(16)), f.const(51), f.const(6))
    f.ret(f.own("record", s, y, graph_op, node, f.const(0)))
    s, operation, node = f.block("previous", A("s", "operation", "node"))
    f.ret(f.call(PREFIX + "previous_unary", s, operation, node))
    result(f, "zero", 0); add(f, "unary")

    f = F("wrap_binary", A("s", "operation", "left", "right")); s, operation, left, right = f.start
    good = f.call("valid", s, left)
    f.branch(f.op("compare.ne", good, f.const(0)), "right_valid", [s, operation, left, right], "zero", [])
    s, operation, left, right = f.block("right_valid", A("s", "operation", "left", "right"))
    good = f.call("valid", s, right)
    f.branch(f.op("compare.ne", good, f.const(0)), "kind", [s, operation, left, right], "zero", [])
    s, operation, left, right = f.block("kind", A("s", "operation", "left", "right"))
    lp, rp = f.call("dptr", s, left), f.call("dptr", s, right)
    checks = [f.op("compare.eq", operation, f.const(3)),
              f.op("compare.eq", f.load(s, lp, 576), f.const(4)),
              f.op("compare.eq", f.load(s, rp, 576), f.const(4)),
              f.op("compare.eq", f.load(s, lp, 32), f.const(1)),
              f.op("compare.eq", f.load(s, rp, 32), f.const(0))]
    f.branch(all_of(f, checks), "admit_left", [s, operation, left, right], "previous", [s, operation, left, right])
    s, operation, left, right = f.block("admit_left", A("s", "operation", "left", "right"))
    good = f.call("f64clone_leaf_valid", s, left)
    f.branch(f.op("compare.eq", good, f.const(1)), "admit_right", [s, operation, left, right], "previous", [s, operation, left, right])
    s, operation, left, right = f.block("admit_right", A("s", "operation", "left", "right"))
    good = f.own("constant_valid", s, right)
    f.branch(f.op("compare.eq", good, f.const(1)), "compute", [s, operation, left, right], "previous", [s, operation, left, right])
    s, operation, left, right = f.block("compute", A("s", "operation", "left", "right"))
    y = f.own("multiply_tensor", s, operation, left, right)
    f.branch(f.op("compare.ne", y, f.const(0)), "record", [s, left, right, y], "zero", [])
    s, left, right, y = f.block("record", A("s", "left", "right", "y"))
    p = f.call("dptr", s, y); f.put(s, p, 32, f.const(1))
    f.ret(f.own("record", s, y, f.const(3), left, right))
    s, operation, left, right = f.block("previous", A("s", "operation", "left", "right"))
    f.ret(f.call(PREFIX + "previous_binary", s, operation, left, right))
    result(f, "zero", 0); add(f, "binary")

    f = F("wrap_node_valid", A("s", "node")); s, node = f.start
    good = f.call(PREFIX + "previous_f64ad_node_valid", s, node)
    f.branch(f.op("compare.eq", good, f.const(1)), "yes", [], "new", [s, node])
    s, node = f.block("new", A("s", "node")); f.ret(f.own("node_valid", s, node))
    result(f, "yes", 1); add(f, "f64ad_node_valid")

    # Insert the new Saved decision inside the existing full chain walk, so
    # existing unary nodes above a new square/multiply still check the saved
    # input/constant. Every original chain block otherwise remains byte exact.
    before = ("  branch clone_selected clone_parent(clone_s,clone_p) "
              "unary(clone_s,clone_node,clone_p,clone_op)\n")
    after = ("  branch clone_selected clone_parent(clone_s,clone_p) "
             "f64inplacead_edge(clone_s,clone_node,clone_p,clone_op)\n"
             "block f64inplacead_edge(fi_s:mutbuf,fi_node:u64,fi_p:u64,fi_op:u64)\n"
             '  fi_three:u64 = const() {"value":3}\n'
             '  fi_six:u64 = const() {"value":6}\n'
             '  fi_square:u64 = const() {"value":51}\n'
             "  fi_mul:bool = compare.eq(fi_op,fi_three)\n"
             "  fi_neg:bool = compare.eq(fi_op,fi_six)\n"
             "  fi_sq:bool = compare.eq(fi_op,fi_square)\n"
             "  fi_first:bool = bool.or(fi_mul,fi_neg)\n"
             "  fi_selected:bool = bool.or(fi_first,fi_sq)\n"
             "  branch fi_selected f64inplacead_saved(fi_s,fi_node,fi_p) unary(fi_s,fi_node,fi_p,fi_op)\n"
             "block f64inplacead_saved(fs_s:mutbuf,fs_node:u64,fs_p:u64)\n"
             '  fs_good:u64 = call(fs_s,fs_node) {"function":"f64inplacead_saved_check"}\n'
             '  fs_one:u64 = const() {"value":1}\n'
             "  fs_ok:bool = compare.eq(fs_good,fs_one)\n"
             "  branch fs_ok clone_parent(fs_s,fs_p) zero()\n")
    derive("f64ad_chain_check", "f64ad_chain_check", [(before, after, 1)])

    f = F("wrap_step", A("s", "node", "gradient")); s, node, gradient = f.start
    p = f.call("dptr", s, node); operation = f.load(s, p, 40)
    f.branch(selected(f, operation), "new", [s, node, gradient], "previous", [s, node, gradient])
    s, node, gradient = f.block("new", A("s", "node", "gradient"))
    f.ret(f.own("step", s, node, gradient))
    s, node, gradient = f.block("previous", A("s", "node", "gradient"))
    f.ret(f.call(PREFIX + "previous_f64ad_step", s, node, gradient)); add(f, "f64ad_step")

    # A nonleaf retain_grad hook clones the first incoming gradient in
    # contiguous layout. Only our three exact new graph kinds take this path;
    # every existing binding and every older node uses the whole old body.
    f = F("wrap_accumulate", A("s", "node", "contribution")); s, node, contribution = f.start
    bound = f.call("gradient_binding", s, node)
    f.branch(f.op("compare.eq", bound, f.const(0)), "classify", [s, node, contribution],
             "previous", [s, node, contribution])
    s, node, contribution = f.block("classify", A("s", "node", "contribution"))
    good = f.own("node_valid", s, node)
    f.branch(f.op("compare.eq", good, f.const(1)), "copy", [s, node, contribution],
             "previous", [s, node, contribution])
    s, node, contribution = f.block("copy", A("s", "node", "contribution"))
    copied = f.call("f64clone_gradient_copy", s, node, contribution, f.const(2))
    f.branch(f.op("compare.ne", copied, f.const(0)), "previous", [s, node, copied], "zero", [])
    s, node, contribution = f.block("previous", A("s", "node", "contribution"))
    f.ret(f.call(PREFIX + "previous_f64ad_accumulate", s, node, contribution))
    result(f, "zero", 0); add(f, "f64ad_accumulate")

    before = "  v55:bool = bool.or(clone_old_unary,clone_release_owned)\n"
    after = ("  f64inplacead_old_release:bool = bool.or(clone_old_unary,clone_release_owned)\n"
             '  f64inplacead_release_three:u64 = const() {"value":3}\n'
             '  f64inplacead_release_six:u64 = const() {"value":6}\n'
             '  f64inplacead_release_square:u64 = const() {"value":51}\n'
             "  f64inplacead_release_mul:bool = compare.eq(v16,f64inplacead_release_three)\n"
             "  f64inplacead_release_neg:bool = compare.eq(v16,f64inplacead_release_six)\n"
             "  f64inplacead_release_sq:bool = compare.eq(v16,f64inplacead_release_square)\n"
             "  f64inplacead_release_first:bool = bool.or(f64inplacead_release_mul,f64inplacead_release_neg)\n"
             "  f64inplacead_release_selected:bool = bool.or(f64inplacead_release_first,f64inplacead_release_sq)\n"
             "  f64inplacead_release_owned:bool = bool.and(v53,f64inplacead_release_selected)\n"
             "  v55:bool = bool.or(f64inplacead_old_release,f64inplacead_release_owned)\n")
    derive("typedclone2711_previous_tensor_row_release", "typedclone2711_previous_tensor_row_release", [(before, after, 1)])

    need(set(replacements) == set(WRAPPED), "entire explicit replacement inventory")
    for name in WRAPPED:
        alias = PREFIX + "previous_" + name
        need(alias not in old and alias not in added, "unused complete original alias")
        added[alias] = old[name].replace(("fn " + name + "(").encode(), ("fn " + alias + "(").encode(), 1)
    source = parent
    for name in WRAPPED:
        need(source.count(old[name]) == 1, "one complete old body")
        source = source.replace(old[name], replacements[name], 1)
    order = sorted(added)
    suffix = b"".join(added[n] for n in order)
    source += suffix
    restored = source[:-len(suffix)]
    for name in reversed(WRAPPED):
        alias = PREFIX + "previous_" + name
        original = added[alias].replace(("fn " + alias + "(").encode(), ("fn " + name + "(").encode(), 1)
        need(original == old[name], "complete old alias restoration")
        restored = restored.replace(replacements[name], original, 1)
    need(restored == parent, "every complete parent byte and separator restored")
    new = functions(source)
    need(len(new) == len(old) + len(added), "exact successor function census")
    need(all(new[n] == b for n, b in old.items() if n not in WRAPPED), "all other original functions unchanged")
    need(dsl_path.read_bytes() == dsl_raw, "fixed full emitter unchanged")
    kernels = b"".join(replacements[n] for n in WRAPPED) + suffix
    report = dict(schema="heptatorch.typed-training-f64-elementary.emission.v1",
        parent=PARENT, source=identity(source), kernels=identity(kernels), functions=len(new),
        changed_functions=list(WRAPPED), added_functions=order,
        original_bodies={n:identity(old[n]) for n in WRAPPED},
        replacement_bodies={n:identity(replacements[n]) for n in WRAPPED},
        complete_parent_inverse=True, all_other_original_functions_unchanged=True,
        complete_native_derivations=derivations, original_DSL=dict(path=DSL, **DSL_IDENTITY),
        public_command_bodies_unchanged=True, scope=dict(dtype="F64",rank_min=0,rank_max=4,max_elements=256,
            unary_inputs="owned direct requires_grad leaf",unary_operations=[6,16],
            multiplication="left owned direct AD leaf; right owned rank-zero one-element F64 noAD constant",
            saved_semantics=dict(neg="none",square="input",multiply="right constant only"),
            existing_gradient_identity_preserved=True,
            first_new_nonleaf_retained_gradient="independent contiguous clone; original accumulation thereafter"), native_executed=False)
    return source, kernels, report
