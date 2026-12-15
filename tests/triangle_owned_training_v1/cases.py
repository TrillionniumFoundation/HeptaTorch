"""Frozen finite F32 trajectories with genuine triangular backward and owned SGD."""
import hashlib
import importlib.util
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
HELPER = HERE.parent / "rankn_triangle_autograd_v1/cases.py"
HELPER_SHA = "07946baf32345e4b7cc0099eda118a406dae92863d98390cee44da5330d16e80"
POPULATION = "b1bbad1129baa243c100c099fba62b899d04ef014504741af7b9c3172094f543"


def digest(value):
    return hashlib.sha256(json.dumps(value, sort_keys=True, separators=(",", ":")).encode()).hexdigest()


def recipes():
    raw = HELPER.read_bytes()
    if hashlib.sha256(raw).hexdigest() != HELPER_SHA:
        raise ValueError("entire fixed finite raw-input producer")
    spec = importlib.util.spec_from_file_location("triangle_owned_original_finite_recipe", HELPER)
    helper = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(helper)
    result = []
    profiles = (("contiguous", -1), ("contiguous", 0), ("contiguous", 1), ("transposed", 0))
    for action in (1, 2):
        for rank in (2, 3, 4):
            shape = [2] * (rank - 2) + [2, 3]
            for layout, diagonal in profiles:
                for momentum in (0, 0x3f000000):
                    index = len(result)
                    result.append(dict(id=f"a{action}-r{rank}-{layout}-k{diagonal}-m{momentum:08x}",
                        action=action, diagonal=diagonal, layout=layout,
                        input=helper.recipe(shape, layout, phase=index, finite=True),
                        configuration=[0x3e800000, momentum, 0, 0, 0, 0],
                        optimizer_kind=0, optimizer_steps_per_case=9, backward_steps_per_case=4,
                        zero_grad_set_to_none=True,
                        seeds=[helper.recipe(shape, "contiguous", phase=index + step + 1, finite=True)
                               for step in range(4)]))
    if HELPER.read_bytes() != raw:
        raise ValueError("fixed raw-input producer remains unchanged")
    return result


def cases():
    rows = recipes()
    if len(rows) != 48 or len({row["id"] for row in rows}) != 48 or digest(rows) != POPULATION:
        raise ValueError("entire frozen48 genuine-gradient training population")
    return rows


def coverage(rows):
    return dict(cases=len(rows), dtype_ids=[0], ranks=[2, 3, 4],
        actions=["tril", "triu"], layouts=["contiguous", "transposed"],
        diagonal_values=[-1, 0, 1], momentum_bits=[0, 0x3f000000], learning_rate_bits=0x3e800000,
        planned_backward_calls=192, planned_parameter_updates=192, planned_none_gradient_steps=240,
        planned_optimizer_calls=432, zero_grad_set_to_none=True,
        gradient_injected_by_test=False, actual_reference_required=True,
        finite_nonoverlapping_parameter_domain=True, overlapping_parameters_qualified=False)
