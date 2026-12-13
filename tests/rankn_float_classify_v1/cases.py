"""Raw IEEE inputs and an independent decoded host-float classification oracle."""
import hashlib
import importlib.util
import json
import math
from pathlib import Path
import struct

HERE = Path(__file__).resolve().parent
BASE_PATH = HERE.parent / "rankn_float_unary_v1/cases.py"
BASE_SHA256 = "4507ab75a91bab8e7e9917c1e3a3c2e8fb9a38b5eee9d060814c8647310f0656"
assert hashlib.sha256(BASE_PATH.read_bytes()).hexdigest() == BASE_SHA256
spec = importlib.util.spec_from_file_location("classification_raw_ieee_inputs", BASE_PATH)
base = importlib.util.module_from_spec(spec)
spec.loader.exec_module(base)
ACTIONS = {1: "isnan", 2: "isinf", 3: "isfinite", 4: "signbit", 5: "isposinf", 6: "isneginf"}
OPCODES = {0: 173, 4: 174}


def digest(value):
    return hashlib.sha256(json.dumps(value, sort_keys=True, separators=(",", ":")).encode()).hexdigest()


def classify(action, value):
    return {1: lambda: math.isnan(value), 2: lambda: math.isinf(value),
            3: lambda: math.isfinite(value), 4: lambda: math.copysign(1.0, value) < 0,
            5: lambda: value == math.inf, 6: lambda: value == -math.inf}[action]()


def expected(recipe, action):
    raw, width = bytes.fromhex(recipe["physical_hex"]), recipe["width"]
    words = (struct.unpack("<f" if width == 4 else "<d", raw[width * at:width * (at + 1)])[0]
             for at in base.addresses(recipe))
    return dict(dtype="torch.bool", width=1, shape=list(recipe["shape"]), numel=math.prod(recipe["shape"]),
                logical_hex=bytes(int(classify(action, value)) for value in words).hex())


def cases():
    # The six huge-empty constructor differences are explicit inherited scope;
    # their acceptance belongs to the separately composed empty-constructor fix.
    original = base.cases()
    excluded = [row["id"] for row in original if "-huge-empty" in row["id"]]
    assert len(original) == 570 and len(excluded) == 6
    rows = [dict(id=row["id"], dtype=row["input"]["dtype"], input=row["input"],
                 expected={str(action): expected(row["input"], action) for action in ACTIONS})
            for row in original if row["id"] not in excluded]
    assert len(rows) == 564 and {len(row["input"]["shape"]) for row in rows} == set(range(65))
    return rows
