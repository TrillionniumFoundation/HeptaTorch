"""Native logical_not: compare the original six-dtype value against zero."""
import hashlib
import importlib.util
from pathlib import Path

GENERATOR = Path(__file__).resolve().parent.parent / "rankn_minmax_v1/emit.py"
GENERATOR_SHA256 = "ad36553cb39e59b1328c419d244fcd18ffd20f9ac9d13cda820bad62673a9deb"
if hashlib.sha256(GENERATOR.read_bytes()).hexdigest() != GENERATOR_SHA256:
    raise ValueError("complete frozen native SSA emitter changed")
spec = importlib.util.spec_from_file_location("logical_not_frozen_ssa_emitter", GENERATOR)
base = importlib.util.module_from_spec(spec)
spec.loader.exec_module(base)
Function, fields = base.Function, base.fields


def value():
    function = Function("rankn_logical_not_value", fields("left", "right", "dtype", "action", "run", "position"))
    values = function.block("start")
    zero, equal_action = function.const(0), function.const(1)
    function.ret(function.call("rankn_mixed_compare_value", values["left"], zero, values["dtype"], equal_action, zero, zero))
    return function.finish()


def generate():
    return {"rankn_logical_not_value": value()}
