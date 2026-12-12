"""Independent physical input recipes; output values and layouts come from Torch."""
import hashlib
import importlib.util
from pathlib import Path

BASE = Path(__file__).with_name("base_cases.py")
assert hashlib.sha256(BASE.read_bytes()).hexdigest() == "f6346d92d832036c900ce12a297118b365123b1bcd131816faa8381439b9d219"
spec = importlib.util.spec_from_file_location("unary_frozen_physical_inputs", BASE)
base = importlib.util.module_from_spec(spec)
spec.loader.exec_module(base)
ACTIONS = {1: "neg", 2: "abs", 3: "sign", 4: "bitwise_not"}
digest, geometry, c_strides = base.digest, base.geometry, base.c_strides
MASK, MIN, MAX = base.MASK, base.MIN, base.MAX


def cases():
    rows = base.cases()
    for factor in (1, 8, 32, 64, 128, 256, 512, 1024):
        for layout, strides in (("ascending", [5, 1, 2, 3, 4]),
                                ("descending", [5, 4, 3, 2, 1]),
                                ("overlap", [1, 1, 1, 1, 1]),
                                ("broadcast", [0, 0, 0, 0, 0])):
            rows.append(dict(id=f"huge-empty-{factor}-{layout}", dtype=2, width=8,
                shape=[0, 262144, 262144, 262144, factor], strides=strides,
                offset=0, storage_elements=0, physical_hex="", layout="huge-empty", pattern=layout))
    assert len(rows) == 1295 and len({r["id"] for r in rows}) == len(rows)
    return rows
