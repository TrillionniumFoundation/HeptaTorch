"""Native typed predicates and per-operation layout selection; no host tensors."""
import hashlib
import importlib.util
from pathlib import Path

GENERATOR = Path(__file__).resolve().parent.parent / "rankn_minmax_v1/emit.py"
GENERATOR_SHA256 = "ad36553cb39e59b1328c419d244fcd18ffd20f9ac9d13cda820bad62673a9deb"
if hashlib.sha256(GENERATOR.read_bytes()).hexdigest() != GENERATOR_SHA256:
    raise ValueError("complete frozen native SSA generator changed")
spec = importlib.util.spec_from_file_location("typed_classify_frozen_ssa_generator", GENERATOR)
base = importlib.util.module_from_spec(spec)
spec.loader.exec_module(base)
Function, fields = base.Function, base.fields
PREFIX = "rankn_typed_classify_"


def value():
    args = fields("left", "right", "dtype", "action", "run", "position")
    f = Function(PREFIX + "value", args)
    for block, dtype, target, following in (
        ("start", 0, "single", "double_gate"),
        ("double_gate", 4, "double", "half_gate"),
        ("half_gate", 5, "half", "bfloat_gate"),
        ("bfloat_gate", 6, "bfloat", "integral"),
    ):
        v = f.block(block)
        f.branch(f.cmp("eq", v["dtype"], f.const(dtype)),
                 (target, list(v.values())), (following, list(v.values())))
    for block, helper in (
        ("single", "rankn_f32_classify_value"),
        ("double", "rankn_f64_classify_value"),
        ("half", "rankn_f16_classify_value"),
        ("bfloat", "rankn_bf16_classify_value"),
    ):
        v = f.block(block)
        f.ret(f.call(helper, v["action"], v["left"]))
    v = f.block("integral")
    # The complete inherited admit limits this branch to Bool and I64.
    # Public actions are checked as 1..3 before handle lookup.
    f.ret(f.choose(f.cmp("eq", v["action"], f.const(3)), f.const(1), f.const(0)))
    return f.finish()


def layout():
    args = fields("s", "left", "right", "rank", "shape", "strides", "action")
    f = Function(PREFIX + "layout", args)
    v = f.block("start")
    dtype = f.call("tensor_dtype", v["s"], v["left"])
    integral = f.logic("or", f.cmp("eq", dtype, f.const(1)), f.cmp("eq", dtype, f.const(2)))
    f.branch(integral, ("integral", list(v.values())), ("single_gate", [*v.values(), dtype]))
    v = f.block("integral")
    f.branch(f.cmp("eq", v["action"], f.const(1)),
             ("integral_isnan", list(v.values())), ("integral_like", list(v.values())))
    v = f.block("integral_isnan")
    f.ret(f.call("rankn_minmax_layout", *[v[k] for k in ("s", "left", "right", "rank", "shape", "strides")]))
    v = f.block("integral_like")
    f.ret(f.call("rankn_clone_common_layout", *[v[k] for k in ("s", "left", "right", "rank", "shape", "strides")]))
    float_args = args + fields("dtype")
    v = f.block("single_gate", float_args)
    f.branch(f.cmp("eq", v["dtype"], f.const(0)),
             ("single", [v[k] for k, _ in args]), ("double_gate", list(v.values())))
    v = f.block("double_gate", float_args)
    f.branch(f.cmp("eq", v["dtype"], f.const(4)),
             ("double", [v[k] for k, _ in args]), ("half", [v[k] for k, _ in args]))
    for block, helper in (
        ("single", "rankn_f32_classify_layout"),
        ("double", "rankn_f64_classify_layout"),
        ("half", "rankn_half_classify_layout"),
    ):
        v = f.block(block)
        f.ret(f.call(helper, *v.values()))
    return f.finish()


def generate():
    return {PREFIX + "value": value(), PREFIX + "layout": layout()}
