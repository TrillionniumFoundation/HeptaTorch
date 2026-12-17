"""Emit native HIA algorithms for the fixed AVX2 minimum/maximum profile.

Tensor values are read, compared and written only by emitted native HIA.
The generator never evaluates an operation on host tensor data.
"""
import argparse
import json
from pathlib import Path


class Function:
    def __init__(self, name, fields):
        self.name, self.fields, self.next = name, fields, len(fields)
        self.header = [(f"v{i}", typ) for i, (_, typ) in enumerate(fields)]
        self.lines = [f"fn {name}(" + ",".join(f"{n}:{t}" for n, t in self.header)
                      + ") -> (u64) effects(read,write,trap) entry(start)"]
        self.labels = set()

    def block(self, label, fields=None):
        fields = self.fields if fields is None else fields
        if label in self.labels:
            raise ValueError("duplicate native block: " + label)
        self.labels.add(label)
        entries = self.header if label == "start" else [(self.fresh(), typ) for _, typ in fields]
        self.lines.append("block " + label + "(" + ",".join(f"{name}:{typ}" for name, typ in entries) + ")")
        return {field: value[0] for (field, _), value in zip(fields, entries)}

    def fresh(self):
        result = f"v{self.next}"
        self.next += 1
        return result

    def op(self, name, *args, typ="u64", **attrs):
        result = self.fresh()
        suffix = " " + json.dumps(attrs, separators=(",", ":")) if attrs else ""
        self.lines.append(f"  {result}:{typ} = {name}(" + ",".join(args) + ")" + suffix)
        return result

    def const(self, value):
        return self.op("const", value=value)

    def call(self, name, *args):
        return self.op("call", *args, function=name)

    def cmp(self, name, left, right):
        return self.op("compare." + name, left, right, typ="bool")

    def logic(self, name, left, right):
        return self.op("bool." + name, left, right, typ="bool")

    def choose(self, predicate, left, right):
        return self.op("select", predicate, left, right)

    def jump(self, label, *args):
        self.lines.append("  jump " + label + "(" + ",".join(args) + ")")

    def branch(self, predicate, left, right):
        def edge(value):
            return value[0] + "(" + ",".join(value[1]) + ")"
        self.lines.append("  branch " + predicate + " " + edge(left) + " " + edge(right))

    def ret(self, value):
        self.lines.append("  ret(" + value + ")")

    def finish(self):
        return "\n".join([*self.lines, "end", ""]).encode()


def fields(*names):
    return [(name, "mutbuf" if name in ("s", "o") else "readbuf" if name == "r" else "u64") for name in names]


def floating_value():
    f = Function("rankn_minmax_float_value", fields("left", "right", "action", "run", "position", "sign", "infinity", "quiet_nan", "mask", "chunk"))
    v = f.block("start")
    zero, one = f.const(0), f.const(1)
    safe_run = f.choose(f.cmp("eq", v["run"], zero), one, v["run"])
    phase = f.op("int.rem.checked", v["position"], safe_run)
    remainder = f.op("int.rem.checked", v["run"], v["chunk"])
    prefix = f.op("int.sub.wrap", v["run"], remainder)
    vector = f.cmp("lt", phase, prefix)
    absolute_mask = f.op("int.sub.wrap", v["sign"], one)
    left_abs = f.op("bit.and", v["left"], absolute_mask)
    right_abs = f.op("bit.and", v["right"], absolute_mask)
    nan = f.logic("or", f.cmp("gt", left_abs, v["infinity"]), f.cmp("gt", right_abs, v["infinity"]))
    both_zero = f.logic("and", f.cmp("eq", left_abs, zero), f.cmp("eq", right_abs, zero))
    left_negative = f.cmp("ne", f.op("bit.and", v["left"], v["sign"]), zero)
    right_negative = f.cmp("ne", f.op("bit.and", v["right"], v["sign"]), zero)
    left_key = f.choose(left_negative, f.op("bit.xor", v["left"], v["mask"]), f.op("bit.xor", v["left"], v["sign"]))
    right_key = f.choose(right_negative, f.op("bit.xor", v["right"], v["mask"]), f.op("bit.xor", v["right"], v["sign"]))
    minimum = f.cmp("eq", v["action"], one)
    smaller, greater = f.cmp("lt", left_key, right_key), f.cmp("gt", left_key, right_key)
    minimum_word = f.choose(smaller, v["left"], v["right"])
    maximum_word = f.choose(greater, v["left"], v["right"])
    selected = f.choose(minimum, minimum_word, maximum_word)
    zero_word = f.choose(vector, v["right"], v["left"])
    numeric = f.choose(both_zero, zero_word, selected)
    nan_word = f.choose(vector, v["mask"], v["quiet_nan"])
    f.ret(f.choose(nan, nan_word, numeric))
    return f.finish()


def value():
    spec = fields("left", "right", "dtype", "action", "run", "position")
    f = Function("rankn_minmax_value", spec)
    v = f.block("start")
    f.branch(f.cmp("eq", v["dtype"], f.const(1)), ("boolean", list(v.values())), ("integer_gate", list(v.values())))
    v = f.block("boolean", spec)
    zero, one = f.const(0), f.const(1)
    a, b = f.cmp("ne", v["left"], zero), f.cmp("ne", v["right"], zero)
    minimum = f.choose(f.logic("and", a, b), one, zero)
    maximum = f.choose(f.logic("or", a, b), one, zero)
    f.ret(f.choose(f.cmp("eq", v["action"], one), minimum, maximum))
    v = f.block("integer_gate", spec)
    f.branch(f.cmp("eq", v["dtype"], f.const(2)), ("integer", list(v.values())), ("single_gate", list(v.values())))
    v = f.block("integer", spec)
    sign, one = f.const(1 << 63), f.const(1)
    a, b = f.op("bit.xor", v["left"], sign), f.op("bit.xor", v["right"], sign)
    minimum = f.choose(f.cmp("lt", a, b), v["left"], v["right"])
    maximum = f.choose(f.cmp("gt", a, b), v["left"], v["right"])
    f.ret(f.choose(f.cmp("eq", v["action"], one), minimum, maximum))
    for label, dtype, following in [("single_gate", 0, "double_gate"), ("double_gate", 4, "half_gate"), ("half_gate", 5, "bfloat")]:
        v = f.block(label, spec)
        f.branch(f.cmp("eq", v["dtype"], f.const(dtype)), (label.removesuffix("_gate"), list(v.values())), (following, list(v.values())))
    for label, sign, infinity, quiet, mask, chunk in [
        ("single", 1 << 31, 0x7f800000, 0x7fc00000, 0xffffffff, 16),
        ("double", 1 << 63, 0x7ff0000000000000, 0x7ff8000000000000, 0xffffffffffffffff, 8),
        ("half", 1 << 15, 0x7c00, 0x7e00, 0xffff, 32),
        ("bfloat", 1 << 15, 0x7f80, 0x7fc0, 0xffff, 32),
    ]:
        v = f.block(label, spec)
        constants = [f.const(x) for x in (sign, infinity, quiet, mask, chunk)]
        f.ret(f.call("rankn_minmax_float_value", v["left"], v["right"], v["action"], v["run"], v["position"], *constants))
    return f.finish()


def common_dtype():
    f = Function("rankn_minmax_dtype", fields("s", "left", "right"))
    v = f.block("start")
    left = f.call("tensor_dtype", v["s"], v["left"])
    right = f.call("tensor_dtype", v["s"], v["right"])
    left_rank = f.call("getw", v["s"], f.call("dptr", v["s"], v["left"]))
    right_rank = f.call("getw", v["s"], f.call("dptr", v["s"], v["right"]))
    zero = f.const(0)
    left_dim, right_dim = f.cmp("ne", left_rank, zero), f.cmp("ne", right_rank, zero)
    both_dim = f.logic("and", left_dim, right_dim)
    both_scalar = f.logic("and", f.cmp("eq", left_rank, zero), f.cmp("eq", right_rank, zero))
    same_category = f.logic("or", both_dim, both_scalar)
    dimensioned = f.choose(left_dim, left, right)
    scalar = f.choose(left_dim, right, left)
    f.branch(same_category, ("pair", [left, right]), ("different", [dimensioned, scalar]))
    v = f.block("pair", fields("left", "right"))
    f.ret(f.call("rankn_join_promoted_pair_dtype", v["left"], v["right"]))
    v = f.block("different", fields("dimensioned", "scalar"))
    boolean, integer = f.const(1), f.const(2)
    lower_category = f.logic("or", f.cmp("eq", v["dimensioned"], boolean), f.cmp("eq", v["dimensioned"], integer))
    f.branch(lower_category, ("pair", list(v.values())), ("selected", [v["dimensioned"]]))
    v = f.block("selected", fields("dtype"))
    f.ret(v["dtype"])
    return f.finish()


def extent():
    f = Function("rankn_minmax_extent", fields("s", "node", "rank", "axis"))
    v = f.block("start")
    input_rank = f.call("getw", v["s"], f.call("dptr", v["s"], v["node"]))
    shift = f.op("int.sub.wrap", v["rank"], input_rank)
    f.branch(f.cmp("ge", v["axis"], shift), ("present", [v["s"], v["node"], v["axis"], shift]), ("absent", []))
    v = f.block("present", fields("s", "node", "axis", "shift"))
    relative = f.op("int.sub.wrap", v["axis"], v["shift"])
    delta = f.op("int.mul.wrap", relative, f.const(8))
    address = f.op("int.add.wrap", f.call("rankn_shape_base", v["s"], v["node"]), delta)
    f.ret(f.call("getw", v["s"], address))
    f.block("absent", [])
    f.ret(f.const(1))
    return f.finish()


def shape_valid():
    f = Function("rankn_minmax_shape_valid", fields("s", "left", "right"))
    v = f.block("start")
    lr = f.call("getw", v["s"], f.call("dptr", v["s"], v["left"]))
    rr = f.call("getw", v["s"], f.call("dptr", v["s"], v["right"]))
    rank = f.choose(f.cmp("ge", lr, rr), lr, rr)
    f.jump("loop", v["s"], v["left"], v["right"], rank, f.const(0))
    spec = fields("s", "left", "right", "rank", "axis")
    v = f.block("loop", spec)
    f.branch(f.cmp("lt", v["axis"], v["rank"]), ("axis", list(v.values())), ("done", []))
    v = f.block("axis", spec)
    a = f.call("rankn_minmax_extent", v["s"], v["left"], v["rank"], v["axis"])
    b = f.call("rankn_minmax_extent", v["s"], v["right"], v["rank"], v["axis"])
    one = f.const(1)
    compatible = f.logic("or", f.cmp("eq", a, b), f.logic("or", f.cmp("eq", a, one), f.cmp("eq", b, one)))
    next_axis = f.op("int.add.wrap", v["axis"], one)
    f.branch(compatible, ("loop", [v["s"], v["left"], v["right"], v["rank"], next_axis]), ("error", [v["s"]]))
    f.block("done", [])
    f.ret(f.const(1))
    v = f.block("error", fields("s"))
    f.ret(f.call("terror", v["s"], f.const(2)))
    return f.finish()


def inner_run():
    f = Function("rankn_minmax_run", fields("s", "left", "right", "output"))
    v = f.block("start")
    p = f.call("dptr", v["s"], v["output"])
    count = f.call("getw", v["s"], f.op("int.add.wrap", p, f.const(8)))
    f.branch(f.cmp("gt", count, f.const(1)), ("prepare", [*v.values(), p, count]), ("disabled", []))
    v = f.block("prepare", fields("s", "left", "right", "output", "p", "count"))
    rank = f.call("getw", v["s"], v["p"])
    shape = f.call("rankn_shape_base", v["s"], v["output"])
    strides = f.call("rankn_stride_base", v["s"], v["output"])
    width = f.call("dtype_width", f.call("tensor_dtype", v["s"], v["output"]))
    zero, one = f.const(0), f.const(1)
    f.jump("search", v["s"], v["left"], v["right"], rank, shape, strides, width, v["count"], one, zero, zero, zero)
    names = ("s", "left", "right", "rank", "shape", "strides", "width", "count", "run", "axis", "left_step", "right_step")
    spec = fields(*names)
    v = f.block("search", spec)
    f.branch(f.cmp("lt", v["axis"], v["rank"]), ("inspect", list(v.values())), ("stopped", [v["run"]]))
    v = f.block("inspect", spec)
    delta = f.op("int.mul.wrap", v["axis"], f.const(8))
    size = f.call("getw", v["s"], f.op("int.add.wrap", v["shape"], delta))
    stride = f.call("getw", v["s"], f.op("int.add.wrap", v["strides"], delta))
    chosen = f.logic("and", f.cmp("gt", size, f.const(1)), f.cmp("eq", stride, v["run"]))
    f.branch(chosen, ("operand_strides", [*v.values(), size]), ("next", list(v.values())))
    v = f.block("next", spec)
    advanced = f.op("int.add.wrap", v["axis"], f.const(1))
    f.jump("search", *[advanced if name == "axis" else v[name] for name in names])
    v = f.block("operand_strides", fields(*names, "size"))
    left_stride = f.call("rankn_minmax_byte_stride", v["s"], v["left"], v["rank"], v["shape"], v["axis"])
    right_stride = f.call("rankn_minmax_byte_stride", v["s"], v["right"], v["rank"], v["shape"], v["axis"])
    operands = [*v.values(), left_stride, right_stride]
    f.branch(f.cmp("eq", v["run"], f.const(1)), ("initial", operands), ("following", operands))
    operand_spec = fields(*names, "size", "left_stride", "right_stride")
    v = f.block("initial", operand_spec)
    zero = f.const(0)
    left_dense, right_dense = f.cmp("eq", v["left_stride"], v["width"]), f.cmp("eq", v["right_stride"], v["width"])
    left_scalar, right_scalar = f.cmp("eq", v["left_stride"], zero), f.cmp("eq", v["right_stride"], zero)
    left_ok, right_ok = f.logic("or", left_dense, left_scalar), f.logic("or", right_dense, right_scalar)
    eligible = f.logic("and", f.logic("and", left_ok, right_ok), f.logic("or", left_dense, right_dense))
    extended = [v["left_stride"] if name == "left_step" else v["right_stride"] if name == "right_step" else v[name] for name in names]
    f.branch(eligible, ("extend", [*extended, v["size"]]), ("disabled", []))
    v = f.block("following", operand_spec)
    expected_left = f.op("int.mul.wrap", v["run"], v["left_step"])
    expected_right = f.op("int.mul.wrap", v["run"], v["right_step"])
    coalesces = f.logic("and", f.cmp("eq", v["left_stride"], expected_left), f.cmp("eq", v["right_stride"], expected_right))
    f.branch(coalesces, ("extend", [*[v[name] for name in names], v["size"]]), ("done", [v["run"]]))
    v = f.block("extend", fields(*names, "size"))
    extended_run = f.op("int.mul.wrap", v["run"], v["size"])
    zero = f.const(0)
    following = [extended_run if name == "run" else zero if name == "axis" else v[name] for name in names]
    f.branch(f.cmp("eq", extended_run, v["count"]), ("done", [extended_run]), ("search", following))
    v = f.block("stopped", fields("run"))
    f.ret(f.choose(f.cmp("eq", v["run"], f.const(1)), f.const(0), v["run"]))
    f.block("disabled", [])
    f.ret(f.const(0))
    v = f.block("done", fields("run"))
    f.ret(v["run"])
    return f.finish()


def input_offset():
    f = Function("rankn_minmax_input_offset", fields("s", "node", "output", "index"))
    v = f.block("start")
    available = f.call("rankn_clone_common_available", v["s"], v["node"])
    f.branch(f.cmp("ne", available, f.const(0)), ("offset", [*v.values(), available]), ("failed", []))
    v = f.block("offset", fields("s", "node", "output", "index", "available"))
    output_rank = f.call("getw", v["s"], f.call("dptr", v["s"], v["output"]))
    output_shape = f.call("rankn_shape_base", v["s"], v["output"])
    rank = f.call("getw", v["s"], f.call("dptr", v["s"], v["node"]))
    shape = f.call("rankn_shape_base", v["s"], v["node"])
    strides = f.call("rankn_stride_base", v["s"], v["node"])
    f.ret(f.call("rankn_checked_broadcast_offset", v["s"], output_rank, output_shape, rank, shape, strides, v["index"], v["available"]))
    f.block("failed", [])
    f.ret(f.const(0))
    return f.finish()


def fill():
    f = Function("rankn_minmax_fill", fields("s", "left", "right", "output", "action"))
    v = f.block("start")
    p = f.call("dptr", v["s"], v["output"])
    count = f.call("getw", v["s"], f.op("int.add.wrap", p, f.const(8)))
    dtype = f.call("tensor_dtype", v["s"], v["output"])
    width = f.call("dtype_width", dtype)
    run = f.call("rankn_minmax_run", v["s"], v["left"], v["right"], v["output"])
    f.jump("loop", *v.values(), count, dtype, width, run, f.const(0))
    names = ("s", "left", "right", "output", "action", "count", "dtype", "width", "run", "index")
    spec = fields(*names)
    v = f.block("loop", spec)
    f.branch(f.cmp("lt", v["index"], v["count"]), ("offset", list(v.values())), ("done", []))
    v = f.block("offset", spec)
    left = f.call("rankn_minmax_input_offset", v["s"], v["left"], v["output"], v["index"])
    right = f.call("rankn_minmax_input_offset", v["s"], v["right"], v["output"], v["index"])
    output = f.call("rankn_to_copy_offset", v["s"], v["output"], v["index"])
    zero = f.const(0)
    bounded = f.logic("and", f.cmp("ne", output, zero), f.logic("and", f.cmp("ne", left, zero), f.cmp("ne", right, zero)))
    f.branch(bounded, ("element", [*v.values(), left, right, output]), ("corrupt", [v["s"]]))
    v = f.block("element", fields(*names, "left_encoded", "right_encoded", "output_encoded"))
    one, data_field = f.const(1), f.const(16)
    addresses = {}
    for operand in ("left", "right", "output"):
        descriptor = f.call("dptr", v["s"], v[operand])
        data = f.call("getw", v["s"], f.op("int.add.wrap", descriptor, data_field))
        offset = f.op("int.sub.wrap", v[operand + "_encoded"], one)
        addresses[operand] = f.op("int.add.wrap", data, f.op("int.mul.wrap", offset, v["width"]))
    left_word = f.call("typed_load", v["s"], addresses["left"], v["width"])
    right_word = f.call("typed_load", v["s"], addresses["right"], v["width"])
    physical_position = f.op("int.sub.wrap", v["output_encoded"], one)
    combined = f.call("rankn_minmax_value", left_word, right_word, v["dtype"], v["action"], v["run"], physical_position)
    f.call("typed_store", v["s"], addresses["output"], v["width"], combined)
    clean = f.cmp("eq", f.call("getw", v["s"], f.const(0)), f.const(0))
    following = f.op("int.add.wrap", v["index"], one)
    f.branch(clean, ("loop", [following if name == "index" else v[name] for name in names]), ("failed", []))
    f.block("done", [])
    f.ret(f.const(1))
    v = f.block("corrupt", fields("s"))
    f.ret(f.call("terror", v["s"], f.const(9)))
    f.block("failed", [])
    f.ret(f.const(0))
    return f.finish()


def cast():
    f = Function("rankn_minmax_cast", fields("s", "node", "dtype"))
    v = f.block("start")
    current = f.call("tensor_dtype", v["s"], v["node"])
    f.branch(f.cmp("eq", current, v["dtype"]), ("unchanged", [v["node"]]), ("convert", list(v.values())))
    v = f.block("unchanged", fields("node"))
    f.ret(v["node"])
    v = f.block("convert", fields("s", "node", "dtype"))
    f.ret(f.call("rankn_to_copy_tensor", v["s"], v["node"], v["node"], f.const(0), v["dtype"]))
    return f.finish()


def release():
    f = Function("rankn_minmax_release", fields("s", "original", "actual"))
    v = f.block("start")
    f.branch(f.cmp("eq", v["original"], v["actual"]), ("unchanged", []), ("drop", [v["s"], v["actual"]]))
    f.block("unchanged", [])
    f.ret(f.const(1))
    v = f.block("drop", fields("s", "node"))
    p = f.call("dptr", v["s"], v["node"])
    handle = f.call("getw", v["s"], f.op("int.add.wrap", p, f.const(192)))
    f.ret(f.call("rankn_drop_tensor", v["s"], handle))
    return f.finish()


def tensor():
    spec = fields("s", "left", "right", "action")
    f = Function("rankn_minmax_tensor", spec)
    v = f.block("start")
    admitted = f.call("rankn_index_select_admit", v["s"], v["left"])
    f.branch(f.cmp("ne", admitted, f.const(0)), ("admit_right", list(v.values())), ("failed", []))
    v = f.block("admit_right", spec)
    admitted = f.call("rankn_index_select_admit", v["s"], v["right"])
    f.branch(f.cmp("ne", admitted, f.const(0)), ("shape", list(v.values())), ("failed", []))
    v = f.block("shape", spec)
    valid = f.call("rankn_minmax_shape_valid", v["s"], v["left"], v["right"])
    f.branch(f.cmp("ne", valid, f.const(0)), ("promote", list(v.values())), ("failed", []))
    v = f.block("promote", spec)
    dtype = f.call("rankn_minmax_dtype", v["s"], v["left"], v["right"])
    left = f.call("rankn_minmax_cast", v["s"], v["left"], dtype)
    f.branch(f.cmp("ne", left, f.const(0)), ("right", [*v.values(), dtype, left]), ("failed", []))
    v = f.block("right", fields("s", "left", "right", "action", "dtype", "cast_left"))
    right = f.call("rankn_minmax_cast", v["s"], v["right"], v["dtype"])
    f.branch(f.cmp("ne", right, f.const(0)), ("result", [*v.values(), right]), ("failed", []))
    v = f.block("result", fields("s", "left", "right", "action", "dtype", "cast_left", "cast_right"))
    result = f.call("rankn_minmax_common_tensor", v["s"], v["cast_left"], v["cast_right"], v["action"], v["dtype"])
    f.branch(f.cmp("ne", result, f.const(0)), ("release_left", [v["s"], v["left"], v["right"], v["cast_left"], v["cast_right"], result]), ("failed", []))
    v = f.block("release_left", fields("s", "left", "right", "cast_left", "cast_right", "result"))
    released = f.call("rankn_minmax_release", v["s"], v["left"], v["cast_left"])
    f.branch(f.cmp("ne", released, f.const(0)), ("release_right", [v["s"], v["right"], v["cast_right"], v["result"]]), ("failed", []))
    v = f.block("release_right", fields("s", "right", "cast_right", "result"))
    released = f.call("rankn_minmax_release", v["s"], v["right"], v["cast_right"])
    f.branch(f.cmp("ne", released, f.const(0)), ("done", [v["result"]]), ("failed", []))
    v = f.block("done", fields("result"))
    f.ret(v["result"])
    f.block("failed", [])
    f.ret(f.const(0))
    return f.finish()


def command():
    spec = fields("r", "o", "s", "rec", "at", "floor")
    f = Function("rankn_minmax_command", spec)
    v = f.block("start")
    version = f.call("getr", v["r"], f.op("int.add.wrap", v["rec"], f.const(8)))
    f.branch(f.cmp("eq", version, f.const(1)), ("action", list(v.values())), ("format", [v["s"], v["o"], v["at"]]))
    v = f.block("action", spec)
    action = f.call("getr", v["r"], f.op("int.add.wrap", v["rec"], f.const(16)))
    known = f.logic("or", f.cmp("eq", action, f.const(1)), f.cmp("eq", action, f.const(2)))
    f.branch(known, ("reserved", [v["r"], v["o"], v["s"], v["rec"], v["at"], action]), ("format", [v["s"], v["o"], v["at"]]))
    reserved_spec = fields("r", "o", "s", "rec", "at", "action")
    v = f.block("reserved", reserved_spec)
    reserved_words = [f.call("getr", v["r"], f.op("int.add.wrap", v["rec"], f.const(offset))) for offset in (40, 48, 56)]
    bits = f.op("bit.or", f.op("bit.or", reserved_words[0], reserved_words[1]), reserved_words[2])
    f.branch(f.cmp("eq", bits, f.const(0)), ("left", list(v.values())), ("format", [v["s"], v["o"], v["at"]]))
    v = f.block("left", reserved_spec)
    startnode = f.call("getw", v["s"], f.const(8))
    handle = f.call("getr", v["r"], f.op("int.add.wrap", v["rec"], f.const(24)))
    left = f.call("rankn_lookup", v["s"], handle)
    f.branch(f.cmp("ne", left, f.const(0)), ("right", [*v.values(), startnode, left]), ("failed", [v["s"], v["o"], v["at"]]))
    v = f.block("right", fields("r", "o", "s", "rec", "at", "action", "startnode", "left"))
    handle = f.call("getr", v["r"], f.op("int.add.wrap", v["rec"], f.const(32)))
    right = f.call("rankn_lookup", v["s"], handle)
    f.branch(f.cmp("ne", right, f.const(0)), ("execute", [v["o"], v["s"], v["at"], v["action"], v["startnode"], v["left"], right]), ("failed", [v["s"], v["o"], v["at"]]))
    v = f.block("execute", fields("o", "s", "at", "action", "startnode", "left", "right"))
    node = f.call("rankn_minmax_tensor", v["s"], v["left"], v["right"], v["action"])
    result = f.call("rankn_created_result", v["s"], node, v["startnode"])
    f.ret(f.call("rankn_minmax_emit_response", v["s"], v["o"], v["at"], result, f.const(0)))
    failure_spec = fields("s", "o", "at")
    v = f.block("format", failure_spec)
    f.call("terror", v["s"], f.const(7))
    f.jump("failed", *v.values())
    v = f.block("failed", failure_spec)
    zero = f.const(0)
    f.ret(f.call("rankn_minmax_emit_response", v["s"], v["o"], v["at"], zero, zero))
    return f.finish()


def wrapper():
    spec = fields("r", "o", "s", "rec", "at", "floor")
    f = Function("command", spec)
    v = f.block("start")
    opcode = f.call("getr", v["r"], v["rec"])
    f.branch(f.cmp("eq", opcode, f.const(60022)), ("minmax", list(v.values())), ("previous", list(v.values())))
    for label, callee in [("minmax", "rankn_minmax_command"), ("previous", "rankn_minmax_previous_command")]:
        v = f.block(label, spec)
        f.ret(f.call(callee, *v.values()))
    return f.finish()


def generate():
    entries = [floating_value(), value(), common_dtype(), extent(), shape_valid(), inner_run(), input_offset(), fill(), cast(), release(), tensor(), command()]
    return {body.split(b"(", 1)[0].split()[1].decode(): body for body in entries}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    args.output.mkdir(parents=True, exist_ok=True)
    for name, body in generate().items():
        (args.output / (name + ".hepta")).write_bytes(body)
    (args.output.parent / "command.hepta").write_bytes(wrapper())


if __name__ == "__main__":
    main()
