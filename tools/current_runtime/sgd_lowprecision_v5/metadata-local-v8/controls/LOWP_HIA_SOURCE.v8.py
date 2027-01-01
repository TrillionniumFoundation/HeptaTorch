"""Construct isolated public-61130 version 5 HIA from whole version-4 bodies.

The new protocol version admits Half/BFloat16 only.  Existing modes remain on
their original complete bodies.  This module performs no source/native run.
"""
import re


class Function:
    def __init__(self, name, params, returns=("u64",)):
        self.name = name
        self.params = params
        self.returns = returns
        self.lines = []
        self.used = set()

    def block(self, label, params=None):
        if params is None:
            params = self.params
        self.label = label
        names = [label + "_" + n for n, t in params]
        assert not self.used.intersection(names)
        self.used.update(names)
        self.lines.append("block " + label + "(" + ",".join(n + ":" + t for n, (_, t) in zip(names, params)) + ")")
        return names

    def op(self, name, typ, opcode, args=(), attributes=None):
        result = self.label + "_" + name
        assert result not in self.used, result
        self.used.add(result)
        import json
        self.lines.append("  " + result + ":" + typ + " = " + opcode + "(" + ",".join(args) + ")" + (" " + json.dumps(attributes, separators=(",", ":")) if attributes is not None else ""))
        return result

    def c(self, name, value):
        return self.op(name, "u64", "const", (), {"value": value})

    def call(self, name, callee, *args):
        return self.op(name, "u64", "call", args, {"function": callee})

    def pair(self, first, second, callee, *args):
        import json
        a, b = self.label + "_" + first, self.label + "_" + second
        assert a not in self.used and b not in self.used
        self.used.update((a, b))
        self.lines.append("  " + a + ":u64," + b + ":u64 = call(" + ",".join(args) + ") " + json.dumps({"function": callee}, separators=(",", ":")))
        return a, b

    def cmp(self, name, relation, a, b):
        return self.op(name, "bool", "compare." + relation, (a, b))

    def jump(self, label, *args):
        self.lines.append("  jump " + label + "(" + ",".join(args) + ")")

    def branch(self, test, yes, yes_args, no, no_args):
        self.lines.append("  branch " + test + " " + yes + "(" + ",".join(yes_args) + ") " + no + "(" + ",".join(no_args) + ")")

    def ret(self, *args):
        self.lines.append("  ret(" + ",".join(args) + ")")

    def finish(self):
        first = self.lines[0]
        assert first.startswith("block start(")
        header = "fn " + self.name + first[len("block start"):] + " -> (" + ",".join(self.returns) + ") effects(read,write,trap) entry(start)"
        return header + "\n" + "\n".join(self.lines) + "\nend\n"


def params(*names):
    return [(n, "mutbuf" if n == "s" else "u64") for n in names]


def coefficient():
    f = Function("r57_sgd_lowp_coefficient_v5", params("dtype", "bits"))
    d, x = f.block("start")
    lo, hi = f.c("lo", 5), f.c("hi", 6)
    a, b = f.cmp("is_half", "eq", d, lo), f.cmp("is_bf16", "eq", d, hi)
    ok = f.op("lowp", "bool", "bool.or", (a, b))
    f.branch(ok, "reduced", (x,), "inherited", (d, x))
    x, = f.block("reduced", params("bits"))
    y = f.call("value", "wrapped_f64_to_f32", x)
    f.ret(y)
    d, x = f.block("inherited", params("dtype", "bits"))
    y = f.call("value", "r43_sgd_coefficient_v2", d, x)
    f.ret(y)
    return f.finish()


def overflow():
    # Return bool-as-u64 only for the two new dtype values; all old types return 0.
    f = Function("r57_sgd_lowp_alpha_overflow_v5", params("dtype", "bits", "multiply"))
    d, x, mul = f.block("start")
    half, bf, zero = f.c("half", 5), f.c("bf", 6), f.c("zero", 0)
    h, b = f.cmp("is_half", "eq", d, half), f.cmp("is_bf", "eq", d, bf)
    is_lowp = f.op("is_lowp", "bool", "bool.or", (h, b))
    checked_add = f.cmp("checked_add", "eq", mul, zero)
    low = f.op("lowp", "bool", "bool.and", (is_lowp, checked_add))
    f.branch(low, "range", (d, x, mul), "none", ())
    d, x, mul = f.block("range", params("dtype", "bits", "multiply"))
    signless, infinity = f.c("mask", 9223372036854775807), f.c("infinity", 9218868437227405312)
    half_max = f.c("half_max", 4679235614791434240)
    bf_max = f.c("bf_max", 5183607986731352064)
    five, zero, one = f.c("five", 5), f.c("zero", 0), f.c("one", 1)
    ishalf = f.cmp("is_half", "eq", d, five)
    reduced_max = f.op("reduced_max", "u64", "select", (ishalf, half_max, bf_max))
    bound = reduced_max
    magnitude = f.op("magnitude", "u64", "bit.and", (x, signless))
    above, finite = f.cmp("above", "gt", magnitude, bound), f.cmp("finite", "lt", magnitude, infinity)
    bad = f.op("bad", "bool", "bool.and", (above, finite))
    result = f.op("result", "u64", "select", (bad, one, zero))
    f.ret(result)
    f.block("none", [])
    z = f.c("zero", 0)
    f.ret(z)
    return f.finish()


def inner_geometry():
    f = Function("r57_sgd_lowp_inner_v5", params("s", "target", "left", "right", "unary"), ("u64", "u64"))
    s, y, l, r, unary = f.block("start")
    yp = f.call("descriptor", "dptr", s, y)
    rank = f.call("rank", "getw", s, yp)
    shape = f.call("shape", "rankn_shape_base", s, y)
    ys = f.call("target_strides", "rankn_stride_base", s, y)
    ls = f.call("left_strides", "rankn_stride_base", s, l)
    rs = f.call("right_strides", "rankn_stride_base", s, r)
    one, zero = f.c("one", 1), f.c("zero", 0)
    state = params("s", "shape", "ys", "ls", "rs", "rank", "unary", "extent", "mask", "left0", "right0", "axis")
    f.jump("search", s, shape, ys, ls, rs, rank, unary, one, zero, zero, zero, zero)
    v = f.block("search", state)
    more = f.cmp("more", "lt", v[11], v[5])
    f.branch(more, "inspect", v, "done", (v[7], v[8]))
    v = f.block("inspect", state)
    s, shape, ys, ls, rs, rank, unary, extent, mask, l0, r0, axis = v
    eight, one = f.c("eight", 8), f.c("one", 1)
    offset = f.op("offset", "u64", "int.mul.wrap", (axis, eight))
    shat = f.op("shape_at", "u64", "int.add.wrap", (shape, offset))
    yat = f.op("stride_at", "u64", "int.add.wrap", (ys, offset))
    size = f.call("size", "getw", s, shat)
    stride = f.call("stride", "getw", s, yat)
    nonunit = f.cmp("nonunit", "gt", size, one)
    nextstride = f.cmp("next_stride", "eq", stride, extent)
    take = f.op("take", "bool", "bool.and", (nonunit, nextstride))
    nextaxis = f.op("next_axis", "u64", "int.add.wrap", (axis, one))
    f.branch(take, "sources", (*v, size), "search", (*v[:11], nextaxis))
    v = f.block("sources", state + params("size"))
    s, shape, ys, ls, rs, rank, unary, extent, mask, l0, r0, axis, size = v
    eight, one, zero = f.c("eight", 8), f.c("one", 1), f.c("zero", 0)
    offset = f.op("offset", "u64", "int.mul.wrap", (axis, eight))
    lat = f.op("left_at", "u64", "int.add.wrap", (ls, offset))
    rat = f.op("right_at", "u64", "int.add.wrap", (rs, offset))
    lv, rv = f.call("left", "getw", s, lat), f.call("right", "getw", s, rat)
    scalar = f.cmp("scalar", "ne", unary, zero)
    right = f.op("selected_right", "u64", "select", (scalar, extent, rv))
    first = f.cmp("first", "eq", extent, one)
    # All operations are total on the source-admitted rank <=64 metadata.
    le = f.op("expected_left", "u64", "int.mul.wrap", (l0, extent))
    rexp = f.op("expected_right", "u64", "int.mul.wrap", (r0, extent))
    left_next, right_next = f.cmp("left_next", "eq", lv, le), f.cmp("right_next", "eq", right, rexp)
    following = f.op("following", "bool", "bool.and", (left_next, right_next))
    lok, rok = f.cmp("left_first", "le", lv, one), f.cmp("right_first", "le", right, one)
    both = f.op("both_first", "bool", "bool.and", (lok, rok))
    total = f.op("sum", "u64", "int.add.wrap", (lv, right))
    nonzero = f.cmp("nonbroadcast", "ne", total, zero)
    binary = f.op("binary", "bool", "bool.and", (both, nonzero))
    left_zero = f.cmp("left_zero", "eq", lv, zero)
    unary_bad = f.op("unary_bad", "bool", "bool.and", (scalar, left_zero))
    unary_good = f.op("unary_good", "bool", "bool.not", (unary_bad,))
    first_good = f.op("first_good", "bool", "bool.and", (binary, unary_good))
    good = f.op("good", "bool", "select", (first, first_good, following))
    next_l0 = f.op("next_left0", "u64", "select", (first, lv, l0))
    next_r0 = f.op("next_right0", "u64", "select", (first, right, r0))
    next_extent = f.op("next_extent", "u64", "int.mul.wrap", (extent, size))
    axis_bit = f.op("axis_bit", "u64", "int.shl.checked", (one, axis))
    next_mask = f.op("next_mask", "u64", "bit.or", (mask, axis_bit))
    f.branch(good, "search", (s, shape, ys, ls, rs, rank, unary, next_extent, next_mask, next_l0, next_r0, zero), "done", (extent, mask))
    extent, mask = f.block("done", params("extent", "mask"))
    f.ret(extent, mask)
    return f.finish()


def inner_lane():
    f = Function("r57_sgd_lowp_lane_v5", params("s", "node", "index", "mask"))
    s, node, index, mask = f.block("start")
    d = f.call("descriptor", "dptr", s, node)
    rank = f.call("rank", "getw", s, d)
    shape = f.call("shape", "rankn_shape_base", s, node)
    strides = f.call("strides", "rankn_stride_base", s, node)
    zero = f.c("zero", 0)
    state = params("s", "shape", "strides", "remaining", "mask", "axis", "lane")
    f.jump("loop", s, shape, strides, index, mask, rank, zero)
    v = f.block("loop", state)
    zero = f.c("zero", 0)
    more = f.cmp("more", "ne", v[5], zero)
    f.branch(more, "axis", v, "done", (v[6],))
    s, shape, strides, remaining, mask, axis, lane = f.block("axis", state)
    one, eight, zero = f.c("one", 1), f.c("eight", 8), f.c("zero", 0)
    i = f.op("index", "u64", "int.sub.wrap", (axis, one))
    offset = f.op("offset", "u64", "int.mul.wrap", (i, eight))
    sat = f.op("shape_at", "u64", "int.add.wrap", (shape, offset))
    size = f.call("size", "getw", s, sat)
    coord = f.op("coordinate", "u64", "int.rem.checked", (remaining, size))
    quotient = f.op("quotient", "u64", "int.div.checked", (remaining, size))
    bit = f.op("axis_bit", "u64", "int.shl.checked", (one, i))
    selected = f.op("selected", "u64", "bit.and", (mask, bit))
    take = f.cmp("take", "ne", selected, zero)
    f.branch(take, "add", (s, shape, strides, quotient, mask, i, lane, coord, offset), "loop", (s, shape, strides, quotient, mask, i, lane))
    s, shape, strides, remaining, mask, axis, lane, coord, offset = f.block("add", state + params("coord", "offset"))
    at = f.op("at", "u64", "int.add.wrap", (strides, offset))
    stride = f.call("stride", "getw", s, at)
    term = f.op("term", "u64", "int.mul.wrap", (coord, stride))
    total = f.op("total", "u64", "int.add.wrap", (lane, term))
    f.jump("loop", s, shape, strides, remaining, mask, axis, total)
    lane, = f.block("done", params("lane"))
    f.ret(lane)
    return f.finish()


def element():
    # op 0 materializes a gradient, op 1 is in-place scalar multiplication,
    # op 2/3 are in-place / fresh-output axpy.  Alpha is the F32 opmath value.
    spec = params("dtype", "left", "right", "alpha", "flags", "op", "lane", "inner", "neg_lane", "neg_inner")
    f = Function("r57_sgd_lowp_element_v5", spec)
    v = f.block("start")
    zero = f.c("zero", 0)
    fill = f.cmp("is_fill", "eq", v[5], zero)
    f.branch(fill, "fill", v, "other", v[:8])
    d, l, r, a, flags, op, lane, inner, nlane, ninner = f.block("fill", spec)
    one = f.c("one", 1)
    maximize = f.op("maximize", "u64", "bit.and", (flags, one))
    zero = f.c("zero", 0)
    neg = f.cmp("negate", "ne", maximize, zero)
    f.branch(neg, "negative", (d, l, r, a, flags, lane, inner, nlane, ninner), "decay", (d, l, r, a, flags, lane, inner))
    d, l, r, a, flags, lane, inner, nlane, ninner = f.block("negative", params("dtype", "left", "right", "alpha", "flags", "lane", "inner", "neg_lane", "neg_inner"))
    negative = f.call("negated", "half_neg_value", l, d, nlane, ninner)
    f.jump("decay", d, negative, r, a, flags, lane, inner)
    d, l, r, a, flags, lane, inner = f.block("decay", params("dtype", "left", "right", "alpha", "flags", "lane", "inner"))
    two, zero = f.c("two", 2), f.c("zero", 0)
    marked = f.op("marked", "u64", "bit.and", (flags, two))
    decay = f.cmp("has_decay", "ne", marked, zero)
    f.branch(decay, "axpy", (d, l, r, a, lane, inner), "done", (l,))
    d, l, r, a, flags, op, lane, inner = f.block("other", spec[:8])
    one = f.c("one", 1)
    mul = f.cmp("multiply", "eq", op, one)
    f.branch(mul, "multiply", (d, l, a, lane, inner), "axpy", (d, l, r, a, lane, inner))
    d, l, a, lane, inner = f.block("multiply", params("dtype", "left", "alpha", "lane", "inner"))
    zero = f.c("zero", 0)
    lf = f.call("wide", "half_mul_to_f32", l, d)
    block = f.c("block_size", 32)
    groups = f.op("groups", "u64", "int.div.checked", (inner, block))
    stop = f.op("stop", "u64", "int.mul.wrap", (groups, block))
    vector = f.cmp("vector", "lt", lane, stop)
    one = f.c("one", 1)
    right_first = f.op("right_first", "u64", "select", (vector, one, zero))
    product = f.call("product", "half_mul_f32", lf, a, right_first)
    vector_nan, scalar_nan = f.c("vector_nan", 65535), f.c("scalar_nan", 32704)
    nan = f.op("nan", "u64", "select", (vector, vector_nan, scalar_nan))
    result = f.call("result", "half_mul_cast", product, zero, d, nan)
    f.ret(result)
    d, l, r, a, lane, inner = f.block("axpy", params("dtype", "left", "right", "alpha", "lane", "inner"))
    zero, nan, block = f.c("zero", 0), f.c("scalar_nan", 32704), f.c("block_size", 32)
    narrowed = f.call("scalar_alpha", "half_mul_cast", a, zero, d, nan)
    widened = f.call("wide_alpha", "half_mul_to_f32", narrowed, d)
    groups = f.op("groups", "u64", "int.div.checked", (inner, block))
    stop = f.op("stop", "u64", "int.mul.wrap", (groups, block))
    result = f.call("result", "tsgd229_value", l, r, widened, d, lane, stop)
    f.ret(result)
    value, = f.block("done", params("value"))
    f.ret(value)
    return f.finish()


def lowp_loop():
    base = params("s", "target", "left", "right", "dtype", "alpha", "flags", "op")
    state = base + params("count", "index", "rank", "inner", "mask", "neg_inner", "neg_mask")
    f = Function("r57_sgd_lowp_loop_v5", base)
    v = f.block("start")
    s, target, left, right, dtype, alpha, flags, op = v
    ls = f.call("left_shape", "u1555_rankn_typed_view_vjp_same_shape", s, target, left)
    rs = f.call("right_shape", "u1555_rankn_typed_view_vjp_same_shape", s, target, right)
    one = f.c("one", 1)
    a, b = f.cmp("left_equal", "eq", ls, one), f.cmp("right_equal", "eq", rs, one)
    equal = f.op("equal", "bool", "bool.and", (a, b))
    f.branch(equal, "initialize", v, "shape_error", (s,))
    v = f.block("initialize", base)
    s, target, left, right, dtype, alpha, flags, op = v
    p = f.call("descriptor", "dptr", s, target)
    eight = f.c("eight", 8)
    count_at = f.op("count_at", "u64", "int.add.wrap", (p, eight))
    count = f.call("count", "getw", s, count_at)
    rank = f.call("active_rank", "r56_sgd_rankn_active_rank_v4", s, target)
    one, zero = f.c("one", 1), f.c("zero", 0)
    scale = f.cmp("scale", "eq", op, one)
    unary = f.op("unary", "u64", "select", (scale, one, zero))
    inner, mask = f.pair("inner", "mask", "r57_sgd_lowp_inner_v5", s, target, left, right, unary)
    neg_inner, neg_mask = f.pair("neg_inner", "neg_mask", "r57_sgd_lowp_inner_v5", s, left, left, left, one)
    f.jump("loop", *v, count, zero, rank, inner, mask, neg_inner, neg_mask)
    v = f.block("loop", state)
    more = f.cmp("more", "lt", v[9], v[8])
    f.branch(more, "element", v, "done", (v[0], v[1], v[7]))
    v = f.block("element", state)
    s, target, left, right, dtype, alpha, flags, op, count, index, rank, inner, mask, ninner, nmask = v
    # Read both source words before the only output write.  Each address goes
    # through the original checked storage/count/metadata address implementation.
    lv = f.call("left_word", "r57_sgd_lowp_checked_load_v5", s, left, index, rank)
    rv = f.call("right_word", "r57_sgd_lowp_checked_load_v5", s, right, index, rank)
    lane = f.call("lane", "r57_sgd_lowp_lane_v5", s, target, index, mask)
    nlane = f.call("neg_lane", "r57_sgd_lowp_lane_v5", s, left, index, nmask)
    result = f.call("value", "r57_sgd_lowp_element_v5", dtype, lv, rv, alpha, flags, op, lane, inner, nlane, ninner)
    at = f.call("target_address", "r56_sgd_rankn_cached_address_v4", s, target, index, rank)
    # 15 old-state parameters + address + value would exceed the original
    # 16-slot limit.  The store is guarded in its own complete helper instead.
    stored = f.call("stored", "r57_sgd_lowp_checked_store_v5", s, at, result)
    one = f.c("one", 1)
    okay = f.cmp("okay", "eq", stored, one)
    following = f.op("following", "u64", "int.add.wrap", (index, one))
    nv = list(v);nv[9] = following
    f.branch(okay, "loop", nv, "zero", ())
    s, target, op = f.block("done", params("s", "target", "op"))
    one, two = f.c("one", 1), f.c("two", 2)
    is_scale, is_add = f.cmp("scale", "eq", op, one), f.cmp("add", "eq", op, two)
    mutation = f.op("mutation", "bool", "bool.or", (is_scale, is_add))
    f.branch(mutation, "bump", (s, target), "yes", ())
    s, target = f.block("bump", params("s", "target"))
    result = f.call("result", "bump_version", s, target)
    f.ret(result)
    s, = f.block("shape_error", params("s"))
    error = f.c("error", 2)
    result = f.call("result", "terror", s, error)
    f.ret(result)
    f.block("zero", [])
    zero = f.c("zero", 0)
    f.ret(zero)
    f.block("yes", [])
    one = f.c("one", 1)
    f.ret(one)
    return f.finish()


def checked_store():
    f = Function("r57_sgd_lowp_checked_store_v5", params("s", "address", "value"))
    s, address, value = f.block("start")
    zero = f.c("zero", 0)
    okay = f.cmp("okay", "ne", address, zero)
    f.branch(okay, "store", (s, address, value), "zero", ())
    s, address, value = f.block("store", params("s", "address", "value"))
    two = f.c("two", 2)
    result = f.call("result", "typed_store", s, address, two, value)
    f.ret(result)
    f.block("zero", [])
    zero = f.c("zero", 0)
    f.ret(zero)
    return f.finish()


def checked_load():
    f = Function("r57_sgd_lowp_checked_load_v5", params("s", "node", "index", "rank"))
    s, node, index, rank = f.block("start")
    address = f.call("address", "r56_sgd_rankn_cached_address_v4", s, node, index, rank)
    zero = f.c("zero", 0)
    okay = f.cmp("okay", "ne", address, zero)
    f.branch(okay, "load", (s, address), "zero", ())
    s, address = f.block("load", params("s", "address"))
    two = f.c("two", 2)
    result = f.call("result", "typed_load", s, address, two)
    f.ret(result)
    f.block("zero", [])
    zero = f.c("zero", 0)
    f.ret(zero)
    return f.finish()


def lowp_add():
    f = Function("r57_sgd_lowp_add_v5", params("s", "target", "gradient", "dtype", "alpha"))
    v = f.block("start")
    four, one = f.c("four", 4), f.c("one", 1)
    good = f.call("overlap", "r56_sgd_shared_mode_overlap_v1", *v[:3], four)
    okay = f.cmp("okay", "eq", good, one)
    f.branch(okay, "admitted", v, "error", (v[0],))
    s, target, gradient, dtype, alpha = f.block("admitted")
    zero, two = f.c("zero", 0), f.c("two", 2)
    result = f.call("result", "r57_sgd_lowp_loop_v5", s, target, target, gradient, dtype, alpha, zero, two)
    f.ret(result)
    s, = f.block("error", params("s"))
    zero, two = f.c("zero", 0), f.c("two", 2)
    status = f.call("status", "getw", s, zero)
    partial = f.cmp("partial", "eq", status, two)
    f.branch(partial, "partial", (s,), "zero", ())
    s, = f.block("partial", params("s"))
    zero, error = f.c("zero", 0), f.c("error", 611302)
    written = f.call("written", "putw", s, zero, error)
    f.jump("zero")
    f.block("zero", [])
    zero = f.c("zero", 0)
    f.ret(zero)
    return f.finish()


def replace_once(text, old, new, label):
    assert text.count(old) == 1, label
    value = text.replace(old, new)
    assert value.replace(new, old) == text, label + " inverse"
    return value


def wrap_mode(text, callee, arguments, prefix="v5_select", setup=""):
    head, rest = text.split("\n", 1)
    m = re.fullmatch(r"fn (\w+)\((.*)\) -> \((.*)\) effects\((.*)\) entry\((\w+)\)", head)
    assert m
    original = [x.split(":") for x in m[2].split(",")]
    renamed = [(prefix + "_a" + str(i), typ) for i, (name, typ) in enumerate(original)]
    names = [n for n, t in renamed]
    fmt = {"a" + str(i): n for i, n in enumerate(names)}
    fmt["p"] = prefix
    new_head = "fn " + m[1] + "(" + ",".join(n+":"+t for n,t in renamed) + ") -> (" + m[3] + ") effects(" + m[4] + ") entry(" + prefix + ")"
    before = "block " + prefix + "(" + ",".join(n+":"+t for n,t in renamed) + ")\n"
    before += "  " + prefix + "_five:u64 = const() {\"value\":5}\n"
    before += "  " + prefix + "_selected:bool = compare.eq(" + names[-1] + "," + prefix + "_five)\n"
    low_label = prefix + "_lowp"
    before += "  branch " + prefix + "_selected " + low_label + "(" + ",".join(names) + ") " + m[5] + "(" + ",".join(names) + ")\n"
    low_names = [low_label + "_a" + str(i) for i in range(len(names))]
    low_fmt = {"a" + str(i): n for i, n in enumerate(low_names)}
    low_fmt["p"] = low_label
    before += "block " + low_label + "(" + ",".join(n+":"+t for n,(_,t) in zip(low_names, renamed)) + ")\n"
    before += setup.format(**low_fmt)
    before += "  " + low_label + "_result:u64 = call(" + arguments.format(**low_fmt) + ") {\"function\":\"" + callee + "\"}\n"
    before += "  ret(" + low_label + "_result)\n"
    return new_head + "\n" + before + rest


def generate(original):
    changed, added = {}, {}
    def add(text):
        name = text.split("(", 1)[0][3:]
        assert name not in original and name not in added
        added[name] = text
    for factory in (coefficient, overflow, inner_geometry, inner_lane, element, lowp_loop, checked_store, checked_load, lowp_add):
        add(factory())

    # New low-precision admission uses the same complete rank-N descriptor,
    # leaf, requires_grad, and layout predicates, including ranks 0..4.
    text = original["r56_sgd_rankn_node_valid_v4"]
    text = text.replace("fn r56_sgd_rankn_node_valid_v4(", "fn r57_sgd_lowp_node_valid_v5(", 1)
    text = replace_once(text, "  branch inline old(s,node,dtype,role) extended(s,node,dtype,role,rank)\n", "  jump extended(s,node,dtype,role,rank)\n", "full rank admission")
    # The original native compiler rejects unreachable basic blocks.
    # This old block has no remaining incoming edge after the full-rank dispatch.
    unreachable = 'block old(os:mutbuf,on:u64,od:u64,orr:u64)\n  inherited:u64 = call(os,on,od,orr) {"function":"r43_sgd_node_valid_v2"}\n  ret(inherited)\n'
    assert text.count(unreachable) == 1
    unreachable_at = text.index(unreachable)
    without_unreachable = text[:unreachable_at] + text[unreachable_at + len(unreachable):]
    assert without_unreachable[:unreachable_at] + unreachable + without_unreachable[unreachable_at:] == text
    text = without_unreachable
    text = replace_once(text, 'zero_e:u64 = const() {"value":0}', 'zero_e:u64 = const() {"value":5}', "Half dtype")
    text = replace_once(text, 'four_e:u64 = const() {"value":4}', 'four_e:u64 = const() {"value":6}', "BFloat16 dtype")
    add(text)
    for source_name, new_name in (("r56_sgd_rankn_make_v4", "r57_sgd_lowp_make_v5"), ("r56_sgd_rankn_pointwise_layout_v4", "r57_sgd_lowp_layout_v5")):
        text = original[source_name].replace("fn " + source_name + "(", "fn " + new_name + "(", 1)
        text = replace_once(text, 'shared_call_width_1:u64 = const() {"value":4}', 'shared_call_width_1:u64 = const() {"value":2}', "two-byte lowp layout")
        add(text)
    text = original["r56_sgd_rankn_pair_valid_v4"].replace("fn r56_sgd_rankn_pair_valid_v4(", "fn r57_sgd_lowp_pair_valid_v5(", 1)
    text = text.replace('"function":"r56_sgd_rankn_node_valid_v4"', '"function":"r57_sgd_lowp_node_valid_v5"')
    add(text)
    for number, callee, argc in ((0,"r57_sgd_lowp_node_valid_v5",4), (1,"r57_sgd_lowp_make_v5",6), (2,"r57_sgd_lowp_layout_v5",4), (7,"r56_sgd_rankn_dispose_v4",2), (10,"r57_sgd_lowp_pair_valid_v5",4), (12,"r56_sgd_rankn_publish_tensor_v4",2)):
        name = "r56_sgd_shared_call_" + str(number) + "_v1"
        changed[name] = wrap_mode(original[name], callee, ",".join("{a"+str(i)+"}" for i in range(argc)))
    name = "r56_sgd_shared_call_11_v1"
    changed[name] = wrap_mode(original[name], "r56_sgd_shared_step_v1", ",".join("{a"+str(i)+"}" for i in range(10)))
    name = "r56_sgd_shared_fill_loop_v1"
    setup = '  {p}_two:u64 = const() {{"value":2}}\n  {p}_decay:u64 = int.mul.wrap({a7},{p}_two)\n  {p}_flags:u64 = bit.or({a6},{p}_decay)\n  {p}_op:u64 = const() {{"value":0}}\n'
    changed[name] = wrap_mode(original[name], "r57_sgd_lowp_loop_v5", "{a0},{a1},{a2},{a3},{a4},{a5},{p}_flags,{p}_op", setup=setup)
    name = "r56_sgd_shared_scale_loop_v1"
    setup = '  {p}_flags:u64 = const() {{"value":0}}\n  {p}_op:u64 = const() {{"value":1}}\n'
    changed[name] = wrap_mode(original[name], "r57_sgd_lowp_loop_v5", "{a0},{a1},{a1},{a1},{a2},{a3},{p}_flags,{p}_op", setup=setup)
    name = "r56_sgd_shared_add_loop_v1"
    changed[name] = wrap_mode(original[name], "r57_sgd_lowp_add_v5", "{a0},{a1},{a2},{a3},{a4}")
    name = "r56_sgd_shared_add_new_loop_v1"
    setup = '  {p}_flags:u64 = const() {{"value":0}}\n  {p}_op:u64 = const() {{"value":3}}\n'
    changed[name] = wrap_mode(original[name], "r57_sgd_lowp_loop_v5", "{a0},{a1},{a2},{a3},{a4},{a5},{p}_flags,{p}_op", setup=setup)

    text = original["r56_sgd_shared_step_v1"]
    assert text.count('"function":"r43_sgd_coefficient_v2"') == 5
    text = text.replace('"function":"r43_sgd_coefficient_v2"', '"function":"r57_sgd_lowp_coefficient_v5"')
    for block, dtype, bits, old_condition in (("effective_fill", "effective_fill_p9", "effective_fill_p6", "effective_fill_v9"), ("add_buffer", "add_buffer_p7", "add_buffer_v8", "add_buffer_v16"), ("nesterov_fill", "nesterov_fill_p5", "nesterov_fill_p4", "nesterov_fill_v9"), ("apply", "apply_p6", "apply_p7", "apply_v9")):
        marker = "  branch " + old_condition + " coefficient_overflow("
        insert = ("  lp_"+block+'_zero:u64 = const() {"value":0}\n'
          + "  lp_"+block+"_overflow:u64 = call("+dtype+","+bits+",lp_"+block+'_zero) {"function":"r57_sgd_lowp_alpha_overflow_v5"}\n'
          + "  lp_"+block+"_bad:bool = compare.ne(lp_"+block+"_overflow,lp_"+block+"_zero)\n"
          + "  lp_"+block+"_combined:bool = bool.or("+old_condition+",lp_"+block+"_bad)\n"
          + "  branch lp_"+block+"_combined coefficient_overflow(")
        text = replace_once(text, marker, insert, block+" lowp scalar range")
    changed["r56_sgd_shared_step_v1"] = text

    text = original["r56_sgd_shared_command_v1"]
    for name, mode in (("fields_bridge_value_6", "fields_mode"), ("result_bridge_value_19", "result_mode")):
        old = "  "+name+':u64 = const() {"value":4}\n'
        new = "  lp_"+name+'_four:u64 = const() {"value":4}\n  lp_'+name+'_five:u64 = const() {"value":5}\n  lp_'+name+"_selected:bool = compare.eq("+mode+",lp_"+name+"_five)\n  "+name+":u64 = select(lp_"+name+"_selected,lp_"+name+"_five,lp_"+name+"_four)\n"
        text = replace_once(text,old,new,"explicit wire version5 "+name)
    changed["r56_sgd_shared_command_v1"] = text

    public = original["sgd_scalar64_command_v1"]
    head, rest = public.split("\n",1)
    m = re.fullmatch(r"fn (\w+)\((.*)\) -> \((.*)\) effects\((.*)\) entry\((\w+)\)", head)
    formal = [x.split(":") for x in m[2].split(",")]
    p = ["lp_route_a"+str(i) for i in range(len(formal))]
    args = ",".join(p)
    new_head = "fn "+m[1]+"("+",".join(n+":"+t for n,(_,t) in zip(p,formal))+") -> ("+m[3]+") effects("+m[4]+") entry(lp_route)"
    front = "block lp_route("+",".join(n+":"+t for n,(_,t) in zip(p,formal))+")\n  lp_route_eight:u64 = const() {\"value\":8}\n  lp_route_five:u64 = const() {\"value\":5}\n  lp_route_at:u64 = int.add.wrap(lp_route_a3,lp_route_eight)\n  lp_route_version:u64 = call(lp_route_a0,lp_route_at) {\"function\":\"getr\"}\n  lp_route_selected:bool = compare.eq(lp_route_version,lp_route_five)\n  branch lp_route_selected lp_route_call("+args+") "+m[5]+"("+args+")\n"
    q = ["lp_call_a"+str(i) for i in range(len(formal))]
    front += "block lp_route_call("+",".join(n+":"+t for n,(_,t) in zip(q,formal))+")\n  lp_call_five:u64 = const() {\"value\":5}\n  lp_call_result:u64 = call("+",".join(q)+",lp_call_five) {\"function\":\"r56_sgd_shared_command_v1\"}\n  ret(lp_call_result)\n"
    changed["sgd_scalar64_command_v1"] = new_head+"\n"+front+rest
    return changed, added

ROOT_ORDER_RELATION = {'bytes': 99344, 'sha256': '79f12d0a6ca14800bc7e7f2203aa76f0464096f984d65a82a3c2dbdc898f9fb8', 'git_blob_sha': 'c91fa6dcb0e130acbcbefc28d9b7e7068b7781c2'}
ROOT_ZERO_STRIDE_HELPER = 'fn r67_sgd_zero_stride_overlap_v4(s:mutbuf,node:u64) -> (u64) effects(read,write,trap) entry(start)\nblock start(s:mutbuf,node:u64)\n  pointer:u64 = call(s,node) {"function":"dptr"}\n  offset8:u64 = const() {"value":8}\n  count_at:u64 = int.add.wrap(pointer,offset8)\n  count:u64 = call(s,count_at) {"function":"getw"}\n  zero:u64 = const() {"value":0}\n  empty:bool = compare.eq(count,zero)\n  branch empty no() metadata(s,node,pointer)\nblock metadata(ms:mutbuf,mn:u64,mp:u64)\n  rank:u64 = call(ms,mp) {"function":"getw"}\n  shape:u64 = call(ms,mn) {"function":"rankn_shape_base"}\n  strides:u64 = call(ms,mn) {"function":"rankn_stride_base"}\n  first:u64 = const() {"value":0}\n  jump loop(ms,rank,shape,strides,first)\nblock loop(ls:mutbuf,lr:u64,lp:u64,lt:u64,li:u64)\n  remaining:bool = compare.lt(li,lr)\n  branch remaining axis(ls,lr,lp,lt,li) no()\nblock axis(as:mutbuf,ar:u64,ap:u64,at:u64,ai:u64)\n  width:u64 = const() {"value":8}\n  offset:u64 = int.mul.wrap(ai,width)\n  size_at:u64 = int.add.wrap(ap,offset)\n  stride_at:u64 = int.add.wrap(at,offset)\n  size:u64 = call(as,size_at) {"function":"getw"}\n  stride:u64 = call(as,stride_at) {"function":"getw"}\n  one_a:u64 = const() {"value":1}\n  zero_a:u64 = const() {"value":0}\n  repeated:bool = compare.gt(size,one_a)\n  zero_stride:bool = compare.eq(stride,zero_a)\n  overlap:bool = bool.and(repeated,zero_stride)\n  branch overlap yes() next(as,ar,ap,at,ai)\nblock next(ns:mutbuf,nr:u64,np:u64,nt:u64,ni:u64)\n  one_n:u64 = const() {"value":1}\n  following:u64 = int.add.wrap(ni,one_n)\n  jump loop(ns,nr,np,nt,following)\nblock yes()\n  yes_value:u64 = const() {"value":1}\n  ret(yes_value)\nblock no()\n  no_value:u64 = const() {"value":0}\n  ret(no_value)\nend\n'
"""Explicit mode5 extension of the root's independently observed 611304 rule.

The complete version2 generator remains the prefix of the assembled generator.
ROOT_ZERO_STRIDE_HELPER is inserted as its exact complete original HIA body.
"""
_generate_numeric_v2 = generate


def _lowp_write_guard(text, scale_only=False):
    head, rest = text.split("\n", 1)
    m = re.fullmatch(r"fn (\w+)\((.*)\) -> \((.*)\) effects\((.*)\) entry\((\w+)\)", head)
    assert m and m[3] == "u64"
    formal = [x.split(":") for x in m[2].split(",")]
    p = ["lp_write_start_a" + str(i) for i in range(len(formal))]
    typed = lambda names: ",".join(n + ":" + t for n, (_, t) in zip(names, formal))
    prefix = "fn " + m[1] + "(" + typed(p) + ") -> (" + m[3] + ") effects(" + m[4] + ") entry(lp_write_start)\n"
    prefix += "block lp_write_start(" + typed(p) + ")\n"
    if scale_only:
        prefix += '  lp_write_one:u64 = const() {"value":1}\n'
        prefix += "  lp_write_scale:bool = compare.eq(" + p[-1] + ",lp_write_one)\n"
        prefix += "  branch lp_write_scale lp_write_check(" + ",".join(p) + ") " + m[5] + "(" + ",".join(p) + ")\n"
    else:
        prefix += "  jump lp_write_check(" + ",".join(p) + ")\n"
    q = ["lp_write_check_a" + str(i) for i in range(len(formal))]
    prefix += "block lp_write_check(" + typed(q) + ")\n"
    prefix += "  lp_write_overlap:u64 = call(" + q[0] + "," + q[1] + ') {"function":"r67_sgd_zero_stride_overlap_v4"}\n'
    prefix += '  lp_write_zero:u64 = const() {"value":0}\n'
    prefix += "  lp_write_clear:bool = compare.eq(lp_write_overlap,lp_write_zero)\n"
    prefix += "  branch lp_write_clear " + m[5] + "(" + ",".join(q) + ") lp_write_error(" + q[0] + ")\n"
    prefix += "block lp_write_error(lp_write_error_s:mutbuf)\n"
    prefix += '  lp_write_error_code:u64 = const() {"value":611304}\n'
    prefix += '  lp_write_error_result:u64 = call(lp_write_error_s,lp_write_error_code) {"function":"terror"}\n'
    prefix += "  ret(lp_write_error_result)\n"
    return prefix + rest


def generate(original):
    changed, added = _generate_numeric_v2(original)
    name = "r67_sgd_zero_stride_overlap_v4"
    assert name not in original and name not in added
    added[name] = ROOT_ZERO_STRIDE_HELPER
    # Lowp admission already uses the full rank-N metadata path at every rank.
    # Defer only the same nonempty size>1/stride0 class as the root repair.
    before = "  branch layout_ok yes() argument(ys)\n"
    after = """  branch layout_ok yes() lp_deferred_layout(ys,yn)
block lp_deferred_layout(lp_defer_s:mutbuf,lp_defer_node:u64)
  lp_defer_overlap:u64 = call(lp_defer_s,lp_defer_node) {"function":"r67_sgd_zero_stride_overlap_v4"}
  lp_defer_one:u64 = const() {"value":1}
  lp_defer_selected:bool = compare.eq(lp_defer_overlap,lp_defer_one)
  branch lp_defer_selected yes() argument(lp_defer_s)
"""
    added["r57_sgd_lowp_node_valid_v5"] = replace_once(added["r57_sgd_lowp_node_valid_v5"], before, after, "deferred lowp write-layout refusal")
    # Add: reject internal zero-stride before the existing pair-overlap guard.
    added["r57_sgd_lowp_add_v5"] = _lowp_write_guard(added["r57_sgd_lowp_add_v5"])
    # Scale: only op1 writes an existing buffer here; op0/op3 allocate fresh.
    added["r57_sgd_lowp_loop_v5"] = _lowp_write_guard(added["r57_sgd_lowp_loop_v5"], scale_only=True)
    before = "  semantic_failure_v4:bool = bool.or(semantic_failure_v1,semantic_failure_v3)\n"
    after = """  lp_order_previous:bool = bool.or(semantic_failure_v1,semantic_failure_v3)
  lp_order_internal_code:u64 = const() {"value":611304}
  lp_order_internal_error:bool = compare.eq(semantic_failure_p4,lp_order_internal_code)
  lp_order_version:u64 = const() {"value":5}
  lp_order_selected:bool = compare.eq(semantic_failure_mode,lp_order_version)
  lp_order_commit:bool = bool.and(lp_order_internal_error,lp_order_selected)
  semantic_failure_v4:bool = bool.or(lp_order_previous,lp_order_commit)
"""
    changed["r56_sgd_shared_command_v1"] = replace_once(changed["r56_sgd_shared_command_v1"], before, after, "only version5 commits the exact new semantic error")
    return changed, added

"""Reuse only identical successful reads within one lowp element, before any write.

No address is retained across an element store or across an optimizer stage.
Failed address resolutions still take the complete original fallback.
"""
_generate_order_v3 = generate


def lowp_read_pair():
    f = Function("r57_sgd_lowp_read_pair_v6", params("s", "left", "right", "index", "rank"), ("u64", "u64", "u64"))
    s, l, r, i, rank = f.block("start")
    la = f.call("left_address", "r56_sgd_rankn_cached_address_v4", s, l, i, rank)
    zero = f.c("zero", 0)
    valid = f.cmp("valid_left", "ne", la, zero)
    f.branch(valid, "load_left", (s, l, r, i, rank, la), "missing_left", (s, r, i, rank, la))
    s, l, r, i, rank, la = f.block("load_left", params("s", "left", "right", "index", "rank", "left_address"))
    two = f.c("two", 2)
    lw = f.call("left_word", "typed_load", s, la, two)
    same = f.cmp("same_node", "eq", l, r)
    f.branch(same, "same", (lw, la), "read_right", (s, r, i, rank, la, lw))
    lw, la = f.block("same", params("left_word", "left_address"))
    shift = f.c("shift", 16)
    upper = f.op("upper", "u64", "int.shl.checked", (lw, shift))
    packed = f.op("packed", "u64", "bit.or", (lw, upper))
    f.ret(packed, la, la)
    s, r, i, rank, la = f.block("missing_left", params("s", "right", "index", "rank", "left_address"))
    lw = f.c("left_zero", 0)
    f.jump("read_right", s, r, i, rank, la, lw)
    s, r, i, rank, la, lw = f.block("read_right", params("s", "right", "index", "rank", "left_address", "left_word"))
    ra = f.call("right_address", "r56_sgd_rankn_cached_address_v4", s, r, i, rank)
    zero = f.c("zero", 0)
    valid = f.cmp("valid_right", "ne", ra, zero)
    f.branch(valid, "load_right", (s, la, lw, ra), "missing_right", (la, lw, ra))
    s, la, lw, ra = f.block("load_right", params("s", "left_address", "left_word", "right_address"))
    two = f.c("two", 2)
    rw = f.call("right_word", "typed_load", s, ra, two)
    shift = f.c("shift", 16)
    upper = f.op("upper", "u64", "int.shl.checked", (rw, shift))
    packed = f.op("packed", "u64", "bit.or", (lw, upper))
    f.ret(packed, la, ra)
    la, lw, ra = f.block("missing_right", params("left_address", "left_word", "right_address"))
    f.ret(lw, la, ra)
    return f.finish()


def lowp_store_address():
    f = Function("r57_sgd_lowp_store_address_v6", params("s", "target", "left", "right", "index", "rank", "left_address", "right_address"))
    s, y, l, r, i, rank, la, ra = f.block("start")
    zero = f.c("zero", 0)
    lv, rv = f.cmp("left_valid", "ne", la, zero), f.cmp("right_valid", "ne", ra, zero)
    valid = f.op("both_valid", "bool", "bool.and", (lv, rv))
    f.branch(valid, "left", (s, y, l, r, i, rank, la, ra), "fallback", (s, y, i, rank))
    s, y, l, r, i, rank, la, ra = f.block("left")
    equal = f.cmp("same", "eq", y, l)
    f.branch(equal, "known", (la,), "right", (s, y, r, i, rank, ra))
    s, y, r, i, rank, ra = f.block("right", params("s", "target", "right", "index", "rank", "right_address"))
    equal = f.cmp("same", "eq", y, r)
    f.branch(equal, "known", (ra,), "fallback", (s, y, i, rank))
    address, = f.block("known", params("address"))
    f.ret(address)
    s, y, i, rank = f.block("fallback", params("s", "target", "index", "rank"))
    address = f.call("address", "r56_sgd_rankn_cached_address_v4", s, y, i, rank)
    f.ret(address)
    return f.finish()


def generate(original):
    changed, added = _generate_order_v3(original)
    for factory in (lowp_read_pair, lowp_store_address):
        text = factory()
        name = text.split("(", 1)[0][3:]
        assert name not in original and name not in added
        added[name] = text
    body = added["r57_sgd_lowp_loop_v5"]
    old = '  element_left_word:u64 = call(element_s,element_left,element_index,element_rank) {"function":"r57_sgd_lowp_checked_load_v5"}\n  element_right_word:u64 = call(element_s,element_right,element_index,element_rank) {"function":"r57_sgd_lowp_checked_load_v5"}\n'
    new = '  element_packed_words:u64,element_left_address:u64,element_right_address:u64 = call(element_s,element_left,element_right,element_index,element_rank) {"function":"r57_sgd_lowp_read_pair_v6"}\n  element_pair_mask:u64 = const() {"value":65535}\n  element_pair_shift:u64 = const() {"value":16}\n  element_left_word:u64 = bit.and(element_packed_words,element_pair_mask)\n  element_right_word:u64 = int.shr.checked(element_packed_words,element_pair_shift)\n'
    body = replace_once(body, old, new, "same-node successful read reuse before writes")
    old = '  element_target_address:u64 = call(element_s,element_target,element_index,element_rank) {"function":"r56_sgd_rankn_cached_address_v4"}\n'
    new = '  element_target_address:u64 = call(element_s,element_target,element_left,element_right,element_index,element_rank,element_left_address,element_right_address) {"function":"r57_sgd_lowp_store_address_v6"}\n'
    body = replace_once(body, old, new, "reuse only both successful pre-write address resolutions")
    added["r57_sgd_lowp_loop_v5"] = body
    return changed, added


"""Reuse metadata only inside an unchanged-buffer call, never across stores.

The complete source proof binds every transitive provider of dptr/getw,
rankn_shape_base/rankn_stride_base/private_hold/so_storage_live and verifies
that none writes memory.  The first successful read or call remains in the
same order.  Only deterministic repetitions with equal arguments disappear.
All lowp floating-point element, rounding and NaN-selection bodies are intact.
"""
_generate_read_reuse_v7 = generate


def lowp_metadata_bases_v8():
    f = Function("r57_sgd_lowp_metadata_bases_v8", params("s", "descriptor", "rank"), ("u64", "u64"))
    s, p, rank = f.block("start")
    four = f.c("four", 4)
    inline = f.cmp("inline", "le", rank, four)
    f.branch(inline, "inline", (p,), "extended", (s, p, rank))
    p, = f.block("inline", params("descriptor"))
    shape_offset, stride_offset = f.c("shape_offset", 96), f.c("stride_offset", 128)
    shape = f.op("shape", "u64", "int.add.wrap", (p, shape_offset))
    strides = f.op("strides", "u64", "int.add.wrap", (p, stride_offset))
    f.ret(shape, strides)
    s, p, rank = f.block("extended", params("s", "descriptor", "rank"))
    hold_offset = f.c("hold_offset", 104)
    hold_at = f.op("hold_at", "u64", "int.add.wrap", (p, hold_offset))
    handle = f.call("handle", "getw", s, hold_at)
    extent_offset = f.c("extent_offset", 112)
    extent_at = f.op("extent_at", "u64", "int.add.wrap", (p, extent_offset))
    extent = f.call("extent", "getw", s, extent_at)
    base = f.call("base", "private_hold", s, handle, extent)
    header = f.c("header", 64)
    shape = f.op("shape", "u64", "int.add.wrap", (base, header))
    word = f.c("word", 8)
    delta = f.op("delta", "u64", "int.mul.wrap", (rank, word))
    strides = f.op("strides", "u64", "int.add.wrap", (shape, delta))
    f.ret(shape, strides)
    return f.finish()


def lowp_local_address_v8(original):
    text = original["r56_sgd_rankn_cached_address_v4"]
    changes = [
        ("fn r56_sgd_rankn_cached_address_v4(", "fn r57_sgd_lowp_local_address_v8("),
        ("  branch in_count dtype(s,node,index,p,cached_rank) corrupt(s)",
         "  branch in_count dtype(s,node,index,p,cached_rank,rank) corrupt(s)"),
        ("block dtype(ds:mutbuf,dnode:u64,di:u64,dp:u64,drank:u64)",
         "block dtype(ds:mutbuf,dnode:u64,di:u64,dp:u64,drank:u64,dtype_actual_rank:u64)"),
        ("  branch valid_width storage(ds,dnode,di,dp,drank,width) corrupt(ds)",
         "  branch valid_width storage(ds,dnode,di,dp,drank,width,dtype_actual_rank) corrupt(ds)"),
        ("block storage(ss:mutbuf,snode:u64,si:u64,sp:u64,srank:u64,sw:u64)",
         "block storage(ss:mutbuf,snode:u64,si:u64,sp:u64,srank:u64,sw:u64,storage_actual_rank:u64)"),
        ("  branch storage_ok extent(ss,snode,si,sp,srank,sw,storage_row) corrupt(ss)",
         "  branch storage_ok extent(ss,snode,si,sp,srank,sw,storage_row,storage_actual_rank) corrupt(ss)"),
        ("block extent(es:mutbuf,enode:u64,ei:u64,ep:u64,erank:u64,ew:u64,erow:u64)",
         "block extent(es:mutbuf,enode:u64,ei:u64,ep:u64,erank:u64,ew:u64,erow:u64,extent_actual_rank:u64)"),
        ("  branch offset_ok capacity(es,enode,ei,ep,erank,ew,length,offset) corrupt(es)",
         "  branch offset_ok capacity(es,enode,ei,ep,erank,ew,length,offset,extent_actual_rank) corrupt(es)"),
        ("block capacity(cs:mutbuf,cnode:u64,ci:u64,cp:u64,crank:u64,cw:u64,clength:u64,coffset:u64)",
         "block capacity(cs:mutbuf,cnode:u64,ci:u64,cp:u64,crank:u64,cw:u64,clength:u64,coffset:u64,capacity_actual_rank:u64)"),
        ('  shape:u64 = call(cs,cnode) {"function":"rankn_shape_base"}\n  strides:u64 = call(cs,cnode) {"function":"rankn_stride_base"}',
         '  shape:u64,strides:u64 = call(cs,cp,capacity_actual_rank) {"function":"r57_sgd_lowp_metadata_bases_v8"}'),
    ]
    for old, new in changes:
        text = replace_once(text, old, new, "local address complete source edit")
    return text


def lowp_lane_pair_v8():
    f = Function("r57_sgd_lowp_lane_pair_v8", params("s", "left", "right", "index", "left_mask", "right_mask"), ("u64", "u64"))
    s, left, right, index, lm, rm = f.block("start")
    lane = f.call("left_lane", "r57_sgd_lowp_lane_v5", s, left, index, lm)
    same_node = f.cmp("same_node", "eq", left, right)
    same_mask = f.cmp("same_mask", "eq", lm, rm)
    same = f.op("same", "bool", "bool.and", (same_node, same_mask))
    f.branch(same, "same", (lane,), "other", (s, right, index, rm, lane))
    lane, = f.block("same", params("lane"))
    f.ret(lane, lane)
    s, right, index, mask, first = f.block("other", params("s", "right", "index", "mask", "first"))
    second = f.call("right_lane", "r57_sgd_lowp_lane_v5", s, right, index, mask)
    f.ret(first, second)
    return f.finish()


def generate(original):
    changed, added = _generate_read_reuse_v7(original)
    for text in (lowp_metadata_bases_v8(), lowp_local_address_v8(original), lowp_lane_pair_v8()):
        name = text.split("(", 1)[0][3:]
        assert name not in original and name not in added
        added[name] = text
    name = "r57_sgd_lowp_lane_v5"
    old = '  start_shape:u64 = call(start_s,start_node) {"function":"rankn_shape_base"}\n  start_strides:u64 = call(start_s,start_node) {"function":"rankn_stride_base"}'
    new = '  start_shape:u64,start_strides:u64 = call(start_s,start_descriptor,start_rank) {"function":"r57_sgd_lowp_metadata_bases_v8"}'
    added[name] = replace_once(added[name], old, new, "reuse previously completed descriptor/rank reads in one lane")
    old = '"function":"r56_sgd_rankn_cached_address_v4"'
    new = '"function":"r57_sgd_lowp_local_address_v8"'
    for name, expected in (("r57_sgd_lowp_checked_load_v5", 1), ("r57_sgd_lowp_read_pair_v6", 2), ("r57_sgd_lowp_store_address_v6", 1)):
        assert added[name].count(old) == expected
        added[name] = added[name].replace(old, new)
    name = "r57_sgd_lowp_loop_v5"
    old = '  element_lane:u64 = call(element_s,element_target,element_index,element_mask) {"function":"r57_sgd_lowp_lane_v5"}\n  element_neg_lane:u64 = call(element_s,element_left,element_index,element_neg_mask) {"function":"r57_sgd_lowp_lane_v5"}'
    new = '  element_lane:u64,element_neg_lane:u64 = call(element_s,element_target,element_left,element_index,element_mask,element_neg_mask) {"function":"r57_sgd_lowp_lane_pair_v8"}'
    added[name] = replace_once(added[name], old, new, "reuse only an identical completed lane call before any write")
    assert "block old(" not in added["r57_sgd_lowp_node_valid_v5"]
    return changed, added
