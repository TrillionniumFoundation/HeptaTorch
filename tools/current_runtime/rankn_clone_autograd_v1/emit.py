#!/usr/bin/env python3
"""Emit a bounded, independently owned F32 rank-N CloneBackward endpoint.

This generator edits HIA source only. Tensor values, gradient arithmetic,
reference counting, graph traversal and transaction handling execute natively.
"""
import argparse
import hashlib
import importlib.util
import json
from pathlib import Path
import re

HERE = Path(__file__).resolve().parent
PARENT = "b2b8a09c6c7bc492788425907b16a2a6b908717d3882a39351f68b256103ad3e"
PREFIX = "rankn_clone_ad_"
DSL = HERE.parent / "rankn_strided_autograd_v1/emit.py"
DSL_SHA = "22d882f38c00fed7d62746eb9d5c7f59826d900a4ba9f0cd84e7d7998a7c1e77"
WRAPPED = ("strided60015_leaf_structure", "private_tensor", "rankn_descriptor_valid",
           "u1542_rankn_adview_or_original_descriptor_valid", "dtype_original_graph_node_release", "command")


def need(condition, message):
    if not condition:
        raise ValueError(message)


def sha(value):
    return hashlib.sha256(value.encode() if isinstance(value, str) else value).hexdigest()


def functions(raw):
    text = raw.decode() if isinstance(raw, bytes) else raw
    rows = list(re.finditer(r"^fn (\w+)\([^\n]*\n[\s\S]*?^end\n", text, re.M))
    result = {row[1]: row[0] for row in rows}
    need(len(rows) == len(result) == len(re.findall(r"^fn ", text, re.M)), "all complete distinct functions")
    return result


def generate(parent, expected_parent_sha256=PARENT):
    need(re.fullmatch(r"[0-9a-f]{64}", expected_parent_sha256) and sha(parent) == expected_parent_sha256,
         "explicit complete parent identity")
    original = functions(parent)
    need(len(original) >= 2455 and PREFIX.encode() not in parent and b'"value":60020}' not in parent,
         "unused namespace and opcode on complete parent")
    need(sha(DSL.read_bytes()) == DSL_SHA, "whole pinned HIA emitter primitives")
    spec = importlib.util.spec_from_file_location("clone_ad_hia_primitives", DSL)
    dsl = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(dsl)
    dsl.PREFIX = PREFIX
    F, args, result, error = dsl.Function, dsl.args, dsl.result, dsl.error
    emitted, derivations = [], []

    def add(f):
        emitted.append(f.done())

    def clone(name, suffix, calls=None, edits=()):
        before = original[name]
        transformations = [("fn " + name + "(", "fn " + PREFIX + suffix + "(")]
        transformations += [('"function":"' + a + '"', '"function":"' + b + '"')
                            for a, b in (calls or {}).items()]
        transformations += list(edits)
        current, log = before, []
        for old, new in transformations:
            count = current.count(old)
            need(count > 0 and old != new and new not in current, (name, "unambiguous exact substitution", old))
            current = current.replace(old, new)
            log.append(dict(before=old, after=new, count=count))
        inverse = current
        for edit in reversed(log):
            need(inverse.count(edit["after"]) == edit["count"], "complete specialization inverse")
            inverse = inverse.replace(edit["after"], edit["before"])
        need(inverse == before, "every original function byte recovered")
        derivations.append(dict(original=name, emitted=PREFIX + suffix, original_sha256=sha(before),
                                emitted_sha256=sha(current), edits=log, complete_original_inverse=True))
        emitted.append(current)

    def conjunction(f, values):
        it = iter(values)
        value = next(it)
        for other in it:
            value = f.op("bool.and", value, other)
        return value

    # Clone structure deliberately does not call source_valid: the source leaf
    # census may inspect these nodes while admitting that leaf. Full copy_valid
    # separately admits the complete immediate parent, avoiding validator cycles.
    f = F("copy_structure", args("s", "node")); s, node = f.start
    header = f.call("strided60015_header", s, node)
    f.branch(f.op("compare.eq", header, f.const(1)), "fields", [s, node], "no", [])
    s, node = f.block("fields", args("s", "node")); p = f.call("dptr", s, node)
    # Geometry/public/storage identity fields are checked by the complete
    # inherited geometry validator. Everything else is fixed here.
    zero_fields = [24, 56, 80, 88, 160, 168, 176, 184, 208, 232, 248, 256, 264, 272,
                   280, 288, 296, 312, 328, 336, 344, 352, 360, 368, 376, 384, 392,
                   400, 408, 416, 424, 432, 440, 448, 456, 464, 472, 480, 488,
                   496, 504, 512, 520, 528, 536, 544, 552, 560, 568, 584, 592,
                   600, 608, 616, 624, 632, 640, 648, 656, 664]
    bits = f.const(0)
    for field in zero_fields:
        bits = f.op("bit.or", bits, f.load(s, p, field))
    parent = f.load(s, p, 48)
    ok = conjunction(f, [f.op("compare.eq", bits, f.const(0)),
        f.op("compare.eq", f.load(s, p, 40), f.const(17)),
        f.op("compare.eq", f.load(s, p, 72), f.const(1)),
        f.op("compare.le", f.load(s, p, 8), f.const(4096)),
        f.op("compare.gt", parent, f.const(0)), f.op("compare.lt", parent, node)])
    f.branch(ok, "parent", [s, node, p, parent], "no", [])
    s, node, p, parent = f.block("parent", args("s", "node", "p", "parent"))
    pp = f.call("dptr", s, parent)
    ok = conjunction(f, [f.op("compare.eq", f.load(s, pp, 304), f.const(1)),
        f.op("compare.eq", f.load(s, pp, 240), f.const(1)),
        f.op("compare.eq", f.load(s, pp, 32), f.const(1)),
        f.op("compare.eq", f.load(s, pp, 576), f.const(0)),
        f.op("compare.lt", f.load(s, pp, 320), f.load(s, p, 320)),
        f.op("compare.ne", f.load(s, pp, 216), f.load(s, p, 216)),
        f.op("compare.ne", f.load(s, pp, 224), f.load(s, p, 224)),
        f.op("compare.eq", f.call("strided60015_shape_equal", s, parent, node), f.const(1)),
        f.op("compare.eq", f.call("rankn_i64_default_dense", s, node), f.const(1))])
    f.branch(ok, "owners", [s, node, p], "no", [])
    s, node, p = f.block("owners", args("s", "node", "p"))
    sr = f.call("so_storage_live", s, f.load(s, p, 216))
    vr = f.call("so_version_live", s, f.load(s, p, 224))
    ok = conjunction(f, [f.op("compare.ne", sr, f.const(0)), f.op("compare.ne", vr, f.const(0))])
    f.branch(ok, "rows", [s, p, sr, vr], "no", [])
    s, p, sr, vr = f.block("rows", args("s", "p", "sr", "vr"))
    def uget(pointer, offset):
        return f.call("so_uget", s, f.at(pointer, offset))
    ok = conjunction(f, [f.op("compare.eq", uget(sr, 24), f.op("int.mul.wrap", f.load(s, p, 8), f.const(4))),
        f.op("compare.eq", uget(sr, 40), f.const(1)),
        f.op("compare.eq", uget(vr, 24), f.const(1))])
    f.ret(f.choose(ok, f.const(1), f.const(0))); result(f, "no", 0); add(f)

    # Retain every original leaf predicate, replacing only the assumption that
    # all enabled graph edges must also own a root-view edge.
    clone("strided60015_leaf_structure", "leaf_structure_without_view_bound", edits=(
        ("av254:bool = compare.le(av235,av241)", "av254:bool = compare.eq(av235,av235)"),))

    f = F("leaf_census", args("s", "leaf")); s, leaf = f.start
    end = f.call("getw", s, f.const(8))
    f.jump("scan", [s, leaf, end, f.const(1), f.const(0), f.const(0), f.const(0)])
    scan_args = args("s", "leaf", "end", "index", "edges", "roots", "copies")
    s, leaf, end, index, edges, roots, copies = f.block("scan", scan_args)
    f.branch(f.op("compare.lt", index, end), "node", [s, leaf, end, index, edges, roots, copies],
             "done", [s, leaf, edges, roots, copies])
    s, leaf, end, index, edges, roots, copies = f.block("node", scan_args)
    p = f.call("dptr", s, index)
    live = conjunction(f, [f.op("compare.eq", f.load(s, p, 304), f.const(1)),
                           f.op("compare.eq", f.load(s, p, 32), f.const(1))])
    f.branch(live, "classify", [s, leaf, end, index, edges, roots, copies, p],
             "next", [s, leaf, end, index, edges, roots, copies])
    s, leaf, end, index, edges, roots, copies, p = f.block("classify", scan_args + args("p"))
    operation = f.load(s, p, 40)
    parent = f.load(s, p, 48)
    root = f.load(s, p, 640)
    touches = f.op("bool.or", f.op("compare.eq", parent, leaf), f.op("compare.eq", root, leaf))
    f.branch(touches, "kind", [s, leaf, end, index, edges, roots, copies, p, operation, parent, root],
             "next", [s, leaf, end, index, edges, roots, copies])
    s, leaf, end, index, edges, roots, copies, p, operation, parent, root = f.block("kind",
        scan_args + args("p", "operation", "parent", "root"))
    f.branch(f.op("compare.eq", operation, f.const(17)), "copy", [s, leaf, end, index, edges, roots, copies],
             "view", [s, leaf, end, index, edges, roots, copies, p, operation, parent, root])
    s, leaf, end, index, edges, roots, copies = f.block("copy", scan_args)
    valid = f.own("copy_structure", s, index)
    f.branch(f.op("compare.eq", valid, f.const(1)), "next",
             [s, leaf, end, index, f.op("int.add.wrap", edges, f.const(1)), roots,
              f.op("int.add.wrap", copies, f.const(1))], "no", [])
    s, leaf, end, index, edges, roots, copies, p, operation, parent, root = f.block("view",
        scan_args + args("p", "operation", "parent", "root"))
    lp = f.call("dptr", s, leaf)
    ok = conjunction(f, [f.op("compare.eq", operation, f.const(44)),
        f.op("compare.eq", f.load(s, p, 408), f.const(1)),
        f.op("compare.eq", f.load(s, p, 664), f.const(1)),
        f.op("compare.eq", f.load(s, p, 56), f.const(0)),
        f.op("compare.eq", f.load(s, p, 72), f.const(1)),
        f.op("compare.eq", root, leaf),
        f.op("compare.eq", f.load(s, p, 648), f.load(s, lp, 320)),
        f.op("compare.eq", f.load(s, p, 216), f.load(s, lp, 216)),
        f.op("compare.eq", f.load(s, p, 224), f.load(s, lp, 224))])
    add_edge = f.choose(f.op("compare.eq", parent, leaf), f.const(1), f.const(0))
    f.branch(ok, "next", [s, leaf, end, index, f.op("int.add.wrap", edges, add_edge),
             f.op("int.add.wrap", roots, f.const(1)), copies], "no", [])
    s, leaf, end, index, edges, roots, copies = f.block("next", scan_args)
    f.jump("scan", [s, leaf, end, f.op("int.add.wrap", index, f.const(1)), edges, roots, copies])
    s, leaf, edges, roots, copies = f.block("done", args("s", "leaf", "edges", "roots", "copies"))
    p = f.call("dptr", s, leaf)
    ok = conjunction(f, [f.op("compare.eq", f.load(s, p, 88), edges),
        f.op("compare.eq", f.load(s, p, 600), roots),
        f.op("compare.eq", f.load(s, p, 208), f.op("int.add.wrap", edges, roots)),
        f.op("compare.gt", copies, f.const(0))])
    f.ret(f.choose(ok, f.const(1), f.const(0))); result(f, "no", 0); add(f)

    f = F("source_valid", args("s", "node")); s, node = f.start
    leaf = f.call("strided60015_leaf_valid", s, node)
    f.branch(f.op("compare.eq", leaf, f.const(1)), "yes", [], "view", [s, node])
    s, node = f.block("view", args("s", "node"))
    valid = f.call("stridedchain2409_view_valid", s, node)
    f.branch(f.op("compare.eq", valid, f.const(1)), "bounded", [s, node], "no", [])
    s, node = f.block("bounded", args("s", "node")); p = f.call("dptr", s, node)
    f.ret(f.choose(f.op("compare.le", f.load(s, p, 8), f.const(4096)), f.const(1), f.const(0)))
    result(f, "yes", 1); result(f, "no", 0); add(f)

    f = F("copy_valid", args("s", "node")); s, node = f.start
    valid = f.own("copy_structure", s, node)
    f.branch(f.op("compare.eq", valid, f.const(1)), "parent", [s, node], "no", [])
    s, node = f.block("parent", args("s", "node")); p = f.call("dptr", s, node)
    f.ret(f.own("source_valid", s, f.load(s, p, 48))); result(f, "no", 0); add(f)

    f = F("allocate_admit", args("s", "node")); s, node = f.start
    source = f.own("source_valid", s, node)
    f.branch(f.op("compare.eq", source, f.const(1)), "yes", [], "seed", [s, node])
    s, node = f.block("seed", args("s", "node"))
    valid = f.call("strided60015_gradient_valid", s, node, f.const(0))
    f.branch(f.op("compare.eq", valid, f.const(1)), "yes", [], "bad", [s])
    result(f, "yes", 1); error(f); add(f)

    clone("rankn_clone_common_tensor", "allocate", {"rankn_views_admit": PREFIX + "allocate_admit"}, edits=(
        ('call(st_s,st_left,st_right,st_rank,st_shape,output_strides) {"function":"rankn_clone_common_layout"}',
         'call(st_s,st_left,st_right,st_rank,st_shape,output_strides,st_action) {"function":"rankn_to_copy_layout"}'),))

    f = F("make", args("s", "source", "mode")); s, source, mode = f.start
    valid = f.own("source_valid", s, source)
    ok = conjunction(f, [f.op("compare.eq", valid, f.const(1)), f.op("compare.le", mode, f.const(1))])
    f.branch(ok, "allocate", [s, source, mode], "bad", [s])
    s, source, mode = f.block("allocate", args("s", "source", "mode"))
    node = f.own("allocate", s, source, source, mode)
    f.branch(f.op("compare.ne", node, f.const(0)), "record", [s, source, node], "zero", [])
    s, source, node = f.block("record", args("s", "source", "node")); p = f.call("dptr", s, node)
    f.put(s, p, 32, f.const(1))
    recorded = f.call("record", s, node, f.const(17), source, f.const(0))
    f.branch(f.op("compare.ne", recorded, f.const(0)), "validate", [s, node], "zero", [])
    s, node = f.block("validate", args("s", "node")); valid = f.own("copy_valid", s, node)
    f.branch(f.op("compare.eq", valid, f.const(1)), "done", [node], "corrupt", [s])
    node, = f.block("done", args("node")); f.ret(node)
    result(f, "zero", 0); error(f); error(f, "corrupt", 9); add(f)

    # Direct-leaf CloneBackward passes the seed unchanged mathematically. Its
    # public seed must remain independently owned, so allocate the leaf's exact
    # dense gradient layout and use the inherited logical byte-copy loop.
    clone("stridedfix2398_clone_gradient", "identity_gradient", edits=(
        ('  v37:u64 = call(copy_s,v31,v34,v36) {"function":"rankn_copy_same_buffer_bytes"}',
         '  identity_copy_action:u64 = const() {"value":1}\n'
         '  v37:u64 = call(copy_s,copy_gradient,copy_gradient,copy_clone,identity_copy_action) {"function":"rankn_clone_common_fill"}'),
        ('  v49:u64 = call(release_temporary_s,v48,v46) {"function":"putw"}',
         '  v49:u64 = const() {"value":1}'),))
    # Empty gradients cannot enter the legacy fill helper's nonempty capacity
    # check. Keep all other original instructions, with one exact empty branch.
    before = emitted[-1]
    old = '  v37:u64 = call(copy_s,copy_gradient,copy_gradient,copy_clone,identity_copy_action) {"function":"rankn_clone_common_fill"}'
    new = '  v37:u64 = call(copy_s,copy_gradient,copy_clone,copy_count) {"function":"rankn_clone_ad_identity_fill"}'
    need(before.count(old) == 1 and new not in before, "identity fill specialization")
    emitted[-1] = before.replace(old, new)
    derivations[-1]["edits"].append(dict(before=old, after=new, count=1))
    derivations[-1]["emitted_sha256"] = sha(emitted[-1])
    f = F("identity_fill", args("s", "seed", "gradient", "count")); s, seed, gradient, count = f.start
    f.branch(f.op("compare.eq", count, f.const(0)), "yes", [], "copy", [s, seed, gradient])
    s, seed, gradient = f.block("copy", args("s", "seed", "gradient"))
    f.ret(f.call("rankn_clone_common_fill", s, seed, seed, gradient, f.const(1)))
    result(f, "yes", 1); add(f)

    f = F("backward", args("s", "node", "seed", "retain")); s, node, seed, retain = f.start
    valid = f.own("copy_valid", s, node)
    ok = conjunction(f, [f.op("compare.eq", valid, f.const(1)), f.op("compare.le", retain, f.const(1))])
    f.branch(ok, "seed", [s, node, seed], "bad", [s])
    s, node, seed = f.block("seed", args("s", "node", "seed"))
    ok = conjunction(f, [f.op("compare.eq", f.call("strided60015_gradient_valid", s, seed, f.const(0)), f.const(1)),
        f.op("compare.eq", f.call("strided60015_shape_equal", s, node, seed), f.const(1))])
    f.branch(ok, "finite", [s, node, seed], "shape", [s])
    s, node, seed = f.block("finite", args("s", "node", "seed")); sp = f.call("dptr", s, seed)
    ok = conjunction(f, [f.op("compare.eq", f.call("strided60015_finite", s, seed), f.const(1)),
        f.op("compare.eq", f.load(s, sp, 400), f.const(0))])
    f.branch(ok, "parent", [s, node, seed], "bad", [s])
    s, node, seed = f.block("parent", args("s", "node", "seed")); p = f.call("dptr", s, node)
    parent = f.load(s, p, 48); begin = f.call("getw", s, f.const(8))
    leaf = f.call("strided60015_leaf_valid", s, parent)
    f.branch(f.op("compare.eq", leaf, f.const(1)), "identity", [s, parent, seed, begin],
             "view", [s, parent, seed, begin])
    s, parent, seed, begin = f.block("identity", args("s", "parent", "seed", "begin"))
    contribution = f.own("identity_gradient", s, parent, seed)
    f.jump("accumulate", [s, parent, contribution, begin])
    s, parent, seed, begin = f.block("view", args("s", "parent", "seed", "begin"))
    p = f.call("dptr", s, parent); root = f.load(s, p, 640)
    contribution = f.call("stridedchain2409_contribution", s, parent, seed)
    f.jump("accumulate", [s, root, contribution, begin])
    s, root, contribution, begin = f.block("accumulate", args("s", "root", "contribution", "begin"))
    f.branch(f.op("compare.ne", contribution, f.const(0)), "bind", [s, root, contribution, begin], "zero", [])
    s, root, contribution, begin = f.block("bind", args("s", "root", "contribution", "begin"))
    bound = f.call("strided60015_accumulate", s, root, contribution)
    f.branch(f.op("compare.eq", bound, f.const(1)), "finish", [s, begin], "zero", [])
    s, begin = f.block("finish", args("s", "begin")); f.ret(f.call("finish_command", s, begin))
    result(f, "zero", 0); error(f); error(f, "shape", 2); add(f)

    f = F("node_valid", args("s", "node")); s, node = f.start
    old = f.call("strided60015_node_valid", s, node)
    f.branch(f.op("compare.eq", old, f.const(1)), "yes", [], "copy", [s, node])
    s, node = f.block("copy", args("s", "node")); f.ret(f.own("copy_valid", s, node))
    result(f, "yes", 1); add(f)
    clone("strided60015_lookup", "lookup", {"strided60015_node_valid": PREFIX + "node_valid"})
    clone("strided60015_drop", "drop", {"strided60015_lookup": PREFIX + "lookup"})
    clone("stridedchain2409_response", "response", edits=(('"value":60016', '"value":60020'),))
    clone("stridedchain2409_command", "command", {
        "strided60015_lookup": PREFIX + "lookup", "stridedchain2409_backward": PREFIX + "backward",
        "strided60015_drop": PREFIX + "drop", "stridedchain2409_response": PREFIX + "response"}, edits=(
        ('  v36:u64 = call(range_r,range_geometry,range_bytes,range_floor) {"function":"rankn_wire_range"}\n'
         '  v37:u64 = const() {"value":1}\n  v38:bool = compare.eq(v36,v37)',
         '  clone_mode_limit:u64 = const() {"value":1}\n'
         '  clone_mode_valid:bool = compare.le(range_geometry,clone_mode_limit)\n'
         '  clone_argument_zero:u64 = const() {"value":0}\n'
         '  clone_reserved_valid:bool = compare.eq(range_bytes,clone_argument_zero)\n'
         '  v38:bool = bool.and(clone_mode_valid,clone_reserved_valid)'),
        ('call(create_r,create_s,create_source,create_geometry,create_bytes) {"function":"stridedchain2409_make"}',
         'call(create_s,create_source,create_geometry) {"function":"rankn_clone_ad_make"}'),))

    # Wrapper bodies are emitted with temporary prefix names, then renamed by
    # the composer; every previous full body remains under a separate alias.
    f = F("wrap_strided60015_leaf_structure", args("s", "node")); s, node = f.start
    old = f.call(PREFIX + "previous_strided60015_leaf_structure", s, node)
    f.branch(f.op("compare.eq", old, f.const(1)), "yes", [], "extension", [s, node])
    s, node = f.block("extension", args("s", "node"))
    structural = f.own("leaf_structure_without_view_bound", s, node)
    f.branch(f.op("compare.eq", structural, f.const(1)), "census", [s, node], "no", [])
    s, node = f.block("census", args("s", "node")); f.ret(f.own("leaf_census", s, node))
    result(f, "yes", 1); result(f, "no", 0); add(f)

    for target in ("rankn_descriptor_valid", "u1542_rankn_adview_or_original_descriptor_valid"):
        f = F("wrap_" + target, args("s", "node")); s, node = f.start
        old = f.call(PREFIX + "previous_" + target, s, node)
        f.branch(f.op("compare.eq", old, f.const(1)), "yes", [], "extension", [s, node])
        s, node = f.block("extension", args("s", "node")); f.ret(f.own("copy_valid", s, node))
        result(f, "yes", 1); add(f)
    f = F("wrap_private_tensor", args("s", "node", "generation")); s, node, generation = f.start
    old = f.call(PREFIX + "previous_private_tensor", s, node, generation)
    f.branch(f.op("compare.ne", old, f.const(0)), "accepted", [old], "extension", [s, node, generation])
    s, node, generation = f.block("extension", args("s", "node", "generation"))
    valid = f.own("copy_valid", s, node)
    f.branch(f.op("compare.eq", valid, f.const(1)), "private", [s, node, generation], "no", [])
    s, node, generation = f.block("private", args("s", "node", "generation"))
    f.ret(f.call("rankn_previous_private_tensor", s, node, generation))
    pointer, = f.block("accepted", args("pointer")); f.ret(pointer)
    result(f, "no", 0); add(f)
    f = F("wrap_dtype_original_graph_node_release", args("s", "node")); s, node = f.start
    valid = f.own("copy_valid", s, node)
    f.branch(f.op("compare.eq", valid, f.const(1)), "ordered", [s, node], "previous", [s, node])
    s, node = f.block("ordered", args("s", "node")); f.ret(f.call("tb221_graph_node_release_ordered", s, node))
    s, node = f.block("previous", args("s", "node"))
    f.ret(f.call(PREFIX + "previous_dtype_original_graph_node_release", s, node)); add(f)
    f = F("wrap_command", args("r", "o", "s", "rec", "at", "floor")); r, o, s, rec, at, floor = f.start
    opcode = f.call("getr", r, rec)
    f.branch(f.op("compare.eq", opcode, f.const(60020)), "copy", [r, o, s, rec, at, floor],
             "previous", [r, o, s, rec, at, floor])
    r, o, s, rec, at, floor = f.block("copy", args("r", "o", "s", "rec", "at", "floor"))
    f.ret(f.own("command", r, o, s, rec, at, floor))
    r, o, s, rec, at, floor = f.block("previous", args("r", "o", "s", "rec", "at", "floor"))
    f.ret(f.call(PREFIX + "previous_command", r, o, s, rec, at, floor)); add(f)

    kernels = "".join(emitted).encode()
    new = functions(kernels)
    need(all(name.startswith(PREFIX) for name in new), "complete isolated namespace")
    callees = set(re.findall(r'"function":"(\w+)"', kernels.decode()))
    aliases = {PREFIX + "previous_" + name for name in WRAPPED}
    need(callees <= set(original) | set(new) | aliases, "all native callees resolved")
    deps = sorted((callees & set(original)) | set(WRAPPED) |
                  {row["original"] for row in derivations})
    for row in derivations:
        recovered = new[row["emitted"]]
        for edit in reversed(row["edits"]):
            need(recovered.count(edit["after"]) == edit["count"], "complete final derivation inverse")
            recovered = recovered.replace(edit["after"], edit["before"])
        need(recovered == original[row["original"]], "entire final original body recovered")
    report = dict(schema="heptatorch.rankn-clone-autograd.emission.v1", parent_sha256=sha(parent),
        parent_functions=len(original), kernels_sha256=sha(kernels), kernels_bytes=len(kernels),
        dsl_sha256=DSL_SHA, emitted_functions=list(new), wrapped_functions=list(WRAPPED),
        dependencies={name: sha(original[name]) for name in deps}, derivations=derivations,
        numerical_execution_in_python=False, graph_operation=17, opcode=60020)
    return kernels, report


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--parent", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    kernels, report = generate(args.parent.read_bytes())
    args.output.mkdir(parents=True, exist_ok=False)
    (args.output / "kernels.hepta").write_bytes(kernels)
    (args.output / "emission.json").write_text(json.dumps(report, sort_keys=True, indent=2) + "\n")
    print(json.dumps({k: v for k, v in report.items() if k not in ("dependencies", "derivations")}, sort_keys=True))


if __name__ == "__main__":
    main()
