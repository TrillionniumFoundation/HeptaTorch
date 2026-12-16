"""Protocol153 signed32 data: all2559 original layouts, seven Bool thresholds and three full boundary matrices."""
import hashlib
import importlib.util
from pathlib import Path

BASE = Path(__file__).with_name("default_cases.py")
assert hashlib.sha256(BASE.read_bytes()).hexdigest() == "77dcdf92cb07383055c8633c34c617ebdbf5ff2de1c1b6fac8438103e77d85bb"
spec = importlib.util.spec_from_file_location("compare_fixed_default_recipes", BASE)
base = importlib.util.module_from_spec(spec)
spec.loader.exec_module(base)
ACTIONS = {1: "eq", 2: "ne", 3: "lt", 4: "le", 5: "gt", 6: "ge"}
MAX, MIN, MASK = base.MAX, base.MIN, base.MASK
digest, c_strides, geometry = base.digest, base.c_strides, base.geometry
base_shape, operand = base.base_shape, base.operand


def threshold_cases():
    rows = []
    scalar = dict(dtype=7, width=4, shape=[], strides=[], offset=0, storage_elements=1,
                  physical_hex=(3).to_bytes(4, "little").hex(), layout="scalar")
    for factor in (64, 128, 256, 512, 1024):
        shape = [0, 262144, 262144, 262144, factor]
        left = dict(dtype=7, width=4, shape=shape, strides=[5, 1, 2, 3, 4], offset=0,
                    storage_elements=0, physical_hex="", layout="zero-aware-empty")
        rows.append(base.pair(f"bool-empty-threshold-{factor}", left, scalar, mode="huge-empty"))
    for suffix in (1, 2):
        shape = [0, 262144, 262144, 262144, 512]+[1]*suffix
        left = dict(dtype=7, width=4, shape=shape, strides=[len(shape)]+list(range(1, len(shape))),
                    offset=0, storage_elements=0, physical_hex="", layout="zero-aware-empty")
        rows.append(base.pair(f"bool-empty-negative-tail-{suffix}", left, scalar, mode="huge-empty"))
    return rows


def signed32_cartesian_cases():
    words = [0, 1, 2, 3, 32767, 32768, 65535, 65536,
             2147483646, 2147483647, 2147483648, 2147483649,
             4294967295, 4294967294, 4294934528, 4294934527,
             4294901760, 4294901759]
    assert len(words) == len(set(words)) == 18
    raw = b"".join(word.to_bytes(4, "little") for word in words)
    rows = []
    for rank in (2, 5, 64):
        left_shape, right_shape = [1]*(rank-2)+[18, 1], [1]*(rank-2)+[1, 18]
        def operand(shape):
            return dict(dtype=7, width=4, shape=shape, strides=c_strides(shape),
                        offset=0, storage_elements=18, physical_hex=raw.hex(),
                        layout="complete-signed32-boundary-cartesian")
        rows.append(dict(id=f"extra-signed32-cartesian-r{rank:02d}", rank=rank,
            mode="signed32-cartesian", pattern="signed32-extrema", relation="independent",
            left=operand(left_shape), right=operand(right_shape)))
    assert len(rows) == 3
    return rows


def cases():
    rows = base.cases()+threshold_cases()+signed32_cartesian_cases()
    assert len(rows) == 2569 and len({r["id"] for r in rows}) == len(rows)
    return rows
