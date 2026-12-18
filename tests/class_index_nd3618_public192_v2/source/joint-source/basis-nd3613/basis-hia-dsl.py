#!/usr/bin/env python3
"""Emit actual HIA F32 rank-N direct-leaf AsStrided autograd machinery.

Python here edits source text and checks complete inverses. All Tensor values,
reductions, gradient accumulation, ownership, and dispatch run in emitted HIA.
"""
import argparse
import hashlib
import json
from pathlib import Path
import re

PARENT_SHA256 = "2b48bb6dfd8b71a9f0bb8eea3e2b19c95aed34873c42d9a8db4618193688cf2a"
PARENT_BYTES = 7315323
PARENT_FUNCTIONS = 2350
PREFIX = "strided60015_"
WRAPPED = ("private_tensor", "rankn_descriptor_valid", "rankn_adview_common_private_base", "command")


def need(condition, message):
    if not condition:
        raise ValueError(message)


def identity(raw):
    if isinstance(raw, str):
        raw = raw.encode()
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())


def args(*names):
    return [(name, "mutbuf" if name in ("s", "o") else "readbuf" if name == "r" else "u64")
            for name in names]


class Function:
    def __init__(self, suffix, arguments):
        self.name = PREFIX + suffix
        self.arguments = arguments
        self.lines, self.labels, self.edges = [], {}, []
        self.count = 0
        self.start = self.block("start", arguments)

    def block(self, label, arguments):
        need(label not in self.labels, "unique native block " + self.name + ":" + label)
        values = [label + "_" + name for name, _ in arguments]
        need(len(values) <= 16 and len(values) == len(set(values)), "bounded distinct block arguments")
        self.labels[label] = len(values)
        self.lines.append("block " + label + "(" + ",".join(
            value + ":" + kind for value, (_, kind) in zip(values, arguments)) + ")")
        return values

    def emit(self, kind, op, *values, attrs=None):
        self.count += 1
        value = "v" + str(self.count)
        line = "  " + value + ":" + kind + " = " + op + "(" + ",".join(values) + ")"
        if attrs is not None:
            line += " " + json.dumps(attrs, separators=(",", ":"))
        self.lines.append(line)
        return value

    def const(self, value):
        return self.emit("u64", "const", attrs={"value": value})

    def call(self, name, *values):
        return self.emit("u64", "call", *values, attrs={"function": name})

    def own(self, name, *values):
        return self.call(PREFIX + name, *values)

    def op(self, name, *values):
        return self.emit("bool" if name.startswith(("compare.", "bool.")) else "u64", name, *values)

    def choose(self, condition, yes, no):
        return self.emit("u64", "select", condition, yes, no)

    def at(self, pointer, field):
        return pointer if field == 0 else self.op("int.add.wrap", pointer, self.const(field))

    def load(self, state, pointer, field=0):
        return self.call("getw", state, self.at(pointer, field))

    def put(self, state, pointer, field, value):
        return self.call("putw", state, self.at(pointer, field), value)

    def jump(self, label, values=()):
        self.edges.append((label, len(values)))
        self.lines.append("  jump " + label + "(" + ",".join(values) + ")")

    def branch(self, condition, left, lv, right, rv):
        self.edges.extend(((left, len(lv)), (right, len(rv))))
        self.lines.append("  branch " + condition + " " + left + "(" + ",".join(lv)
                          + ") " + right + "(" + ",".join(rv) + ")")

    def ret(self, value):
        self.lines.append("  ret(" + value + ")")

    def done(self):
        for label, count in self.edges:
            need(self.labels.get(label) == count, (self.name, label, count, self.labels.get(label)))
        signature = ",".join(name + ":" + kind
                             for name, (_, kind) in zip(self.start, self.arguments))
        return "fn " + self.name + "(" + signature + ") -> (u64) effects(read,write,trap) entry(start)\n" + \
               "\n".join(self.lines) + "\nend\n"


def result(function, label, value):
    function.block(label, [])
    function.ret(function.const(value))


def error(function, label="bad", status=7):
    state, = function.block(label, args("s"))
    function.ret(function.call("terror", state, function.const(status)))


def generate(parent):
    raw = parent if isinstance(parent, bytes) else parent.encode()
    need(identity(raw) == dict(bytes=PARENT_BYTES, sha256=PARENT_SHA256), "exact complete parent2350")
    source = raw.decode()
    matches = list(re.finditer(r"^fn ([A-Za-z_][A-Za-z0-9_]*)\([^\n]*\n[\s\S]*?^end\n", source, re.M))
    originals = {match[1]: match[0] for match in matches}
    need(len(matches) == len(originals) == PARENT_FUNCTIONS, "all 2350 unique parent functions")
    need(PREFIX not in source and '"value":60015}' not in source,
         "complete parent has no successor names or opcode60015 literal")
    emitted, inverse = [], []

    def add(function):
        emitted.append(function.done())

    def clone(old_name, suffix, calls=None, changes=()):
        old = originals[old_name]
        edits = [("fn " + old_name + "(", "fn " + PREFIX + suffix + "(")]
        for before, after in (calls or {}).items():
            edits.append(('"function":"' + before + '"', '"function":"' + after + '"'))
        edits.extend(changes)
        current = old
        log = []
        for before, after in edits:
            count = current.count(before)
            need(count > 0 and before != after, (old_name, "exact clone edit present", before))
            need(after not in current, (old_name, "unambiguous clone inverse", after))
            current = current.replace(before, after)
            log.append(dict(before=before, after=after, occurrences=count))
        recovered = current
        for edit in reversed(log):
            need(recovered.count(edit["after"]) == edit["occurrences"], "all clone substitutions survive")
            recovered = recovered.replace(edit["after"], edit["before"])
        need(recovered == old, "complete original native function inverse: " + old_name)
        inverse.append(dict(original_name=old_name, emitted_name=PREFIX + suffix,
            original=identity(old), emitted=identity(current), edits=log, complete_original_inverse=True))
        emitted.append(current)

    # These full legacy validators are retained as exact reversible specializations.
    clone("u1542_rankn_adview_header_valid", "header", changes=(
        ('av14:u64 = const() {"value":5}', 'av14:u64 = const() {"value":0}'),
        ('av16:u64 = const() {"value":6}', 'av16:u64 = const() {"value":0}')))
    clone("typed_autograd217_base_structure", "leaf_structure", {
        "u1542_rankn_adview_header_valid": PREFIX + "header"})
    clone("typed_autograd217_gradient_structure", "gradient_structure", {
        "u1555_rankn_geometry_count": "rankn_geometry_count"})
    clone("typed_autograd217_gradient_valid", "gradient_valid", {
        "typed_autograd217_gradient_structure": PREFIX + "gradient_structure",
        "u1555_rankn_typed_view_vjp_base_contiguous": PREFIX + "contiguous"}, changes=(
        ('a49:u64 = const() {"value":5}', 'a49:u64 = const() {"value":0}'),
        ('a51:u64 = const() {"value":6}', 'a51:u64 = const() {"value":0}')))
    clone("typed_autograd217_shape_equal", "shape_equal", changes=(
        ('a16:u64 = const() {"value":5}', 'a16:u64 = const() {"value":0}'),
        ('a18:u64 = const() {"value":6}', 'a18:u64 = const() {"value":0}')))
    clone("typed_autograd217_binding_valid", "binding_valid", {
        "typed_autograd217_gradient_valid": PREFIX + "gradient_valid",
        "typed_autograd217_shape_equal": PREFIX + "shape_equal"})
    clone("u1542_rankn_adview_view_valid", "view_valid", {
        "u1542_rankn_adview_header_valid": PREFIX + "header",
        "u1542_rankn_adview_base_valid": PREFIX + "leaf_valid"})
    clone("rankn_create_from_wire", "alias_from_wire", changes=(
        ('v67:bool = compare.eq(v66,v62)', 'v67:bool = compare.le(v66,v12)'),))
    # The alias caller admits only a fully validated direct leaf. Replace the
    # requires_grad test with the exact explicit bound 1, not a temporary flag edit.
    alias_index = len(emitted) - 1
    original_alias = emitted[alias_index]
    need(original_alias.count('v67:bool = compare.le(v66,v12)') == 1, "requires_grad edit")
    # v12 belongs to another SSA block, so emit a local constant in this block.
    fixed_alias = original_alias.replace('  v67:bool = compare.le(v66,v12)',
        '  source_requires_limit:u64 = const() {"value":1}\n  v67:bool = compare.le(v66,source_requires_limit)')
    inverse[-1]["edits"].append(dict(before='  v67:bool = compare.le(v66,v12)',
        after='  source_requires_limit:u64 = const() {"value":1}\n  v67:bool = compare.le(v66,source_requires_limit)',
        occurrences=1))
    inverse[-1]["emitted"] = identity(fixed_alias)
    emitted[alias_index] = fixed_alias

    f = Function("contiguous", args("s", "node")); s, node = f.start
    p = f.call("dptr", s, node); count = f.load(s, p, 8)
    f.branch(f.op("compare.eq", count, f.const(0)), "yes", [], "nonempty", [s, node])
    s, node = f.block("nonempty", args("s", "node"))
    f.ret(f.call("u1555_rankn_typed_view_vjp_base_contiguous", s, node))
    result(f, "yes", 1); add(f)

    f = Function("leaf_valid", args("s", "node")); s, node = f.start
    structure = f.own("leaf_structure", s, node)
    f.branch(f.op("compare.eq", structure, f.const(1)), "binding", [s, node], "no", [])
    s, node = f.block("binding", args("s", "node"))
    valid = f.own("binding_valid", s, node)
    f.branch(f.op("compare.eq", valid, f.const(1)), "layout", [s, node], "no", [])
    s, node = f.block("layout", args("s", "node"))
    p = f.call("dptr", s, node); count = f.load(s, p, 8)
    layout = f.own("contiguous", s, node)
    accepted = f.op("bool.and", f.op("compare.le", count, f.const(256)),
                    f.op("compare.eq", layout, f.const(1)))
    f.ret(f.choose(accepted, f.const(1), f.const(0)))
    result(f, "no", 0); add(f)

    f = Function("node_valid", args("s", "node")); s, node = f.start
    leaf = f.own("leaf_valid", s, node)
    f.branch(f.op("compare.eq", leaf, f.const(1)), "yes", [], "view", [s, node])
    s, node = f.block("view", args("s", "node"))
    view = f.own("view_valid", s, node)
    f.branch(f.op("compare.eq", view, f.const(1)), "view_count", [s, node], "gradient", [s, node])
    s, node = f.block("view_count", args("s", "node"))
    p = f.call("dptr", s, node); count = f.load(s, p, 8)
    f.ret(f.choose(f.op("compare.le", count, f.const(4096)), f.const(1), f.const(0)))
    s, node = f.block("gradient", args("s", "node"))
    f.ret(f.own("gradient_valid", s, node, f.const(0)))
    result(f, "yes", 1); add(f)

    f = Function("lookup", args("s", "handle")); s, handle = f.start
    node = f.call("rankn_previous_public_node", s, handle)
    f.branch(f.op("compare.ne", node, f.const(0)), "check", [s, node], "zero", [])
    s, node = f.block("check", args("s", "node"))
    valid = f.own("node_valid", s, node)
    f.branch(f.op("compare.eq", valid, f.const(1)), "done", [node], "bad", [s])
    node, = f.block("done", args("node")); f.ret(node)
    result(f, "zero", 0); error(f); add(f)

    # The complete sum implementation is specialized to an explicit scratch
    # context. Its original arithmetic, reduction order and routes are unchanged.
    sum_calls = {"dptr": PREFIX + "context_pointer",
        "to_sum_value2": PREFIX + "seed_word",
        "to_sum_axis_step": PREFIX + "sum_axis_step",
        "to_sum_stage_stride": PREFIX + "sum_stage_stride",
        "to_sum_route": PREFIX + "sum_route",
        "to_sum_lane1": PREFIX + "sum_lane",
        "to_sum_row1": PREFIX + "sum_row"}
    for name, suffix in (("to_sum_axis_step", "sum_axis_step"),
        ("to_sum_stage_stride", "sum_stage_stride"), ("to_sum_route", "sum_route"),
        ("to_sum_lane1", "sum_lane"), ("to_sum_row1", "sum_row"),
        ("to_sum_value1", "sum_value")):
        body = originals[name]
        clone(name, suffix, {key: value for key, value in sum_calls.items()
                            if '"function":"' + key + '"' in body})
    f = Function("context_pointer", args("s", "context")); s, context = f.start
    f.ret(context); add(f)
    f = Function("seed_word", args("s", "context", "index")); s, context, index = f.start
    data = f.load(s, context, 160)
    f.ret(f.call("get4", s, f.op("int.add.wrap", data, f.op("int.mul.wrap", index, f.const(4)))))
    add(f)

    # Additional math, allocation, graph and command functions follow below.
    emit_math(add, clone, originals)
    emit_graph(add, clone, originals)
    emit_command(add, clone, originals)

    functions = "".join(emitted)
    names = re.findall(r"^fn ([A-Za-z_][A-Za-z0-9_]*)\(", functions, re.M)
    need(len(names) == len(set(names)) and all(name.startswith(PREFIX) for name in names),
         "all emitted functions are unique successor functions")
    available = set(originals) | set(names) | {PREFIX + "previous_" + name for name in WRAPPED}
    calls = set(re.findall(r'"function":"([^"]+)"', functions))
    need(calls <= available, ("all HIA dependencies resolve", sorted(calls - available)))
    for proof in inverse:
        body = next(m[0] for m in re.finditer(r"^fn ([A-Za-z_][A-Za-z0-9_]*)\([^\n]*\n[\s\S]*?^end\n", functions, re.M)
                    if m[1] == proof["emitted_name"])
        restored = body
        for edit in reversed(proof["edits"]):
            need(restored.count(edit["after"]) == edit["occurrences"], "final complete clone inverse")
            restored = restored.replace(edit["after"], edit["before"])
        need(restored == originals[proof["original_name"]], "final original function byte equality")
    return functions, dict(status="PASS_COMPLETE_F32_STRIDED_AD_SOURCE_EMISSION_ONLY",
        parent=identity(raw), parent_functions=PARENT_FUNCTIONS, opcode=60015,
        opcode_unused_in_complete_parent=True, functions=len(names), source=identity(functions),
        complete_clone_inverses=inverse,
        dependencies={name: identity(originals[name]) for name in sorted(calls & set(originals))},
        native_compiled=False, native_executed=False, actual_torch_compared=False)


def emit_math(add, clone, originals):
    f = Function("finite", args("s", "node")); s, node = f.start
    p = f.call("dptr", s, node); count = f.load(s, p, 8); data = f.load(s, p, 16)
    f.jump("loop", [s, count, data, f.const(0)])
    s, count, data, index = f.block("loop", args("s", "count", "data", "index"))
    f.branch(f.op("compare.lt", index, count), "word", [s, count, data, index], "yes", [])
    s, count, data, index = f.block("word", args("s", "count", "data", "index"))
    word = f.call("get4", s, f.op("int.add.wrap", data, f.op("int.mul.wrap", index, f.const(4))))
    exponent = f.op("bit.and", word, f.const(0x7f800000))
    f.branch(f.op("compare.ne", exponent, f.const(0x7f800000)), "loop",
             [s, count, data, f.op("int.add.wrap", index, f.const(1))], "no", [])
    result(f, "yes", 1); result(f, "no", 0); add(f)

    f = Function("span", args("s", "node")); s, node = f.start
    p = f.call("dptr", s, node); rank = f.load(s, p)
    shape = f.call("rankn_shape_base", s, node); strides = f.call("rankn_stride_base", s, node)
    offset = f.op("int.div.checked", f.load(s, p, 232), f.const(4))
    f.jump("loop", [s, shape, strides, rank, f.const(0), f.op("int.add.wrap", offset, f.const(1))])
    s, shape, strides, rank, axis, end = f.block("loop", args("s", "shape", "strides", "rank", "axis", "end"))
    f.branch(f.op("compare.lt", axis, rank), "axis", [s, shape, strides, rank, axis, end], "done", [end])
    s, shape, strides, rank, axis, end = f.block("axis", args("s", "shape", "strides", "rank", "axis", "end"))
    delta = f.op("int.mul.wrap", axis, f.const(8))
    size = f.call("getw", s, f.op("int.add.wrap", shape, delta))
    stride = f.call("getw", s, f.op("int.add.wrap", strides, delta))
    extent = f.op("int.sub.wrap", size, f.const(1))
    f.jump("loop", [s, shape, strides, rank, f.op("int.add.wrap", axis, f.const(1)),
                    f.op("int.add.wrap", end, f.op("int.mul.wrap", extent, stride))])
    end, = f.block("done", args("end")); f.ret(end); add(f)

    f = Function("allocate_gradient", args("s", "leaf", "view")); s, leaf, view = f.start
    lp = f.call("dptr", s, leaf); vp = f.call("dptr", s, view)
    rank = f.load(s, lp); count = f.load(s, lp, 8); view_count = f.load(s, vp, 8)
    empty = f.op("bool.or", f.op("compare.eq", count, f.const(0)), f.op("compare.eq", view_count, f.const(0)))
    f.branch(empty, "empty", [s, leaf, rank, count], "span", [s, leaf, view, rank, count, lp, vp])
    s, leaf, rank, count = f.block("empty", args("s", "leaf", "rank", "count"))
    f.jump("geometry", [s, leaf, rank, count, count, f.const(0), f.const(1)])
    s, leaf, view, rank, count, lp, vp = f.block("span", args("s", "leaf", "view", "rank", "count", "lp", "vp"))
    left = f.op("int.div.checked", f.load(s, lp, 232), f.const(4))
    right = f.op("int.div.checked", f.load(s, vp, 232), f.const(4))
    shared = f.choose(f.op("compare.lt", left, right), left, right)
    leaf_end = f.own("span", s, leaf); view_end = f.own("span", s, view)
    end = f.choose(f.op("compare.gt", leaf_end, view_end), leaf_end, view_end)
    f.jump("geometry", [s, leaf, rank, count, f.op("int.sub.wrap", end, shared),
                        f.op("int.sub.wrap", left, shared), f.const(0)])
    s, leaf, rank, count, storage, offset, empty = f.block("geometry", args("s", "leaf", "rank", "count", "storage", "offset", "empty"))
    geometry = f.call("alloc", s, f.op("int.add.wrap", f.const(64), f.op("int.mul.wrap", rank, f.const(16))))
    f.branch(f.op("compare.ne", geometry, f.const(0)), "prepare", [s, leaf, rank, count, storage, offset, empty, geometry], "zero", [])
    s, leaf, rank, count, storage, offset, empty, geometry = f.block("prepare", args("s", "leaf", "rank", "count", "storage", "offset", "empty", "geometry"))
    hold = f.call("getw", s, f.const(80)); shape = f.at(geometry, 64)
    dimension_bytes = f.op("int.mul.wrap", rank, f.const(8))
    strides = f.op("int.add.wrap", shape, dimension_bytes)
    source_shape = f.call("rankn_shape_base", s, leaf)
    f.call("rankn_copy_same_buffer_bytes", s, source_shape, shape, dimension_bytes)
    f.branch(f.op("compare.eq", empty, f.const(1)), "canonical", [s, rank, count, storage, offset, geometry, hold, shape, strides],
             "preserve", [s, leaf, rank, count, storage, offset, geometry, hold, strides, dimension_bytes])
    s, rank, count, storage, offset, geometry, hold, shape, strides = f.block("canonical", args("s", "rank", "count", "storage", "offset", "geometry", "hold", "shape", "strides"))
    f.call("rankn_i64_binary_strides", s, rank, shape, strides)
    f.jump("make", [s, rank, count, storage, offset, geometry, hold])
    s, leaf, rank, count, storage, offset, geometry, hold, strides, dimension_bytes = f.block("preserve", args("s", "leaf", "rank", "count", "storage", "offset", "geometry", "hold", "strides", "dimension_bytes"))
    source_strides = f.call("rankn_stride_base", s, leaf)
    f.call("rankn_copy_same_buffer_bytes", s, source_strides, strides, dimension_bytes)
    f.jump("make", [s, rank, count, storage, offset, geometry, hold])
    s, rank, count, storage, offset, geometry, hold = f.block("make", args("s", "rank", "count", "storage", "offset", "geometry", "hold"))
    f.ret(f.call("rankn_make_descriptor", s, f.const(0), rank, count, storage, offset, geometry, hold, f.const(0)))
    result(f, "zero", 0); add(f)

    emit_reductions(add)
    emit_scatter(add)


def emit_reductions(add):
    f = Function("reduce_axis", args("s", "context", "source", "output", "extent", "inner", "count"))
    s, context, source, output, extent, inner, count = f.start
    width = f.op("int.mul.wrap", extent, inner); outer = f.op("int.div.checked", count, width)
    for field, value in ((0, f.const(3)), (96, outer), (104, extent), (112, inner),
                         (128, width), (136, f.const(0)), (144, f.const(1)), (160, source),
                         (496, width), (504, inner), (512, f.const(1))):
        f.put(s, context, field, value)
    reduced = f.op("int.div.checked", count, extent)
    f.jump("loop", [s, context, output, extent, inner, reduced, f.const(0)])
    s, context, output, extent, inner, count, index = f.block("loop", args("s", "context", "output", "extent", "inner", "count", "index"))
    f.branch(f.op("compare.lt", index, count), "element", [s, context, output, extent, inner, count, index], "yes", [])
    s, context, output, extent, inner, count, index = f.block("element", args("s", "context", "output", "extent", "inner", "count", "index"))
    row = f.op("int.div.checked", index, inner); column = f.op("int.rem.checked", index, inner)
    original = f.op("int.add.wrap", f.op("int.mul.wrap", f.op("int.mul.wrap", row, extent), inner), column)
    word = f.own("sum_value", s, context, original)
    f.call("put4", s, f.op("int.add.wrap", output, f.op("int.mul.wrap", index, f.const(4))), word)
    f.jump("loop", [s, context, output, extent, inner, count, f.op("int.add.wrap", index, f.const(1))])
    result(f, "yes", 1); add(f)

    f = Function("reduce", args("s", "view", "seed", "scratch")); s, view, seed, scratch = f.start
    vp = f.call("dptr", s, view); sp = f.call("dptr", s, seed)
    rank = f.load(s, vp); count = f.load(s, vp, 8); data = f.load(s, sp, 16)
    shape = f.at(scratch, 544); dimensions = f.op("int.mul.wrap", rank, f.const(8))
    f.call("rankn_copy_same_buffer_bytes", s, f.call("rankn_shape_base", s, view), shape, dimensions)
    strides = f.call("rankn_stride_base", s, view)
    first = f.op("int.add.wrap", shape, dimensions)
    second = f.op("int.add.wrap", first, f.op("int.mul.wrap", count, f.const(4)))
    f.jump("axes", [s, scratch, shape, strides, rank, rank, count, data, first, second])
    s, scratch, shape, strides, rank, axis, count, data, first, second = f.block("axes", args("s", "scratch", "shape", "strides", "rank", "axis", "count", "data", "first", "second"))
    f.branch(f.op("compare.gt", axis, f.const(0)), "axis", [s, scratch, shape, strides, rank, axis, count, data, first, second], "done", [s, scratch, count, data])
    s, scratch, shape, strides, rank, axis, count, data, first, second = f.block("axis", args("s", "scratch", "shape", "strides", "rank", "axis", "count", "data", "first", "second"))
    current = f.op("int.sub.wrap", axis, f.const(1)); delta = f.op("int.mul.wrap", current, f.const(8))
    extent = f.call("getw", s, f.op("int.add.wrap", shape, delta))
    stride = f.call("getw", s, f.op("int.add.wrap", strides, delta))
    expanded = f.op("bool.and", f.op("compare.gt", extent, f.const(1)), f.op("compare.eq", stride, f.const(0)))
    f.branch(expanded, "tail", [s, scratch, shape, strides, rank, current, count, data, first, second, extent, axis, f.const(1)],
             "axes", [s, scratch, shape, strides, rank, current, count, data, first, second])
    s, scratch, shape, strides, rank, axis, count, data, first, second, extent, tail, inner = f.block("tail", args("s", "scratch", "shape", "strides", "rank", "axis", "count", "data", "first", "second", "extent", "tail", "inner"))
    f.branch(f.op("compare.lt", tail, rank), "multiply", [s, scratch, shape, strides, rank, axis, count, data, first, second, extent, tail, inner],
             "reduce", [s, scratch, shape, strides, rank, axis, count, data, first, second, extent, inner])
    s, scratch, shape, strides, rank, axis, count, data, first, second, extent, tail, inner = f.block("multiply", args("s", "scratch", "shape", "strides", "rank", "axis", "count", "data", "first", "second", "extent", "tail", "inner"))
    size = f.call("getw", s, f.op("int.add.wrap", shape, f.op("int.mul.wrap", tail, f.const(8))))
    f.jump("tail", [s, scratch, shape, strides, rank, axis, count, data, first, second, extent,
                    f.op("int.add.wrap", tail, f.const(1)), f.op("int.mul.wrap", inner, size)])
    s, scratch, shape, strides, rank, axis, count, data, first, second, extent, inner = f.block("reduce", args("s", "scratch", "shape", "strides", "rank", "axis", "count", "data", "first", "second", "extent", "inner"))
    output = f.choose(f.op("compare.eq", data, first), second, first)
    f.own("reduce_axis", s, scratch, data, output, extent, inner, count)
    f.call("putw", s, f.op("int.add.wrap", shape, f.op("int.mul.wrap", axis, f.const(8))), f.const(1))
    f.jump("axes", [s, scratch, shape, strides, rank, axis, f.op("int.div.checked", count, extent), output, first, second])
    s, scratch, count, data = f.block("done", args("s", "scratch", "count", "data"))
    f.put(s, scratch, 520, data); f.put(s, scratch, 528, count)
    f.ret(f.const(1)); add(f)


def emit_scatter(add):
    f = Function("offset", args("s", "shape", "strides", "rank", "index")); s, shape, strides, rank, index = f.start
    f.jump("loop", [s, shape, strides, rank, index, f.const(0)])
    s, shape, strides, rank, index, offset = f.block("loop", args("s", "shape", "strides", "rank", "index", "offset"))
    f.branch(f.op("compare.gt", rank, f.const(0)), "axis", [s, shape, strides, rank, index, offset], "done", [offset])
    s, shape, strides, rank, index, offset = f.block("axis", args("s", "shape", "strides", "rank", "index", "offset"))
    axis = f.op("int.sub.wrap", rank, f.const(1)); delta = f.op("int.mul.wrap", axis, f.const(8))
    extent = f.call("getw", s, f.op("int.add.wrap", shape, delta))
    stride = f.call("getw", s, f.op("int.add.wrap", strides, delta))
    coordinate = f.op("int.rem.checked", index, extent)
    f.jump("loop", [s, shape, strides, axis, f.op("int.div.checked", index, extent),
                    f.op("int.add.wrap", offset, f.op("int.mul.wrap", coordinate, stride))])
    offset, = f.block("done", args("offset")); f.ret(offset); add(f)

    f = Function("maybe_overlap", args("s", "shape", "strides", "rank")); s, shape, strides, rank = f.start
    f.jump("axes", [s, shape, strides, rank, f.const(0)])
    s, shape, strides, rank, axis = f.block("axes", args("s", "shape", "strides", "rank", "axis"))
    f.branch(f.op("compare.lt", axis, rank), "axis", [s, shape, strides, rank, axis], "no", [])
    s, shape, strides, rank, axis = f.block("axis", args("s", "shape", "strides", "rank", "axis"))
    delta = f.op("int.mul.wrap", axis, f.const(8))
    extent = f.call("getw", s, f.op("int.add.wrap", shape, delta))
    stride = f.call("getw", s, f.op("int.add.wrap", strides, delta))
    f.branch(f.op("compare.gt", extent, f.const(1)), "scan", [s, shape, strides, rank, axis, stride, f.const(0), f.const(0)],
             "axes", [s, shape, strides, rank, f.op("int.add.wrap", axis, f.const(1))])
    s, shape, strides, rank, axis, stride, other, span = f.block("scan", args("s", "shape", "strides", "rank", "axis", "stride", "other", "span"))
    f.branch(f.op("compare.lt", other, rank), "other", [s, shape, strides, rank, axis, stride, other, span],
             "decide", [s, shape, strides, rank, axis, stride, span])
    s, shape, strides, rank, axis, stride, other, span = f.block("other", args("s", "shape", "strides", "rank", "axis", "stride", "other", "span"))
    delta = f.op("int.mul.wrap", other, f.const(8))
    size = f.call("getw", s, f.op("int.add.wrap", shape, delta))
    step = f.call("getw", s, f.op("int.add.wrap", strides, delta))
    earlier = f.op("bool.or", f.op("compare.lt", step, stride),
                   f.op("bool.and", f.op("compare.eq", step, stride), f.op("compare.lt", other, axis)))
    include = f.op("bool.and", f.op("compare.gt", size, f.const(1)), earlier)
    addition = f.op("int.mul.wrap", f.op("int.sub.wrap", size, f.const(1)), step)
    next_span = f.choose(include, f.op("int.add.wrap", span, addition), span)
    f.jump("scan", [s, shape, strides, rank, axis, stride, f.op("int.add.wrap", other, f.const(1)), next_span])
    s, shape, strides, rank, axis, stride, span = f.block("decide", args("s", "shape", "strides", "rank", "axis", "stride", "span"))
    f.branch(f.op("compare.le", stride, span), "yes", [], "axes", [s, shape, strides, rank, f.op("int.add.wrap", axis, f.const(1))])
    result(f, "yes", 1); result(f, "no", 0); add(f)

    f = Function("scatter", args("s", "view", "gradient", "scratch")); s, view, gradient, scratch = f.start
    vp = f.call("dptr", s, view); gp = f.call("dptr", s, gradient)
    leaf = f.load(s, vp, 48); lp = f.call("dptr", s, leaf)
    shared = f.op("int.sub.wrap", f.load(s, lp, 232), f.load(s, gp, 232))
    relative = f.op("int.sub.wrap", f.load(s, vp, 232), shared)
    storage = f.op("int.sub.wrap", f.load(s, gp, 16), f.load(s, gp, 232))
    destination = f.op("int.add.wrap", storage, relative)
    rank = f.load(s, vp); shape = f.at(scratch, 544); strides = f.call("rankn_stride_base", s, view)
    data = f.load(s, scratch, 520); count = f.load(s, scratch, 528)
    overlap = f.own("maybe_overlap", s, shape, strides, rank)
    f.jump("loop", [s, rank, shape, strides, destination, data, count, overlap, f.const(0)])
    s, rank, shape, strides, destination, data, count, overlap, index = f.block("loop", args("s", "rank", "shape", "strides", "destination", "data", "count", "overlap", "index"))
    f.branch(f.op("compare.lt", index, count), "element", [s, rank, shape, strides, destination, data, count, overlap, index], "yes", [])
    s, rank, shape, strides, destination, data, count, overlap, index = f.block("element", args("s", "rank", "shape", "strides", "destination", "data", "count", "overlap", "index"))
    offset = f.own("offset", s, shape, strides, rank, index)
    target = f.op("int.add.wrap", destination, f.op("int.mul.wrap", offset, f.const(4)))
    value = f.call("get4", s, f.op("int.add.wrap", data, f.op("int.mul.wrap", index, f.const(4))))
    f.branch(f.op("compare.eq", overlap, f.const(1)), "add", [s, rank, shape, strides, destination, data, count, overlap, index, target, value],
             "store", [s, rank, shape, strides, destination, data, count, overlap, index, target, value])
    s, rank, shape, strides, destination, data, count, overlap, index, target, value = f.block("add", args("s", "rank", "shape", "strides", "destination", "data", "count", "overlap", "index", "target", "value"))
    old = f.call("get4", s, target); value = f.call("to_sum_first_add", old, value)
    f.jump("store", [s, rank, shape, strides, destination, data, count, overlap, index, target, value])
    s, rank, shape, strides, destination, data, count, overlap, index, target, value = f.block("store", args("s", "rank", "shape", "strides", "destination", "data", "count", "overlap", "index", "target", "value"))
    f.call("put4", s, target, value)
    f.jump("loop", [s, rank, shape, strides, destination, data, count, overlap, f.op("int.add.wrap", index, f.const(1))])
    result(f, "yes", 1); add(f)
    emit_contribution(add)


def emit_contribution(add):
    f = Function("contribution", args("s", "view", "seed")); s, view, seed = f.start
    vp = f.call("dptr", s, view); leaf = f.load(s, vp, 48)
    lp = f.call("dptr", s, leaf); count = f.load(s, vp, 8); leaf_count = f.load(s, lp, 8)
    gradient = f.own("allocate_gradient", s, leaf, view)
    f.branch(f.op("compare.ne", gradient, f.const(0)), "classify", [s, view, seed, vp, count, leaf_count, gradient], "zero", [])
    s, view, seed, vp, count, leaf_count, gradient = f.block("classify", args("s", "view", "seed", "vp", "count", "leaf_count", "gradient"))
    empty = f.op("bool.or", f.op("compare.eq", count, f.const(0)), f.op("compare.eq", leaf_count, f.const(0)))
    f.branch(empty, "version", [s, gradient], "scratch", [s, view, seed, vp, count, gradient])
    s, view, seed, vp, count, gradient = f.block("scratch", args("s", "view", "seed", "vp", "count", "gradient"))
    rank = f.load(s, vp)
    size = f.op("int.add.wrap", f.const(544), f.op("int.add.wrap", f.op("int.mul.wrap", rank, f.const(8)), f.op("int.mul.wrap", count, f.const(8))))
    scratch = f.call("alloc", s, size)
    f.branch(f.op("compare.ne", scratch, f.const(0)), "reduce", [s, view, seed, gradient, scratch], "zero", [])
    s, view, seed, gradient, scratch = f.block("reduce", args("s", "view", "seed", "gradient", "scratch"))
    hold = f.call("getw", s, f.const(80))
    reduced = f.own("reduce", s, view, seed, scratch)
    f.branch(f.op("compare.eq", reduced, f.const(1)), "scatter", [s, view, gradient, scratch, hold], "zero", [])
    s, view, gradient, scratch, hold = f.block("scatter", args("s", "view", "gradient", "scratch", "hold"))
    copied = f.own("scatter", s, view, gradient, scratch)
    released = f.call("hold_release", s, hold)
    clean = f.op("bool.and", f.op("compare.eq", copied, f.const(1)), f.op("compare.eq", released, f.const(1)))
    f.branch(clean, "version", [s, gradient], "zero", [])
    s, gradient = f.block("version", args("s", "gradient"))
    bumped = f.call("bump_version", s, gradient)
    f.branch(f.op("compare.eq", bumped, f.const(1)), "done", [gradient], "zero", [])
    gradient, = f.block("done", args("gradient")); f.ret(gradient)
    result(f, "zero", 0); add(f)

    f = Function("add_gradient", args("s", "left", "right", "output", "action"))
    s, left, right, output, action = f.start
    valid = f.op("bool.and", f.op("compare.eq", left, output), f.op("compare.eq", action, f.const(1)))
    f.branch(valid, "begin", [s, left, right], "bad", [s])
    s, left, right = f.block("begin", args("s", "left", "right"))
    p = f.call("dptr", s, left); count = f.load(s, p, 8)
    f.jump("loop", [s, left, right, count, f.const(0)])
    s, left, right, count, index = f.block("loop", args("s", "left", "right", "count", "index"))
    f.branch(f.op("compare.lt", index, count), "element", [s, left, right, count, index], "yes", [])
    s, left, right, count, index = f.block("element", args("s", "left", "right", "count", "index"))
    target = f.call("u1524_rankn_fill_address", s, left, index)
    source = f.call("u1524_rankn_fill_address", s, right, index)
    a = f.call("get4", s, target); b = f.call("get4", s, source)
    value = f.call("scalar_add_preserving_bits", a, b)
    f.call("put4", s, target, value)
    f.jump("loop", [s, left, right, count, f.op("int.add.wrap", index, f.const(1))])
    result(f, "yes", 1); error(f, status=9); add(f)


def emit_graph(add, clone, originals):
    clone("typed_autograd217_accumulate", "accumulate", {
        "u1542_rankn_adview_base_valid": PREFIX + "leaf_valid",
        "typed_autograd217_gradient_valid": PREFIX + "gradient_valid",
        "typed_autograd217_binding_valid": PREFIX + "binding_valid",
        "typed_autograd217_shape_equal": PREFIX + "shape_equal",
        "rankn_half_arithmetic_fill": PREFIX + "add_gradient"})
    clone("typed_autograd217_public_valid", "public_valid", {
        "typed_autograd217_gradient_valid": PREFIX + "gradient_valid"})
    clone("typed_autograd217_retained_publish", "retained_publish", {
        "typed_autograd217_public_valid": PREFIX + "public_valid"})
    clone("typed_autograd217_publish", "publish", {
        "typed_autograd217_public_valid": PREFIX + "public_valid",
        "typed_autograd217_retained_publish": PREFIX + "retained_publish"})
    clone("typed_autograd217_grad_get", "grad_get", {
        "u1542_rankn_adview_base_valid": PREFIX + "leaf_valid",
        "typed_autograd217_publish": PREFIX + "publish"})
    clone("u1542_rankn_adview_drop_tensor", "drop", {
        "u1542_rankn_adview_lookup": PREFIX + "lookup"})

    # Old validators retain first refusal/acceptance behavior. The extension is
    # reached only for these fully validated direct-leaf F32 graph descriptors.
    f = Function("private_tensor", args("s", "node", "generation")); s, node, generation = f.start
    prior = f.own("previous_private_tensor", s, node, generation)
    f.branch(f.op("compare.ne", prior, f.const(0)), "accepted", [prior], "extension", [s, node, generation])
    s, node, generation = f.block("extension", args("s", "node", "generation"))
    valid = f.own("node_valid", s, node)
    f.branch(f.op("compare.eq", valid, f.const(1)), "private", [s, node, generation], "zero", [])
    s, node, generation = f.block("private", args("s", "node", "generation"))
    f.ret(f.call("rankn_previous_private_tensor", s, node, generation))
    pointer, = f.block("accepted", args("pointer")); f.ret(pointer)
    result(f, "zero", 0); add(f)

    f = Function("rankn_descriptor_valid", args("s", "node")); s, node = f.start
    prior = f.own("previous_rankn_descriptor_valid", s, node)
    f.branch(f.op("compare.eq", prior, f.const(1)), "yes", [], "extension", [s, node])
    s, node = f.block("extension", args("s", "node")); f.ret(f.own("node_valid", s, node))
    result(f, "yes", 1); add(f)

    f = Function("rankn_adview_common_private_base", args("s", "node", "generation")); s, node, generation = f.start
    prior = f.own("previous_rankn_adview_common_private_base", s, node, generation)
    f.branch(f.op("compare.ne", prior, f.const(0)), "accepted", [prior], "extension", [s, node, generation])
    s, node, generation = f.block("extension", args("s", "node", "generation"))
    valid = f.own("leaf_valid", s, node)
    f.branch(f.op("compare.eq", valid, f.const(1)), "private", [s, node, generation], "zero", [])
    s, node, generation = f.block("private", args("s", "node", "generation"))
    f.ret(f.call("rankn_previous_private_tensor", s, node, generation))
    pointer, = f.block("accepted", args("pointer")); f.ret(pointer)
    result(f, "zero", 0); add(f)

    emit_forward(add)
    emit_backward(add)


def emit_forward(add):
    f = Function("make", args("r", "s", "leaf", "geometry", "bytes")); r, s, leaf, geometry, size = f.start
    valid = f.own("leaf_valid", s, leaf)
    f.branch(f.op("compare.eq", valid, f.const(1)), "length", [r, s, leaf, geometry, size], "unsupported", [s])
    r, s, leaf, geometry, size = f.block("length", args("r", "s", "leaf", "geometry", "bytes"))
    f.branch(f.op("compare.ge", size, f.const(32)), "header", [r, s, leaf, geometry, size], "unsupported", [s])
    r, s, leaf, geometry, size = f.block("header", args("r", "s", "leaf", "geometry", "bytes"))
    dtype = f.call("getr", r, geometry); rank = f.call("getr", r, f.at(geometry, 8))
    valid = f.op("bool.and", f.op("compare.eq", dtype, f.const(0)),
        f.op("bool.and", f.op("compare.ge", rank, f.const(5)), f.op("compare.le", rank, f.const(64))))
    expected = f.op("int.add.wrap", f.const(32), f.op("int.mul.wrap", rank, f.const(16)))
    valid = f.op("bool.and", valid, f.op("compare.eq", size, expected))
    f.branch(valid, "geometry", [r, s, leaf, geometry, size, rank], "unsupported", [s])
    r, s, leaf, geometry, size, rank = f.block("geometry", args("r", "s", "leaf", "geometry", "bytes", "rank"))
    offset = f.call("getr", r, f.at(geometry, 16)); storage = f.call("getr", r, f.at(geometry, 24))
    shape = f.at(geometry, 32); strides = f.op("int.add.wrap", shape, f.op("int.mul.wrap", rank, f.const(8)))
    count = f.call("rankn_wire_geometry_count", r, rank, shape, strides, storage, offset)
    valid = f.op("bool.and", f.op("compare.gt", count, f.const(0)), f.op("compare.le", count, f.const(4097)))
    f.branch(valid, "alias", [r, s, leaf, geometry, size], "shape_error", [s])
    r, s, leaf, geometry, size = f.block("alias", args("r", "s", "leaf", "geometry", "bytes"))
    node = f.own("alias_from_wire", r, s, geometry, size, f.const(0), f.const(0), leaf)
    f.branch(f.op("compare.ne", node, f.const(0)), "retain", [s, leaf, node], "zero", [])
    s, leaf, node = f.block("retain", args("s", "leaf", "node"))
    retained = f.call("to_view_root_retain", s, node, leaf)
    f.branch(f.op("compare.eq", retained, f.const(1)), "record", [s, leaf, node], "zero", [])
    s, leaf, node = f.block("record", args("s", "leaf", "node"))
    p = f.call("dptr", s, node); f.put(s, p, 32, f.const(1))
    recorded = f.call("record", s, node, f.const(44), leaf, f.const(0))
    f.branch(f.op("compare.ne", recorded, f.const(0)), "validate", [s, node], "zero", [])
    s, node = f.block("validate", args("s", "node"))
    valid = f.own("view_valid", s, node)
    f.branch(f.op("compare.eq", valid, f.const(1)), "done", [node], "corrupt", [s])
    node, = f.block("done", args("node")); f.ret(node)
    result(f, "zero", 0); error(f, "unsupported", 7); error(f, "shape_error", 2); error(f, "corrupt", 9); add(f)


def emit_backward(add):
    f = Function("backward", args("s", "view", "seed", "retain")); s, view, seed, retain = f.start
    valid = f.own("view_valid", s, view)
    retained = f.op("compare.le", retain, f.const(1))
    f.branch(f.op("bool.and", f.op("compare.eq", valid, f.const(1)), retained),
             "seed", [s, view, seed], "unsupported", [s])
    s, view, seed = f.block("seed", args("s", "view", "seed"))
    valid = f.own("gradient_valid", s, seed, f.const(0))
    shape = f.own("shape_equal", s, view, seed)
    f.branch(f.op("bool.and", f.op("compare.eq", valid, f.const(1)), f.op("compare.eq", shape, f.const(1))),
             "metadata", [s, view, seed], "shape_error", [s])
    s, view, seed = f.block("metadata", args("s", "view", "seed"))
    vp = f.call("dptr", s, view); sp = f.call("dptr", s, seed)
    count = f.load(s, vp, 8); seed_gradrefs = f.load(s, sp, 400)
    saved = f.load(s, vp, 656); actual = f.call("tversion", s, view)
    valid = f.op("bool.and", f.op("compare.le", count, f.const(4096)),
                 f.op("compare.eq", seed_gradrefs, f.const(0)))
    valid = f.op("bool.and", valid, f.op("compare.eq", saved, actual))
    f.branch(valid, "finite", [s, view, seed, vp], "unsupported", [s])
    s, view, seed, vp = f.block("finite", args("s", "view", "seed", "vp"))
    valid = f.own("finite", s, seed)
    f.branch(f.op("compare.eq", valid, f.const(1)), "contribution", [s, view, seed, vp], "unsupported", [s])
    s, view, seed, vp = f.block("contribution", args("s", "view", "seed", "vp"))
    leaf = f.load(s, vp, 48); startnode = f.call("getw", s, f.const(8))
    contribution = f.own("contribution", s, view, seed)
    f.branch(f.op("compare.ne", contribution, f.const(0)), "accumulate", [s, leaf, contribution, startnode], "zero", [])
    s, leaf, contribution, startnode = f.block("accumulate", args("s", "leaf", "contribution", "startnode"))
    accumulated = f.own("accumulate", s, leaf, contribution)
    f.branch(f.op("compare.eq", accumulated, f.const(1)), "finish", [s, startnode], "zero", [])
    s, startnode = f.block("finish", args("s", "startnode"))
    f.ret(f.call("finish_command", s, startnode))
    result(f, "zero", 0); error(f, "unsupported", 7); error(f, "shape_error", 2); add(f)


def emit_command(add, clone, originals):
    clone("rankn_strided60014_emit_response", "response", changes=(
        ('{"value":60014}', '{"value":60015}'),))
    f = Function("dispatch", args("r", "o", "s", "rec", "at", "floor"))
    r, o, s, rec, at, floor = f.start
    opcode = f.call("getr", r, rec)
    f.branch(f.op("compare.eq", opcode, f.const(60015)), "selected", [r, o, s, rec, at, floor],
             "previous", [r, o, s, rec, at, floor])
    r, o, s, rec, at, floor = f.block("selected", args("r", "o", "s", "rec", "at", "floor"))
    f.ret(f.own("command", r, o, s, rec, at, floor))
    r, o, s, rec, at, floor = f.block("previous", args("r", "o", "s", "rec", "at", "floor"))
    f.ret(f.own("previous_command", r, o, s, rec, at, floor)); add(f)

    f = Function("command", args("r", "o", "s", "rec", "at", "floor"))
    r, o, s, rec, at, floor = f.start
    version = f.call("getr", r, f.at(rec, 8)); action = f.call("getr", r, f.at(rec, 16))
    reserved = f.op("bit.or", f.call("getr", r, f.at(rec, 48)), f.call("getr", r, f.at(rec, 56)))
    valid = f.op("bool.and", f.op("compare.eq", version, f.const(1)), f.op("compare.eq", reserved, f.const(0)))
    valid = f.op("bool.and", valid, f.op("bool.and", f.op("compare.ge", action, f.const(1)), f.op("compare.le", action, f.const(7))))
    f.branch(valid, "arguments", [r, o, s, rec, at, floor, action], "format", [s, o, at])
    r, o, s, rec, at, floor, action = f.block("arguments", args("r", "o", "s", "rec", "at", "floor", "action"))
    handle = f.call("getr", r, f.at(rec, 24)); arg4 = f.call("getr", r, f.at(rec, 32)); arg5 = f.call("getr", r, f.at(rec, 40))
    f.branch(f.op("compare.eq", action, f.const(1)), "range", [r, o, s, at, floor, handle, arg4, arg5],
             "other_arguments", [o, s, at, action, handle, arg4, arg5])
    r, o, s, at, floor, handle, geometry, size = f.block("range", args("r", "o", "s", "at", "floor", "handle", "geometry", "bytes"))
    valid = f.call("rankn_wire_range", r, geometry, size, floor)
    f.branch(f.op("compare.eq", valid, f.const(1)), "create_lookup", [r, o, s, at, handle, geometry, size], "format", [s, o, at])
    r, o, s, at, handle, geometry, size = f.block("create_lookup", args("r", "o", "s", "at", "handle", "geometry", "bytes"))
    source = f.own("lookup", s, handle)
    f.branch(f.op("compare.ne", source, f.const(0)), "create", [r, o, s, at, source, geometry, size], "failed", [s, o, at])
    r, o, s, at, source, geometry, size = f.block("create", args("r", "o", "s", "at", "source", "geometry", "bytes"))
    startnode = f.call("getw", s, f.const(8)); created = f.own("make", r, s, source, geometry, size)
    public = f.call("rankn_created_result", s, created, startnode)
    f.jump("response", [s, o, at, public, f.const(0)])
    o, s, at, action, handle, arg4, arg5 = f.block("other_arguments", args("o", "s", "at", "action", "handle", "arg4", "arg5"))
    backward = f.op("compare.eq", action, f.const(2))
    backward_valid = f.op("compare.le", arg5, f.const(1))
    unary_valid = f.op("compare.eq", f.op("bit.or", arg4, arg5), f.const(0))
    valid = f.op("bool.or", f.op("bool.and", backward, backward_valid),
                 f.op("bool.and", f.op("compare.ne", action, f.const(2)), unary_valid))
    f.branch(valid, "lookup", [o, s, at, action, handle, arg4, arg5], "format", [s, o, at])
    o, s, at, action, handle, arg4, arg5 = f.block("lookup", args("o", "s", "at", "action", "handle", "arg4", "arg5"))
    node = f.own("lookup", s, handle)
    f.branch(f.op("compare.ne", node, f.const(0)), "route", [o, s, at, action, handle, node, arg4, arg5], "failed", [s, o, at])
    o, s, at, action, handle, node, arg4, arg5 = f.block("route", args("o", "s", "at", "action", "handle", "node", "arg4", "arg5"))
    f.branch(f.op("compare.eq", action, f.const(2)), "seed_lookup", [o, s, at, node, arg4, arg5],
             "unary", [o, s, at, action, handle, node])
    o, s, at, node, handle, retain = f.block("seed_lookup", args("o", "s", "at", "node", "handle", "retain"))
    seed = f.call("rankn_previous_public_node", s, handle)
    f.branch(f.op("compare.ne", seed, f.const(0)), "backward", [o, s, at, node, seed, retain], "failed", [s, o, at])
    o, s, at, node, seed, retain = f.block("backward", args("o", "s", "at", "node", "seed", "retain"))
    done = f.own("backward", s, node, seed, retain)
    f.jump("response", [s, o, at, done, f.const(0)])
    emit_unary_command(f)
    add(f)


def emit_unary_command(f):
    o, s, at, action, handle, node = f.block("unary", args("o", "s", "at", "action", "handle", "node"))
    f.branch(f.op("compare.le", action, f.const(4)), "leaf", [o, s, at, action, node],
             "observation", [o, s, at, action, handle, node])
    o, s, at, action, node = f.block("leaf", args("o", "s", "at", "action", "node"))
    valid = f.own("leaf_valid", s, node)
    f.branch(f.op("compare.eq", valid, f.const(1)), "leaf_action", [o, s, at, action, node], "format", [s, o, at])
    o, s, at, action, node = f.block("leaf_action", args("o", "s", "at", "action", "node"))
    f.branch(f.op("compare.eq", action, f.const(3)), "grad_get", [o, s, at, node], "clear", [o, s, at, node])
    o, s, at, node = f.block("grad_get", args("o", "s", "at", "node"))
    gradient = f.own("grad_get", s, node)
    f.jump("response", [s, o, at, gradient, f.const(0)])
    o, s, at, node = f.block("clear", args("o", "s", "at", "node"))
    cleared = f.call("tb220_clear_grad", s, node)
    f.jump("response", [s, o, at, cleared, f.const(0)])
    o, s, at, action, handle, node = f.block("observation", args("o", "s", "at", "action", "handle", "node"))
    f.branch(f.op("compare.eq", action, f.const(5)), "query", [o, s, at, node], "last", [o, s, at, action, handle, node])
    o, s, at, node = f.block("query", args("o", "s", "at", "node"))
    length = f.call("rankn_adview_common_write_query", s, o, node, f.at(at, 32))
    f.jump("response", [s, o, at, f.const(0), length])
    o, s, at, action, handle, node = f.block("last", args("o", "s", "at", "action", "handle", "node"))
    f.branch(f.op("compare.eq", action, f.const(6)), "values", [o, s, at, node], "drop", [o, s, at, handle])
    o, s, at, node = f.block("values", args("o", "s", "at", "node"))
    length = f.call("rankn_read_values", s, o, node, f.at(at, 32))
    f.jump("response", [s, o, at, f.const(0), length])
    o, s, at, handle = f.block("drop", args("o", "s", "at", "handle"))
    dropped = f.own("drop", s, handle)
    f.jump("response", [s, o, at, dropped, f.const(0)])
    s, o, at = f.block("format", args("s", "o", "at"))
    f.call("terror", s, f.const(7)); f.jump("failed", [s, o, at])
    s, o, at = f.block("failed", args("s", "o", "at"))
    f.jump("response", [s, o, at, f.const(0), f.const(0)])
    s, o, at, result, length = f.block("response", args("s", "o", "at", "result", "length"))
    f.ret(f.own("response", s, o, at, result, length))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--parent", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    options = parser.parse_args()
    parent = options.parent.resolve(strict=True)
    source, proof = generate(parent.read_bytes())
    options.output.mkdir(parents=True, exist_ok=False)
    (options.output / "kernels.hepta").write_text(source)
    (options.output / "emission.json").write_text(json.dumps(proof, indent=2, sort_keys=True) + "\n")
    print(json.dumps({key: proof[key] for key in ("status", "functions", "source")}))


if __name__ == "__main__":
    main()
