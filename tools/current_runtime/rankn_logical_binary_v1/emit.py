"""Emit native logical truth by existing comparison and bitwise kernels."""
import hashlib
import importlib.util
from pathlib import Path

GENERATOR = Path(__file__).resolve().parent.parent / "rankn_minmax_v1/emit.py"
GENERATOR_SHA256 = "ad36553cb39e59b1328c419d244fcd18ffd20f9ac9d13cda820bad62673a9deb"
if hashlib.sha256(GENERATOR.read_bytes()).hexdigest() != GENERATOR_SHA256:
    raise ValueError("complete frozen native SSA emitter changed")
spec = importlib.util.spec_from_file_location("logical_binary_frozen_ssa_emitter", GENERATOR)
base = importlib.util.module_from_spec(spec)
spec.loader.exec_module(base)
Function, fields = base.Function, base.fields


def value():
    f = Function("rankn_logical_binary_value", fields("left", "right", "dtype", "action", "run", "position"))
    v = f.block("start")
    zero, nonzero_action = f.const(0), f.const(2)
    left_truth = f.call("rankn_mixed_compare_value", v["left"], zero, v["dtype"], nonzero_action, zero, zero)
    right_truth = f.call("rankn_mixed_compare_value", v["right"], zero, v["dtype"], nonzero_action, zero, zero)
    f.ret(f.call("rankn_i64_bitwise_combine", v["action"], left_truth, right_truth))
    return f.finish()


def generate():
    return {"rankn_logical_binary_value": value()}
