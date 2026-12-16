"""Emit only native admission and typed comparison; no host tensor evaluation."""
import hashlib
import importlib.util
from pathlib import Path

GENERATOR = Path(__file__).resolve().parent.parent / "rankn_minmax_v1/emit.py"
GENERATOR_SHA256 = "ad36553cb39e59b1328c419d244fcd18ffd20f9ac9d13cda820bad62673a9deb"
if hashlib.sha256(GENERATOR.read_bytes()).hexdigest() != GENERATOR_SHA256:
    raise ValueError("complete frozen native SSA emitter changed")
spec = importlib.util.spec_from_file_location("mixed_compare_frozen_ssa_emitter", GENERATOR)
base = importlib.util.module_from_spec(spec)
spec.loader.exec_module(base)
Function, fields = base.Function, base.fields


def admit():
    f = Function("rankn_mixed_compare_admit", fields("s", "node"))
    v = f.block("start")
    dtype = f.call("tensor_dtype", v["s"], v["node"])
    bounded = f.cmp("le", dtype, f.const(6))
    tensor_dtype = f.cmp("ne", dtype, f.const(3))
    accepted = f.logic("and", bounded, tensor_dtype)
    f.branch(accepted, ("accepted", []), ("format", [v["s"]]))
    f.block("accepted", [])
    f.ret(f.const(1))
    v = f.block("format", fields("s"))
    f.ret(f.call("terror", v["s"], f.const(7)))
    return f.finish()


def value():
    args = fields("left", "right", "dtype", "action", "run", "position")
    f = Function("rankn_mixed_compare_value", args)
    v = f.block("start")
    f.branch(f.cmp("eq", v["dtype"], f.const(1)),
             ("boolean", list(v.values())), ("integer_gate", list(v.values())))
    v = f.block("boolean", args)
    zero, one = f.const(0), f.const(1)
    left = f.choose(f.cmp("ne", v["left"], zero), one, zero)
    right = f.choose(f.cmp("ne", v["right"], zero), one, zero)
    f.ret(f.call("rankn_i64_compare_combine", v["action"], left, right))
    v = f.block("integer_gate", args)
    f.branch(f.cmp("eq", v["dtype"], f.const(2)),
             ("integer", list(v.values())), ("single_gate", list(v.values())))
    v = f.block("integer", args)
    f.ret(f.call("rankn_i64_compare_combine", v["action"], v["left"], v["right"]))
    for label, dtype, following in [("single_gate", 0, "double_gate"),
                                    ("double_gate", 4, "half_gate"), ("half_gate", 5, "bfloat")]:
        v = f.block(label, args)
        f.branch(f.cmp("eq", v["dtype"], f.const(dtype)),
                 (label.removesuffix("_gate"), list(v.values())), (following, list(v.values())))
    for label, sign, infinity, mask in [
        ("single", 1 << 31, 0x7f800000, 0xffffffff),
        ("double", 1 << 63, 0x7ff0000000000000, 0xffffffffffffffff),
        ("half", 1 << 15, 0x7c00, 0xffff),
        ("bfloat", 1 << 15, 0x7f80, 0xffff),
    ]:
        v = f.block(label, args)
        f.ret(f.call("rankn_float_compare_combine", v["action"], v["left"], v["right"],
                     f.const(sign), f.const(infinity), f.const(mask)))
    return f.finish()


def generate():
    return {"rankn_mixed_compare_admit": admit(), "rankn_mixed_compare_value": value()}
