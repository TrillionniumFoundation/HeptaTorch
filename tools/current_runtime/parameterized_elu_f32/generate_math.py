#!/usr/bin/env python3
"""Emit ELU-private word arithmetic; no native image or reference is executed.

Vector polynomials follow SLEEF 5a1d179df9cf652951b59010a2d2075372d67f68.
The accompanying upstream sources and LICENSE retain their attribution.
All existing canonical972 functions remain byte-for-byte untouched.
"""
import json
from pathlib import Path
import re
import struct

HERE = Path(__file__).resolve().parent

def word32(value):
    return struct.unpack("<I", struct.pack("<f", value))[0]

def word64(value):
    return struct.unpack("<Q", struct.pack("<d", value))[0]

class Function:
    def __init__(self, name, arguments):
        self.name, self.serial = name, 0
        parameters = ",".join(x + ":u64" for x in arguments)
        self.lines = [f"fn {name}({parameters}) -> (u64) effects(read,write,trap) entry(start)",
                      f"block start({parameters})"]
    def fresh(self):
        self.serial += 1
        return "e" + str(self.serial)
    def emit(self, operation, arguments=(), annotation=None, kind="u64"):
        result = self.fresh()
        value = f"  {result}:{kind} = {operation}({','.join(arguments)})"
        if annotation is not None:
            value += " " + json.dumps(annotation, separators=(",", ":"))
        self.lines.append(value)
        return result
    def c(self, value):
        return self.emit("const", annotation={"value": value})
    def f(self, value):
        return self.c(word32(value))
    def d(self, value):
        return self.c(word64(value))
    def call(self, name, *arguments):
        return self.emit("call", arguments, {"function": name})
    def op(self, name, *arguments):
        return self.emit(name, arguments)
    def cmp(self, name, a, b):
        return self.emit("compare." + name, (a, b), kind="bool")
    def boolean(self, name, a, b):
        return self.emit("bool." + name, (a, b), kind="bool")
    def choose(self, predicate, a, b):
        return self.op("select", predicate, a, b)
    def branch(self, predicate, yes, no):
        self.lines.append(f"  branch {predicate} {yes[0]}({','.join(yes[1])}) {no[0]}({','.join(no[1])})")
    def jump(self, target, *arguments):
        self.lines.append(f"  jump {target}({','.join(arguments)})")
    def block(self, name, count):
        arguments = tuple(self.fresh() for _ in range(count))
        self.lines.append(f"block {name}({','.join(x + ':u64' for x in arguments)})")
        return arguments
    def ret(self, value):
        self.lines.append(f"  ret({value})")
    def finish(self):
        return "\n".join(self.lines + ["end", ""])
    def add(self, a, b):
        return self.call("addf", a, b)
    def sub(self, a, b):
        return self.call("subf", a, b)
    def mul(self, a, b):
        return self.call("mulf", a, b)
    def fma(self, a, b, c):
        return self.call("fmaf", a, b, c)
    def neg(self, a):
        return self.op("bit.xor", a, self.c(0x80000000))
    def hi(self, pair):
        return self.op("int.shr.checked", pair, self.c(32))
    def lo(self, pair):
        return self.op("bit.and", pair, self.c(0xffffffff))
    def pair(self, high, low):
        return self.op("bit.or", self.op("int.shl.checked", high, self.c(32)), low)
    def add64(self, a, b):
        return self.call("add64", a, b)
    def sub64(self, a, b):
        return self.call("sub64", a, b)
    def mul64(self, a, b):
        return self.call("mul64", a, b)
    def fma64(self, a, b, c):
        return self.call("native_elu_fma64", a, b, c)
    def hex64(self, value):
        return self.d(float.fromhex(value))

def shifts128():
    hi = Function("native_elu_shift128_high", ("high", "low", "shift"))
    hi.branch(hi.cmp("lt", "shift", hi.c(64)), ("small", ("high", "shift")), ("zero", ()))
    high, shift = hi.block("small", 2)
    hi.ret(hi.op("int.shr.checked", high, shift))
    hi.block("zero", 0)
    hi.ret(hi.c(0))

    f = Function("native_elu_shift128_low", ("high", "low", "shift"))
    f.branch(f.cmp("eq", "shift", f.c(0)), ("unchanged", ("low",)), ("classify", ("high", "low", "shift")))
    (low,) = f.block("unchanged", 1)
    f.ret(low)
    high, low, shift = f.block("classify", 3)
    f.branch(f.cmp("lt", shift, f.c(64)), ("small", (high, low, shift)), ("wide", (high, low, shift)))
    high, low, shift = f.block("small", 3)
    amount = f.op("int.sub.wrap", f.c(64), shift)
    carry = f.op("int.shl.checked", high, amount)
    shifted = f.op("int.shr.checked", low, shift)
    mask = f.op("int.sub.wrap", f.op("int.shl.checked", f.c(1), shift), f.c(1))
    lost = f.cmp("ne", f.op("bit.and", low, mask), f.c(0))
    result = f.op("bit.or", carry, shifted)
    f.ret(f.choose(lost, f.op("bit.or", result, f.c(1)), result))
    high, low, shift = f.block("wide", 3)
    f.branch(f.cmp("lt", shift, f.c(128)), ("middle", (high, low, shift)), ("all", (high, low)))
    high, low, shift = f.block("middle", 3)
    amount = f.op("int.sub.wrap", shift, f.c(64))
    shifted = f.op("int.shr.checked", high, amount)
    mask = f.op("int.sub.wrap", f.op("int.shl.checked", f.c(1), amount), f.c(1))
    lost = f.cmp("ne", f.op("bit.or", f.op("bit.and", high, mask), low), f.c(0))
    f.ret(f.choose(lost, f.op("bit.or", shifted, f.c(1)), shifted))
    high, low = f.block("all", 2)
    f.ret(f.choose(f.cmp("ne", f.op("bit.or", high, low), f.c(0)), f.c(1), f.c(0)))
    return hi.finish() + f.finish()

def pack128():
    f = Function("native_elu_pack128", ("sign", "exponent", "high", "low"))
    zero = f.cmp("eq", f.op("bit.or", "high", "low"), f.c(0))
    f.branch(zero, ("zero", ()), ("normalize", ("sign", "exponent", "high", "low")))
    f.block("zero", 0)
    f.ret(f.c(0))
    sign, exponent, high, low = f.block("normalize", 4)
    f.branch(f.cmp("lt", high, f.c(1 << 50)), ("left", (sign, exponent, high, low)), ("round", (sign, exponent, high, low)))
    sign, exponent, high, low = f.block("left", 4)
    high_next = f.op("bit.or", f.op("int.shl.checked", high, f.c(1)), f.op("int.shr.checked", low, f.c(63)))
    f.jump("normalize", sign, f.op("int.sub.wrap", exponent, f.c(1)), high_next,
           f.op("int.shl.checked", low, f.c(1)))
    sign, exponent, high, low = f.block("round", 4)
    significand = f.op("bit.or", f.op("int.shl.checked", high, f.c(5)), f.op("int.shr.checked", low, f.c(59)))
    lost = f.cmp("ne", f.op("bit.and", low, f.c((1 << 59) - 1)), f.c(0))
    jammed = f.choose(lost, f.op("bit.or", significand, f.c(1)), significand)
    f.ret(f.call("pack64", sign, exponent, jammed))
    return f.finish()

def fma64():
    f = Function("native_elu_fma64", ("a", "b", "c"))
    mask, infinity, zero = f.c(0x7fffffffffffffff), f.c(0x7ff0000000000000), f.c(0)
    am, bm, cm = [f.op("bit.and", x, mask) for x in ("a", "b", "c")]
    special = f.boolean("or", f.cmp("ge", am, infinity), f.cmp("ge", bm, infinity))
    special = f.boolean("or", special, f.cmp("ge", cm, infinity))
    special = f.boolean("or", special, f.boolean("or", f.cmp("eq", am, zero), f.cmp("eq", bm, zero)))
    f.branch(special, ("nonfinite_or_zero_product", ("a", "b", "c")), ("finite", ("a", "b", "c", cm)))
    a, b, c = f.block("nonfinite_or_zero_product", 3)
    f.ret(f.call("add64", f.call("mul64", a, b), c))
    a, b, c, cm = f.block("finite", 4)
    f.branch(f.cmp("eq", cm, f.c(0)), ("zero_addend", (a, b)), ("decode", (a, b, c)))
    a, b = f.block("zero_addend", 2)
    f.ret(f.call("mul64", a, b))
    a, b, c = f.block("decode", 3)
    signmask = f.c(1 << 63)
    sign_product = f.op("bit.and", f.op("bit.xor", a, b), signmask)
    sign_c = f.op("bit.and", c, signmask)
    decoded = []
    for word in (a, b, c):
        exponent = f.op("bit.and", f.op("int.shr.checked", word, f.c(52)), f.c(2047))
        normal = f.cmp("ne", exponent, f.c(0))
        mantissa = f.op("bit.and", word, f.c((1 << 52) - 1))
        mantissa = f.choose(normal, f.op("bit.or", mantissa, f.c(1 << 52)), mantissa)
        exponent = f.op("int.add.wrap", f.choose(normal, exponent, f.c(1)), f.c(3073))
        decoded += [mantissa, exponent]
    f.jump("normalize_a", *decoded, sign_product, sign_c)
    for slot, next_name in ((0, "normalize_b"), (2, "normalize_c"), (4, "product")):
        name = ("normalize_a", "normalize_b", "normalize_c")[slot // 2]
        values = f.block(name, 8)
        f.branch(f.cmp("lt", values[slot], f.c(1 << 52)), (name + "_left", values), (next_name, values))
        values = list(f.block(name + "_left", 8))
        values[slot] = f.op("int.shl.checked", values[slot], f.c(1))
        values[slot + 1] = f.op("int.sub.wrap", values[slot + 1], f.c(1))
        f.jump(name, *values)
    ma, ea, mb, eb, mc, ec, sp, sc = f.block("product", 8)
    ph = f.call("multiply_high", ma, mb)
    pl = f.op("int.mul.wrap", ma, mb)
    ph = f.op("bit.or", f.op("int.shl.checked", ph, f.c(10)), f.op("int.shr.checked", pl, f.c(54)))
    pl = f.op("int.shl.checked", pl, f.c(10))
    ch, cl = f.op("int.shr.checked", mc, f.c(2)), f.op("int.shl.checked", mc, f.c(62))
    ep = f.op("int.sub.wrap", f.op("int.add.wrap", ea, eb), f.c(4096))
    state = (ep, ec, ph, pl, ch, cl, sp, sc)
    f.branch(f.cmp("ge", ep, ec), ("align_c", state), ("align_product", state))
    ep, ec, ph, pl, ch, cl, sp, sc = f.block("align_c", 8)
    shift = f.op("int.sub.wrap", ep, ec)
    ch_new = f.call("native_elu_shift128_high", ch, cl, shift)
    cl_new = f.call("native_elu_shift128_low", ch, cl, shift)
    f.jump("combine", ep, ph, pl, ch_new, cl_new, sp, sc)
    ep, ec, ph, pl, ch, cl, sp, sc = f.block("align_product", 8)
    shift = f.op("int.sub.wrap", ec, ep)
    ph_new = f.call("native_elu_shift128_high", ph, pl, shift)
    pl_new = f.call("native_elu_shift128_low", ph, pl, shift)
    f.jump("combine", ec, ph_new, pl_new, ch, cl, sp, sc)
    exponent, ph, pl, ch, cl, sp, sc = f.block("combine", 7)
    state = (exponent, ph, pl, ch, cl, sp, sc)
    f.branch(f.cmp("eq", sp, sc), ("same_sign", state), ("opposite", state))
    exponent, ph, pl, ch, cl, sp, sc = f.block("same_sign", 7)
    low = f.op("int.add.wrap", pl, cl)
    carry = f.choose(f.cmp("lt", low, pl), f.c(1), f.c(0))
    high = f.op("int.add.wrap", f.op("int.add.wrap", ph, ch), carry)
    f.ret(f.call("native_elu_pack128", sp, exponent, high, low))
    exponent, ph, pl, ch, cl, sp, sc = f.block("opposite", 7)
    larger = f.boolean("or", f.cmp("gt", ph, ch),
        f.boolean("and", f.cmp("eq", ph, ch), f.cmp("ge", pl, cl)))
    high_a, low_a = f.choose(larger, ph, ch), f.choose(larger, pl, cl)
    high_b, low_b = f.choose(larger, ch, ph), f.choose(larger, cl, pl)
    sign = f.choose(larger, sp, sc)
    borrow = f.choose(f.cmp("lt", low_a, low_b), f.c(1), f.c(0))
    high = f.op("int.sub.wrap", f.op("int.sub.wrap", high_a, high_b), borrow)
    low = f.op("int.sub.wrap", low_a, low_b)
    f.ret(f.call("native_elu_pack128", sign, exponent, high, low))
    return f.finish()

def double_float():
    emitted = []
    f = Function("native_elu_df_add_scalar", ("pair", "scalar"))
    x, y = f.hi("pair"), f.lo("pair")
    s = f.add(x, "scalar")
    v = f.sub(s, x)
    tail = f.add(f.sub(x, f.sub(s, v)), f.sub("scalar", v))
    f.ret(f.pair(s, f.add(tail, y)))
    emitted.append(f.finish())

    f = Function("native_elu_df_add_fast", ("scalar", "pair"))
    x, y = f.hi("pair"), f.lo("pair")
    s = f.add("scalar", x)
    f.ret(f.pair(s, f.add(f.add(f.sub("scalar", s), x), y)))
    emitted.append(f.finish())

    f = Function("native_elu_df_add", ("a", "b"))
    ax, ay, bx, by = f.hi("a"), f.lo("a"), f.hi("b"), f.lo("b")
    s = f.add(ax, bx)
    v = f.sub(s, ax)
    t = f.add(f.sub(ax, f.sub(s, v)), f.sub(bx, v))
    f.ret(f.pair(s, f.add(t, f.add(ay, by))))
    emitted.append(f.finish())

    f = Function("native_elu_df_mul_scalar", ("pair", "scalar"))
    x, y = f.hi("pair"), f.lo("pair")
    s = f.mul(x, "scalar")
    residual = f.fma(x, "scalar", f.neg(s))
    f.ret(f.pair(s, f.fma(y, "scalar", residual)))
    emitted.append(f.finish())

    f = Function("native_elu_df_mul", ("a", "b"))
    ax, ay, bx, by = f.hi("a"), f.lo("a"), f.hi("b"), f.lo("b")
    s = f.mul(ax, bx)
    residual = f.fma(ax, bx, f.neg(s))
    tail = f.fma(ax, by, f.fma(ay, bx, residual))
    f.ret(f.pair(s, tail))
    emitted.append(f.finish())

    f = Function("native_elu_df_square", ("pair",))
    x, y = f.hi("pair"), f.lo("pair")
    s = f.mul(x, x)
    tail = f.fma(f.add(x, x), y, f.fma(x, x, f.neg(s)))
    f.ret(f.pair(s, tail))
    emitted.append(f.finish())
    return "".join(emitted)

def negative_scale():
    f = Function("native_elu_negative_scale", ("word", "magnitude"))
    half = f.op("int.shr.checked", "magnitude", f.c(1))
    first = f.op("int.sub.wrap", "magnitude", half)
    e1 = f.op("int.sub.wrap", f.c(127), first)
    e2 = f.op("int.sub.wrap", f.c(127), half)
    power1 = f.op("int.shl.checked", e1, f.c(23))
    power2 = f.op("int.shl.checked", e2, f.c(23))
    f.ret(f.mul(f.mul("word", power1), power2))
    return f.finish()

def negative_reduction(f, x):
    rounded = f.call("opt_in_round_rne_word", f.mul(x, f.f(1.4426950408889634073599246810018921374)), f.c(0))
    magnitude = f.call("round_magnitude", rounded)
    # Fromu(0) followed by negation is -0. The signed integer conversion in
    # SLEEF produces +0 for q==0; preserve that distinction explicitly.
    negative = f.neg(f.call("fromu", magnitude))
    q = f.choose(f.cmp("eq", magnitude, f.c(0)), f.c(0), negative)
    return magnitude, q

def vector_exp():
    f = Function("native_elu_vector_exp_negative", ("x",))
    too_low = f.cmp("ne", f.call("ltf", "x", f.f(-104.0)), f.c(0))
    f.branch(too_low, ("zero", ()), ("calculate", ("x",)))
    f.block("zero", 0)
    f.ret(f.c(0))
    (x,) = f.block("calculate", 1)
    magnitude, q = negative_reduction(f, x)
    s = f.fma(q, f.f(-0.693145751953125), x)
    s = f.fma(q, f.f(-1.428606765330187045e-6), s)
    u = f.f(0.000198527617612853646278381)
    for coefficient in (0.00139304355252534151077271, 0.00833336077630519866943359,
                        0.0416664853692054748535156, 0.166666671633720397949219, 0.5):
        u = f.fma(u, s, f.f(coefficient))
    u = f.add(f.f(1.0), f.fma(f.mul(s, s), u, s))
    f.ret(f.call("native_elu_negative_scale", u, magnitude))
    return f.finish()

def vector_expm1():
    f = Function("native_elu_vector_expm1_negative", ("x",))
    too_low = f.cmp("ne", f.call("ltf", "x", f.f(-16.635532333438687426013570)), f.c(0))
    f.branch(too_low, ("minus_one", ()), ("calculate", ("x",)))
    f.block("minus_one", 0)
    f.ret(f.f(-1.0))
    (x,) = f.block("calculate", 1)
    magnitude, q = negative_reduction(f, x)
    s = f.pair(x, f.c(0))
    s = f.call("native_elu_df_add_scalar", s, f.mul(q, f.f(-0.693145751953125)))
    s = f.call("native_elu_df_add_scalar", s, f.mul(q, f.f(-1.428606765330187045e-6)))
    sx = f.hi(s)
    u = f.f(0.1980960224e-3)
    for coefficient in (0.1394256484e-2, 0.8333456703e-2, 0.4166637361e-1):
        u = f.fma(u, sx, f.f(coefficient))
    t = f.call("native_elu_df_add_scalar", f.call("native_elu_df_mul_scalar", s, u), f.f(0.166666659414234244790680580464))
    t = f.call("native_elu_df_add_scalar", f.call("native_elu_df_mul", s, t), f.f(0.5))
    t = f.call("native_elu_df_add", s, f.call("native_elu_df_mul", f.call("native_elu_df_square", s), t))
    t = f.call("native_elu_df_add_fast", f.f(1.0), t)
    high = f.call("native_elu_negative_scale", f.hi(t), magnitude)
    low = f.call("native_elu_negative_scale", f.lo(t), magnitude)
    pair = f.call("native_elu_df_add_scalar", f.pair(high, low), f.f(-1.0))
    f.ret(f.add(f.hi(pair), f.lo(pair)))
    return f.finish()

EXP2_TABLE = (
    "0x1p+0", "0x1.059b0d3158574p+0", "0x1.0b5586cf9890fp+0", "0x1.11301d0125b51p+0",
    "0x1.172b83c7d517bp+0", "0x1.1d4873168b9aap+0", "0x1.2387a6e756238p+0", "0x1.29e9df51fdee1p+0",
    "0x1.306fe0a31b715p+0", "0x1.371a7373aa9cbp+0", "0x1.3dea64c123422p+0", "0x1.44e086061892dp+0",
    "0x1.4bfdad5362a27p+0", "0x1.5342b569d4f82p+0", "0x1.5ab07dd485429p+0", "0x1.6247eb03a5585p+0",
    "0x1.6a09e667f3bcdp+0", "0x1.71f75e8ec5f74p+0", "0x1.7a11473eb0187p+0", "0x1.82589994cce13p+0",
    "0x1.8ace5422aa0dbp+0", "0x1.93737b0cdc5e5p+0", "0x1.9c49182a3f09p+0", "0x1.a5503b23e255dp+0",
    "0x1.ae89f995ad3adp+0", "0x1.b7f76f2fb5e47p+0", "0x1.c199bdd85529cp+0", "0x1.cb720dcef9069p+0",
    "0x1.d5818dcfba487p+0", "0x1.dfc97337b9b5fp+0", "0x1.ea4afa2a490dap+0", "0x1.f50765b6e454p+0",
)

def table():
    f = Function("native_elu_exp2_table", ("index",))
    selected = f.hex64(EXP2_TABLE[0])
    for index, value in enumerate(EXP2_TABLE[1:], 1):
        selected = f.choose(f.cmp("eq", "index", f.c(index)), f.hex64(value), selected)
    f.ret(selected)
    return f.finish()

def scalar_exp():
    """glibc-2.43 e_expf.c finite negative FMA implementation, RNE bytes."""
    f = Function("native_elu_scalar_exp_negative", ("x",))
    cutoff = f.f(-float.fromhex("0x1.9fe368p6"))
    f.branch(f.cmp("ne", f.call("ltf", "x", cutoff), f.c(0)), ("zero", ()), ("calculate", ("x",)))
    f.block("zero", 0)
    f.ret(f.c(0))
    (x,) = f.block("calculate", 1)
    xd = f.call("widen32", x)
    z = f.mul64(f.hex64("0x1.71547652b82fep+5"), xd)
    kd = f.call("opt_in_round_rne_word", z, f.c(4))
    ki = f.add64(kd, f.hex64("0x1.8p52"))
    r = f.sub64(z, kd)
    index = f.op("bit.and", ki, f.c(31))
    unbiased = f.call("native_elu_exp2_table", index)
    table_bits = f.op("int.sub.wrap", unbiased, f.op("int.shl.checked", index, f.c(47)))
    scaled = f.op("int.add.wrap", table_bits, f.op("int.shl.checked", ki, f.c(47)))
    c0 = f.d(float.fromhex("0x1.c6af84b912394p-5") / (32 ** 3))
    c1 = f.d(float.fromhex("0x1.ebfce50fac4f3p-3") / (32 ** 2))
    c2 = f.d(float.fromhex("0x1.62e42ff0c52d6p-1") / 32)
    zpoly = f.fma64(c0, r, c1)
    r2 = f.mul64(r, r)
    y = f.fma64(c2, r, f.d(1.0))
    y = f.fma64(zpoly, r2, y)
    f.ret(f.call("narrow64", f.mul64(y, scaled)))
    return f.finish()

def scalar_expm1():
    """CORE-MATH bc385c2 as carried by glibc-2.43; negative-domain RNE."""
    f = Function("native_elu_scalar_expm1_negative", ("x",))
    ax = f.op("bit.and", f.op("int.shl.checked", "x", f.c(1)), f.c(0xffffffff))
    f.branch(f.cmp("lt", ax, f.c(0x7c400000)), ("small", ("x", ax)), ("normal", ("x", ax)))
    x, ax = f.block("small", 2)
    f.branch(f.cmp("lt", ax, f.c(0x676a09e8)), ("tiny", (x, ax)), ("small_poly", (x,)))
    x, ax = f.block("tiny", 2)
    f.branch(f.cmp("eq", ax, f.c(0)), ("zero", (x,)), ("tiny_fma", (x,)))
    (x,) = f.block("zero", 1)
    f.ret(x)
    (x,) = f.block("tiny_fma", 1)
    f.ret(f.fma(f.op("bit.and", x, f.c(0x7fffffff)), f.f(2.0 ** -25), x))
    (x,) = f.block("small_poly", 1)
    z = f.call("widen32", x)
    z2 = f.mul64(z, z)
    z4 = f.mul64(z2, z2)
    coefficients = [f.hex64(c) for c in (
        "0x1.fffffffffffc2p-2", "0x1.55555555555fep-3", "0x1.555555559767fp-5", "0x1.1111111098dc1p-7",
        "0x1.6c16bca988aa9p-10", "0x1.a01a07658483fp-13", "0x1.a05b04d2c3503p-16", "0x1.71de3a960b5e3p-19")]
    pairs = [f.add64(coefficients[i], f.mul64(z, coefficients[i+1])) for i in (0, 2, 4, 6)]
    low = f.add64(pairs[0], f.mul64(z2, pairs[1]))
    high = f.add64(pairs[2], f.mul64(z2, pairs[3]))
    r = f.add64(z, f.mul64(z2, f.add64(low, f.mul64(z4, high))))
    f.ret(f.call("narrow64", r))
    x, ax = f.block("normal", 2)
    f.branch(f.cmp("ge", ax, f.c(0x8562e430)), ("saturated", ()), ("reduce", (x,)))
    f.block("saturated", 0)
    f.ret(f.f(-1.0))
    (x,) = f.block("reduce", 1)
    z = f.call("widen32", x)
    a = f.mul64(f.hex64("0x1.71547652b82fep+5"), z)
    ia = f.call("opt_in_round_rne_word", a, f.c(4))
    h = f.sub64(a, ia)
    h2 = f.mul64(h, h)
    u = f.add64(ia, f.hex64("0x1.8p52"))
    c2 = f.add64(f.hex64("0x1.ebfd1b232f475p-13"), f.mul64(h, f.hex64("0x1.c6b19384ecd93p-20")))
    c0 = f.add64(f.d(1.0), f.mul64(h, f.hex64("0x1.62e42fef4c4e7p-6")))
    index = f.op("bit.and", u, f.c(31))
    sv = f.op("int.add.wrap", f.call("native_elu_exp2_table", index),
              f.op("int.shl.checked", f.op("int.shr.checked", u, f.c(5)), f.c(52)))
    r = f.sub64(f.mul64(f.add64(c0, f.mul64(h2, c2)), sv), f.d(1.0))
    ub = f.call("narrow64", r)
    lb = f.call("narrow64", f.sub64(r, f.mul64(sv, f.hex64("0x1.3b3p-33"))))
    f.branch(f.cmp("eq", ub, lb), ("fast_result", (ub,)), ("refine_limit", (x, z, ia, sv)))
    (ub,) = f.block("fast_result", 1)
    f.ret(ub)
    x, z, ia, sv = f.block("refine_limit", 4)
    f.branch(f.cmp("gt", x, f.c(0xc18aa123)), ("saturated", ()), ("refine", (z, ia, sv)))
    z, ia, sv = f.block("refine", 3)
    h = f.add64(f.sub64(f.mul64(f.hex64("0x1.7154765p+5"), z), ia),
                f.mul64(f.hex64("0x1.5c17f0bbbe88p-26"), z))
    h2 = f.mul64(h, h)
    w = f.mul64(sv, h)
    ch = [f.hex64(c) for c in (
        "0x1.62e42fefa39efp-6", "0x1.ebfbdff82c58fp-13", "0x1.c6b08d702e0edp-20",
        "0x1.3b2ab6fb92e5ep-27", "0x1.5d886e6d54203p-35", "0x1.430976b8ce6efp-43")]
    pairs = [f.add64(ch[i], f.mul64(h, ch[i+1])) for i in (0, 2, 4)]
    poly = f.add64(pairs[0], f.mul64(h2, f.add64(pairs[1], f.mul64(h2, pairs[2]))))
    r = f.add64(f.sub64(sv, f.d(1.0)), f.mul64(w, poly))
    f.ret(f.call("narrow64", r))
    return f.finish()

def generate():
    return (shifts128() + pack128() + fma64() + double_float() + negative_scale()
            + vector_exp() + vector_expm1() + table() + scalar_exp() + scalar_expm1())

if __name__ == "__main__":
    (HERE / "math.hepta").write_text(generate())
