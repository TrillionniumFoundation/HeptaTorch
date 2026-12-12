"""Protocol153: fixed2559 same-I64 layouts plus Bool empty-stride thresholds."""
import hashlib
import importlib.util
from pathlib import Path

BASE = Path(__file__).with_name("default_cases.py")
assert hashlib.sha256(BASE.read_bytes()).hexdigest() == "9b819b28d283a6bea7ca878922f4a5ca3ddfbdf1f07849feba51a6f6812a5143"
spec = importlib.util.spec_from_file_location("compare_fixed_default_recipes", BASE)
base = importlib.util.module_from_spec(spec)
spec.loader.exec_module(base)
ACTIONS = {1: "eq", 2: "ne", 3: "lt", 4: "le", 5: "gt", 6: "ge"}
MAX, MIN, MASK = base.MAX, base.MIN, base.MASK
digest, c_strides, geometry = base.digest, base.c_strides, base.geometry
base_shape, operand = base.base_shape, base.operand


def threshold_cases():
    rows = []
    scalar = dict(dtype=2, width=8, shape=[], strides=[], offset=0, storage_elements=1,
                  physical_hex=(3).to_bytes(8, "little").hex(), layout="scalar")
    for factor in (64, 128, 256, 512, 1024):
        shape = [0, 262144, 262144, 262144, factor]
        left = dict(dtype=2, width=8, shape=shape, strides=[5, 1, 2, 3, 4], offset=0,
                    storage_elements=0, physical_hex="", layout="zero-aware-empty")
        rows.append(base.pair(f"bool-empty-threshold-{factor}", left, scalar, mode="huge-empty"))
    for suffix in (1, 2):
        shape = [0, 262144, 262144, 262144, 512]+[1]*suffix
        left = dict(dtype=2, width=8, shape=shape, strides=[len(shape)]+list(range(1, len(shape))),
                    offset=0, storage_elements=0, physical_hex="", layout="zero-aware-empty")
        rows.append(base.pair(f"bool-empty-negative-tail-{suffix}", left, scalar, mode="huge-empty"))
    return rows


def cases():
    rows = base.cases()+threshold_cases()
    assert len(rows) == 2566 and len({r["id"] for r in rows}) == len(rows)
    return rows
