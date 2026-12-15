"""Fixed empty-axis repeat/tile boundary recipes; no expected outcomes or Torch import."""
import hashlib
import importlib.util
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
ORIGINAL = {
    "cases.py": "a791207c50c0240ffbbc590161924fbfbbd9f5c84b705976927edee2f83ff355",
    "reference.py": "1813f730f85f0ea4ae99bc39cca20df18ec13b8dbf5d6f9436eb6a42fa98d465",
    "native.py": "9cac9496ec25a64e64f828ee8298fb4f040cc7507df7ba5cbf1f49a05b223fc4",
}
FACTORS = (-(1 << 63), -(1 << 63) + 1, -(1 << 62) - 2, -(1 << 62) - 1,
           -(1 << 62), -(1 << 62) + 1, -17, -2, -1, 0, 1, (1 << 63) - 1)
SHAPES = (((0,), 0), ((2, 0, 3), 1), ((0, 1), 0))
DTYPE_IDS = (0, 1, 2, 4, 5, 6)
POPULATION_REVISION = "repeat-empty-symint-boundary432-v1"
FROZEN_POPULATION_SHA256 = "eb7819c975afdc1828bc34fad38491a7522a9d157f639131c1bbdc71fbeede30"


def need(ok, message):
    if not ok:
        raise ValueError(message)


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def digest(value):
    return sha(json.dumps(value, sort_keys=True, separators=(",", ":")).encode())


def original(name, module_name):
    path = HERE.parent / "rankn_repeat_v1" / name
    need(name in ORIGINAL and sha(path.read_bytes()) == ORIGINAL[name],
         "whole unchanged original repeat producer: " + name)
    spec = importlib.util.spec_from_file_location(module_name, path)
    result = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(result)
    return result


def cases():
    inputs = original("cases.py", "empty_guard_original_inputs")
    need(tuple(inputs.DTYPES) == DTYPE_IDS, "exact native dtype mapping")
    result = []
    for dtype in DTYPE_IDS:
        for shape_number, (shape, axis) in enumerate(SHAPES):
            for action in (1, 2):
                for factor in FACTORS:
                    factors = [1] * len(shape)
                    factors[axis] = factor
                    result.append(dict(
                        id=f"empty-guard-d{dtype}-shape{shape_number}-a{action}-f{factor}",
                        input=inputs.operand(dtype, shape),
                        retained_view=False, action=action, factors=factors))
    need(len(result) == 432 and len({row["id"] for row in result}) == 432,
         "complete unique boundary population")
    return result


def coverage(rows):
    return dict(dtypes=list(DTYPE_IDS), shapes=[list(shape) for shape, _ in SHAPES],
                actions=[1, 2], factors=list(FACTORS), cases=len(rows),
                retained_views=False, input_storage_elements=0)
