#!/usr/bin/env python3
"""Emit a bounded native F64 CloneBackward extension of exact common2712.

The generator never evaluates tensors.  Copies, graph admission, gradient
layout, Version changes and reference ownership execute in the emitted HIA.
"""
import hashlib
import importlib.util
from pathlib import Path
import re

PARENT = dict(bytes=8929615, sha256="5dacf7e4e8d4b70ff6e24c5993843a4373c2f89d631fab194f2b2261c0559026")
PREFIX = "f64clone_"
WRAPPED = ("clone", "native_memory_format_clone", "f64ad_node_valid",
           "f64ad_chain_check", "f64ad_step", "f64ad_backward", "tensor_row_release")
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
    result = {row[1].decode(): row[0] for row in rows}
    need(len(rows) == len(result), "unique complete native function definitions")
    return result


def generate(parent, repository):
    need(identity(parent) == PARENT, "entire exact common2712 source")
    originals = functions(parent)
    need(len(originals) == 2712 and PREFIX.encode() not in parent,
         "complete parent census and unused private namespace")
    path = Path(repository).resolve(strict=True) / DSL
    raw_dsl = path.read_bytes()
    need(identity(raw_dsl) == DSL_IDENTITY, "whole fixed original HIA emitter before import")
    spec = importlib.util.spec_from_file_location("f64clone_complete_hia_dsl", path)
    dsl = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(dsl)
    # The whole original Function class is executed unchanged.  Only its
    # explicit namespace configuration is selected for this independent module.
    dsl.PREFIX = PREFIX
    F, A = dsl.Function, dsl.args
    emitted, replacements, edits = {}, {}, []

    def add(f, public=None):
        body = f.done().encode()
        if public is None:
            emitted[f.name] = body
        else:
            need(public in WRAPPED, "explicit wrapper inventory")
            replacements[public] = body.replace(("fn " + f.name + "(").encode(),
                                                ("fn " + public + "(").encode(), 1)

    def combine(f, conditions):
        value = conditions[0]
        for item in conditions[1:]:
            value = f.op("bool.and", value, item)
        return value

    def result(f, label, value):
        f.block(label, [])
        f.ret(f.const(value))

    def error(f, label, status):
        s, = f.block(label, A("s"))
        f.ret(f.call("terror", s, f.const(status)))

    def changed(name, changes):
        old = originals[name].decode()
        current = old
        log = []
        for before, after, count in changes:
            need(before != after and current.count(before) == count and after not in current,
                 "one exact complete native specialization: " + name)
            current = current.replace(before, after)
            log.append(dict(before=before, after=after, occurrences=count))
        inverse = current
        for row in reversed(log):
            need(inverse.count(row["after"]) == row["occurrences"], "whole body inverse cardinality")
            inverse = inverse.replace(row["after"], row["before"])
        need(inverse == old, "every original native byte restored: " + name)
        replacements[name] = current.encode()
        edits.append(dict(name=name, edits=log, original=identity(old),
                          derived=identity(current), complete_original_inverse=True))

    f = F("leaf_valid", A("s", "node")); s, node = f.start
    good = f.call(PREFIX + "previous_f64ad_node_valid", s, node)
    f.branch(f.op("compare.eq", good, f.const(1)), "fields", [s, node], "no", [])
    s, node = f.block("fields", A("s", "node")); p = f.call("dptr", s, node)
    ok = combine(f, [f.op("compare.eq", f.load(s, p, 40), f.const(0)),
                     f.op("compare.eq", f.load(s, p, 32), f.const(1)),
                     f.op("compare.le", f.load(s, p, 8), f.const(256))])
    f.ret(f.choose(ok, f.const(1), f.const(0)))
    result(f, "no", 0); add(f)

    f = F("copy_valid", A("s", "node")); s, node = f.start
    good = f.call("f64ad_geometry", s, node)
    f.branch(f.op("compare.eq", good, f.const(1)), "fields", [s, node], "no", [])
    s, node = f.block("fields", A("s", "node")); p = f.call("dptr", s, node)
    # A clone is an owned, non-view op17 edge, with no Saved values or private
    # workspaces.  Keep every zero predicate from the original F64 node model.
    forbidden = (24, 56, 80, 88, 160, 168, 176, 184, 232, 248, 256, 264, 272,
                 280, 288, 296, 328, 344, 352, 368, 376, 408,
                 *range(416, 576, 8), 584, 592, 600, 608, 616, 624, 632, 640, 648, 656, 664)
    bits = f.const(0)
    for field in forbidden:
        bits = f.op("bit.or", bits, f.load(s, p, field))
    parent_node = f.load(s, p, 48)
    ok = combine(f, [f.op("compare.eq", bits, f.const(0)),
        f.op("compare.eq", f.load(s, p, 40), f.const(17)),
        f.op("compare.eq", f.load(s, p, 32), f.const(1)),
        f.op("compare.eq", f.load(s, p, 72), f.const(1)),
        f.op("compare.le", f.load(s, p, 8), f.const(256)),
        f.op("compare.le", f.load(s, p, 312), f.load(s, p, 208)),
        f.op("compare.gt", parent_node, f.const(0)), f.op("compare.lt", parent_node, node)])
    f.branch(ok, "binding", [s, node, p, parent_node], "no", [])
    s, node, p, parent_node = f.block("binding", A("s", "node", "p", "parent"))
    ok = f.call("f64ad_binding_valid", s, node)
    f.branch(f.op("compare.eq", ok, f.const(1)), "parent", [s, node, p, parent_node], "no", [])
    s, node, p, parent_node = f.block("parent", A("s", "node", "p", "parent"))
    ok = f.own("leaf_valid", s, parent_node)
    f.branch(f.op("compare.eq", ok, f.const(1)), "independent", [s, node, p, parent_node], "no", [])
    s, node, p, parent_node = f.block("independent", A("s", "node", "p", "parent"))
    pp = f.call("dptr", s, parent_node)
    ok = combine(f, [f.op("compare.eq", f.call("gradient_shape_matches", s, node, parent_node), f.const(1)),
        f.op("compare.ne", f.load(s, p, 216), f.load(s, pp, 216)),
        f.op("compare.ne", f.load(s, p, 224), f.load(s, pp, 224))])
    f.ret(f.choose(ok, f.const(1), f.const(0)))
    result(f, "no", 0); add(f)

    # Matches the dense branch of PyTorch's gradient-layout contract.  Size-one
    # axes ignore the parameter stride but reject a zero gradient stride.
    f = F("contract_matches", A("s", "target", "gradient")); s, target, gradient = f.start
    p = f.call("dptr", s, target); q = f.call("dptr", s, gradient)
    rank = f.load(s, p)
    f.jump("loop", [s, p, q, rank, f.const(0)])
    s, p, q, rank, axis = f.block("loop", A("s", "p", "q", "rank", "axis"))
    f.branch(f.op("compare.lt", axis, rank), "axis", [s, p, q, rank, axis], "yes", [])
    s, p, q, rank, axis = f.block("axis", A("s", "p", "q", "rank", "axis"))
    delta = f.op("int.mul.wrap", axis, f.const(8))
    size = f.load(s, f.op("int.add.wrap", p, delta), 96)
    ps = f.load(s, f.op("int.add.wrap", p, delta), 128)
    gs = f.load(s, f.op("int.add.wrap", q, delta), 128)
    singleton = f.op("compare.eq", size, f.const(1))
    single_good = f.op("compare.ne", gs, f.const(0))
    equal = f.op("compare.eq", ps, gs)
    good = f.op("bool.or", f.op("bool.and", singleton, single_good),
                f.op("bool.and", f.op("compare.ne", size, f.const(1)), equal))
    f.branch(good, "next", [s, p, q, rank, axis], "no", [])
    s, p, q, rank, axis = f.block("next", A("s", "p", "q", "rank", "axis"))
    f.jump("loop", [s, p, q, rank, f.op("int.add.wrap", axis, f.const(1))])
    result(f, "yes", 1); result(f, "no", 0); add(f)

    # policy0: a private contribution from an existing unary edge; policy1:
    # root gradient held by backward; policy2: a contiguous retain_grad copy.
    # These copies contain no arithmetic: all64 source bits are preserved.
    f = F("gradient_copy", A("s", "target", "seed", "policy")); s, target, seed, policy = f.start
    p = f.call("dptr", s, target)
    y = f.call("typed_descriptor", s, f.load(s, p), f.at(p, 96), f.const(0), f.const(1), f.const(4))
    f.branch(f.op("compare.ne", y, f.const(0)), "classify", [s, target, seed, policy, p, y], "zero", [])
    s, target, seed, policy, p, y = f.block("classify", A("s", "target", "seed", "policy", "p", "y"))
    dense = f.call("is_dense", s, target)
    dense = f.choose(f.op("compare.eq", policy, f.const(2)), f.const(0), dense)
    f.branch(f.op("compare.eq", dense, f.const(1)), "layout", [s, seed, policy, p, y, dense, f.const(0)],
             "copy_start", [s, target, seed, policy, p, y, dense])
    s, seed, policy, p, y, dense, axis = f.block("layout", A("s", "seed", "policy", "p", "y", "dense", "axis"))
    f.branch(f.op("compare.lt", axis, f.load(s, p)), "layout_axis", [s, seed, policy, p, y, dense, axis],
             "layout_done", [s, seed, policy, p, y, dense])
    s, seed, policy, p, y, dense, axis = f.block("layout_axis", A("s", "seed", "policy", "p", "y", "dense", "axis"))
    yp = f.call("dptr", s, y); delta = f.op("int.mul.wrap", axis, f.const(8))
    stride = f.load(s, f.op("int.add.wrap", p, delta), 128)
    f.put(s, f.op("int.add.wrap", yp, delta), 128, stride)
    f.jump("layout", [s, seed, policy, p, y, dense, f.op("int.add.wrap", axis, f.const(1))])
    s, seed, policy, p, y, dense = f.block("layout_done", A("s", "seed", "policy", "p", "y", "dense"))
    target = f.load(s, p, 64)
    f.jump("copy_start", [s, target, seed, policy, p, y, dense])
    s, target, seed, policy, p, y, dense = f.block("copy_start", A("s", "target", "seed", "policy", "p", "y", "dense"))
    f.jump("loop", [s, target, seed, policy, y, dense, f.load(s, p, 8), f.const(0)])
    s, target, seed, policy, y, dense, count, i = f.block("loop", A("s", "target", "seed", "policy", "y", "dense", "count", "i"))
    f.branch(f.op("compare.lt", i, count), "read", [s, target, seed, policy, y, dense, count, i],
             "version", [s, target, seed, policy, y, dense])
    s, target, seed, policy, y, dense, count, i = f.block("read", A("s", "target", "seed", "policy", "y", "dense", "count", "i"))
    f.branch(f.op("compare.eq", seed, f.const(0)), "one", [s, target, seed, policy, y, dense, count, i],
             "value", [s, target, seed, policy, y, dense, count, i])
    s, target, seed, policy, y, dense, count, i = f.block("one", A("s", "target", "seed", "policy", "y", "dense", "count", "i"))
    f.jump("store", [s, target, seed, policy, y, dense, count, i, f.const(4607182418800017408)])
    s, target, seed, policy, y, dense, count, i = f.block("value", A("s", "target", "seed", "policy", "y", "dense", "count", "i"))
    word = f.call("tget", s, seed, i)
    f.jump("store", [s, target, seed, policy, y, dense, count, i, word])
    s, target, seed, policy, y, dense, count, i, word = f.block("store", A("s", "target", "seed", "policy", "y", "dense", "count", "i", "word"))
    address = f.call("taddr", s, y, i)
    stored = f.call("typed_store", s, address, f.const(8), word)
    f.branch(f.op("compare.eq", stored, f.const(1)), "next", [s, target, seed, policy, y, dense, count, i], "zero", [])
    s, target, seed, policy, y, dense, count, i = f.block("next", A("s", "target", "seed", "policy", "y", "dense", "count", "i"))
    f.jump("loop", [s, target, seed, policy, y, dense, count, f.op("int.add.wrap", i, f.const(1))])
    s, target, seed, policy, y, dense = f.block("version", A("s", "target", "seed", "policy", "y", "dense"))
    f.branch(f.op("compare.eq", dense, f.const(1)), "dense_version", [s, target, seed, policy, y], "done", [y])
    s, target, seed, policy, y = f.block("dense_version", A("s", "target", "seed", "policy", "y"))
    must_copy = f.op("bool.or", f.op("compare.eq", policy, f.const(1)), f.op("compare.eq", seed, f.const(0)))
    f.branch(must_copy, "bump", [s, y], "contract", [s, target, seed, y])
    s, target, seed, y = f.block("contract", A("s", "target", "seed", "y"))
    obeys = f.own("contract_matches", s, target, seed)
    f.branch(f.op("compare.eq", obeys, f.const(1)), "done", [y], "bump", [s, y])
    s, y = f.block("bump", A("s", "y")); bumped = f.call("bump_version", s, y)
    f.branch(f.op("compare.eq", bumped, f.const(1)), "done", [y], "zero", [])
    y, = f.block("done", A("y")); f.ret(y)
    result(f, "zero", 0); add(f)

    f = F("root_backward", A("s", "node", "seed", "retain")); s, node, seed, retain = f.start
    good = f.own("copy_valid", s, node)
    f.branch(f.op("compare.eq", good, f.const(1)), "seed_kind", [s, node, seed, retain], "unsupported", [s])
    s, node, seed, retain = f.block("seed_kind", A("s", "node", "seed", "retain"))
    f.branch(f.op("compare.eq", seed, f.const(0)), "implicit", [s, node, seed], "explicit", [s, node, seed])
    s, node, seed = f.block("implicit", A("s", "node", "seed")); p = f.call("dptr", s, node)
    f.branch(f.op("compare.eq", f.load(s, p, 8), f.const(1)), "row", [s, node, seed], "shape", [s])
    s, node, seed = f.block("explicit", A("s", "node", "seed")); valid = f.call("valid", s, seed)
    f.branch(f.op("compare.ne", valid, f.const(0)), "seed_shape", [s, node, seed], "zero", [])
    s, node, seed = f.block("seed_shape", A("s", "node", "seed"))
    ok = combine(f, [f.op("compare.eq", f.call("tensor_dtype", s, seed), f.const(4)),
        f.op("compare.eq", f.call("gradient_shape_matches", s, node, seed), f.const(1))])
    f.branch(ok, "row", [s, node, seed], "shape", [s])
    s, node, seed = f.block("row", A("s", "node", "seed")); row = f.call("retained_row", s, node)
    f.branch(f.op("compare.ne", row, f.const(0)), "allocate", [s, node, seed, row], "broken", [s])
    s, node, seed, row = f.block("allocate", A("s", "node", "seed", "row"))
    p = f.call("dptr", s, node); parent_node = f.load(s, p, 48)
    gradient = f.own("gradient_copy", s, parent_node, seed, f.const(1))
    f.branch(f.op("compare.ne", gradient, f.const(0)), "retain", [s, node, seed, row, parent_node, gradient], "zero", [])
    s, node, seed, row, parent_node, gradient = f.block("retain", A("s", "node", "seed", "row", "parent", "gradient"))
    flag = f.call("so_uget", s, f.at(row, 56))
    f.branch(f.op("compare.eq", flag, f.const(1)), "retained_copy", [s, node, seed, parent_node, gradient],
             "leaf", [s, parent_node, gradient])
    s, node, seed, parent_node, gradient = f.block("retained_copy", A("s", "node", "seed", "parent", "gradient"))
    rg = f.own("gradient_copy", s, node, seed, f.const(2))
    f.branch(f.op("compare.ne", rg, f.const(0)), "retained_assign", [s, node, parent_node, gradient, rg], "zero", [])
    s, node, parent_node, gradient, rg = f.block("retained_assign", A("s", "node", "parent", "gradient", "rg"))
    done = f.call("f64ad_accumulate", s, node, rg)
    f.branch(f.op("compare.eq", done, f.const(1)), "leaf", [s, parent_node, gradient], "zero", [])
    s, parent_node, gradient = f.block("leaf", A("s", "parent", "gradient"))
    # No Saved values exist for this edge.  It remains reusable after a
    # retain_graph=False backward, as real CloneBackward does.
    f.ret(f.call("f64ad_accumulate", s, parent_node, gradient))
    result(f, "zero", 0); error(f, "unsupported", 7); error(f, "shape", 2); error(f, "broken", 9); add(f)

    for name, extra in (("clone", ()), ("native_memory_format_clone", ("format",))):
        arguments = A("s", "node", *extra)
        f = F("wrap_" + name, arguments); values = f.start; s, node = values[:2]
        ok = f.call("valid", s, node)
        f.branch(f.op("compare.ne", ok, f.const(0)), "classify", values, "zero", [])
        values = f.block("classify", arguments); s, node = values[:2]; p = f.call("dptr", s, node)
        selected = combine(f, [f.op("compare.eq", f.load(s, p, 576), f.const(4)),
                               f.op("compare.eq", f.load(s, p, 32), f.const(1))])
        f.branch(selected, "admit", values, "legacy", values)
        values = f.block("admit", arguments); s, node = values[:2]
        ok = f.own("leaf_valid", s, node)
        f.branch(f.op("compare.eq", ok, f.const(1)), "copy", values, "unsupported", [s])
        values = f.block("copy", arguments); s, node = values[:2]
        fmt = values[2] if extra else f.const(1)
        f.ret(f.call(PREFIX + "previous_native_memory_format_clone", s, node, fmt))
        values = f.block("legacy", arguments)
        f.ret(f.call(PREFIX + "previous_" + name, *values))
        result(f, "zero", 0); error(f, "unsupported", 7); add(f, name)

    f = F("wrap_node_valid", A("s", "node")); s, node = f.start
    old = f.call(PREFIX + "previous_f64ad_node_valid", s, node)
    f.branch(f.op("compare.eq", old, f.const(1)), "yes", [], "copy", [s, node])
    s, node = f.block("copy", A("s", "node")); f.ret(f.own("copy_valid", s, node))
    result(f, "yes", 1); add(f, "f64ad_node_valid")

    changed("f64ad_chain_check", [(
        "  branch v9 yes() unary(kind_s,kind_node,v4,v7)\n",
        "  branch v9 yes() clone_or_unary(kind_s,kind_node,v4,v7)\n"
        "block clone_or_unary(clone_s:mutbuf,clone_node:u64,clone_p:u64,clone_op:u64)\n"
        "  clone_code:u64 = const() {\"value\":17}\n"
        "  clone_selected:bool = compare.eq(clone_op,clone_code)\n"
        "  branch clone_selected clone_parent(clone_s,clone_p) unary(clone_s,clone_node,clone_p,clone_op)\n"
        "block clone_parent(clone_parent_s:mutbuf,clone_parent_p:u64)\n"
        "  clone_parent_offset:u64 = const() {\"value\":48}\n"
        "  clone_parent_address:u64 = int.add.wrap(clone_parent_p,clone_parent_offset)\n"
        "  clone_parent_node:u64 = call(clone_parent_s,clone_parent_address) {\"function\":\"getw\"}\n"
        "  jump loop(clone_parent_s,clone_parent_node)\n", 1)])

    f = F("wrap_step", A("s", "node", "gradient")); s, node, gradient = f.start
    p = f.call("dptr", s, node)
    f.branch(f.op("compare.eq", f.load(s, p, 40), f.const(17)), "copy", [s, node, gradient, p],
             "legacy", [s, node, gradient])
    s, node, gradient, p = f.block("copy", A("s", "node", "gradient", "p"))
    good = f.own("copy_valid", s, node)
    f.branch(f.op("compare.eq", good, f.const(1)), "identity", [s, gradient, p], "unsupported", [s])
    s, gradient, p = f.block("identity", A("s", "gradient", "p"))
    f.ret(f.own("gradient_copy", s, f.load(s, p, 48), gradient, f.const(0)))
    s, node, gradient = f.block("legacy", A("s", "node", "gradient"))
    f.ret(f.call(PREFIX + "previous_f64ad_step", s, node, gradient))
    error(f, "unsupported", 7); add(f, "f64ad_step")

    f = F("wrap_backward", A("s", "node", "seed", "retain")); s, node, seed, retain = f.start
    good = f.call("f64ad_geometry", s, node)
    f.branch(f.op("compare.eq", good, f.const(1)), "classify", [s, node, seed, retain],
             "legacy", [s, node, seed, retain])
    s, node, seed, retain = f.block("classify", A("s", "node", "seed", "retain")); p = f.call("dptr", s, node)
    f.branch(f.op("compare.eq", f.load(s, p, 40), f.const(17)), "copy", [s, node, seed, retain],
             "legacy", [s, node, seed, retain])
    s, node, seed, retain = f.block("copy", A("s", "node", "seed", "retain"))
    f.ret(f.own("root_backward", s, node, seed, retain))
    s, node, seed, retain = f.block("legacy", A("s", "node", "seed", "retain"))
    f.ret(f.call(PREFIX + "previous_f64ad_backward", s, node, seed, retain)); add(f, "f64ad_backward")

    changed("tensor_row_release", [(
        "  v54:bool = bool.and(v53,v46)\n  v55:bool = bool.and(v54,v48)\n",
        "  v54:bool = bool.and(v53,v46)\n"
        "  clone_old_unary:bool = bool.and(v54,v48)\n"
        "  clone_release_code:u64 = const() {\"value\":17}\n"
        "  clone_release_selected:bool = compare.eq(v16,clone_release_code)\n"
        "  clone_release_owned:bool = bool.and(v53,clone_release_selected)\n"
        "  v55:bool = bool.or(clone_old_unary,clone_release_owned)\n", 1)])

    need(set(replacements) == set(WRAPPED), "all seven explicit wrapper sites emitted")
    for name in WRAPPED:
        alias = PREFIX + "previous_" + name
        emitted[alias] = originals[name].replace(("fn " + name + "(").encode(),
                                                ("fn " + alias + "(").encode(), 1)
    need(not set(emitted) & set(originals), "all additions are disjoint from the complete parent")
    source = parent
    for name in WRAPPED:
        need(source.count(originals[name]) == 1, "one entire original wrapper body")
        source = source.replace(originals[name], replacements[name], 1)
    suffix = b"".join(emitted.values())
    source += suffix
    inverse = source[:-len(suffix)]
    for name in reversed(WRAPPED):
        alias = PREFIX + "previous_" + name
        restored = emitted[alias].replace(("fn " + alias + "(").encode(),
                                         ("fn " + name + "(").encode(), 1)
        need(restored == originals[name], "every full fallback alias restores its original")
        need(inverse.count(replacements[name]) == 1, "one whole inverse wrapper site")
        inverse = inverse.replace(replacements[name], restored, 1)
    need(inverse == parent, "complete 8,929,615-byte parent inverse")
    after = functions(source)
    need(len(after) == 2712 + len(emitted) and set(after) == set(originals) | set(emitted),
         "entire successor function inventory")
    need(all(after[n] == originals[n] for n in originals if n not in WRAPPED),
         "all remaining original native functions unchanged")
    need(path.read_bytes() == raw_dsl, "whole original native emitter remains unchanged")
    report = dict(schema="heptatorch.f64-clone-autograd.emission.v1",
        status="PASS_COMPLETE_SOURCE_INVERSE", parent=PARENT, source=identity(source),
        functions=len(after), added_functions=list(emitted), changed_functions=list(WRAPPED),
        original_dsl=dict(path=DSL, **identity(raw_dsl)), complete_parent_inverse=True,
        complete_fallback_aliases=True, complete_body_derivations=edits,
        untouched_parent_functions=2712-len(WRAPPED), no_new_wire_opcodes=True,
        command_body_unchanged=after["command"] == originals["command"],
        no_new_descriptor_fields=True, first_order_only=True, direct_leaf_parent_only=True,
        dtype_id=4, ranks=list(range(5)), maximum_leaf_elements=256,
        native_executed=False, Torch_executed=False, numerical_qualification=False,
        full_pytorch_rewrite_complete=False)
    return source, b"".join(replacements.values()) + suffix, report
