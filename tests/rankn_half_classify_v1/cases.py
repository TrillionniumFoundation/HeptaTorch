"""Raw IEEE inputs and an independent decoded host-float classification oracle."""
import hashlib
import importlib.util
import json
import math
from pathlib import Path
import struct

HERE = Path(__file__).resolve().parent
BASE_PATH = HERE / "inputs.py"
BASE_SHA256 = "031a2c118a47dfc4075a90c73901f693be2d1f3330f538cb254252dc6e78ec56"
assert hashlib.sha256(BASE_PATH.read_bytes()).hexdigest() == BASE_SHA256
spec = importlib.util.spec_from_file_location("classification_raw_ieee_inputs", BASE_PATH)
base = importlib.util.module_from_spec(spec)
spec.loader.exec_module(base)
ACTIONS = {1: "isnan", 2: "isinf", 3: "isfinite", 4: "signbit", 5: "isposinf", 6: "isneginf"}
OPCODES = {5: 179, 6: 180}


def digest(value):
    return hashlib.sha256(json.dumps(value, sort_keys=True, separators=(",", ":")).encode()).hexdigest()


def classify(action, value):
    return {1: lambda: math.isnan(value), 2: lambda: math.isinf(value),
            3: lambda: math.isfinite(value), 4: lambda: math.copysign(1.0, value) < 0,
            5: lambda: value == math.inf, 6: lambda: value == -math.inf}[action]()


def expected(recipe, action):
    raw, width = bytes.fromhex(recipe["physical_hex"]), recipe["width"]
    def decode(at):
        part = raw[2 * at:2 * (at + 1)]
        return struct.unpack("<e", part)[0] if recipe["dtype"] == 5 else struct.unpack("<f", b"\0\0" + part)[0]
    words = (decode(at) for at in base.addresses(recipe))
    return dict(dtype="torch.bool", width=1, shape=list(recipe["shape"]), numel=math.prod(recipe["shape"]),
                logical_hex=bytes(int(classify(action, value)) for value in words).hex())


def cases():
    originals = base.cases()
    assert len(originals) == 570
    recipes = [(row["id"], row["input"]) for row in originals]
    for dtype in (5, 6):
        label = "f16" if dtype == 5 else "bf16"
        for first in range(0, 65536, 1024):
            words = tuple(range(first, first + 1024))
            recipe = base.operand(dtype, [1024], phase=0, words=words)
            recipe["offset"] = 0
            recipe["storage_elements"] = 1024
            recipe["physical_hex"] = b"".join(word.to_bytes(2, "little") for word in words).hex()
            recipes.append((f"{label}-all16-{first:05d}", recipe))
        for number, stride in enumerate(((1 << 61) - 1, 1 << 61, (1 << 62) - 1, 1 << 62,
                                         (1 << 62) + 1, (1 << 63) - 1, 0, 1)):
            recipes.append((f"{label}-empty-width-order-{number}",
                            base.operand(dtype, [2, 0, 3], [stride, 1, 1], phase=1)))
    rows = [dict(id=name, dtype=recipe["dtype"], input=recipe,
                 expected={str(action): expected(recipe, action) for action in ACTIONS})
            for name, recipe in recipes]
    assert len(rows) == 714 and len({row["id"] for row in rows}) == 714
    assert {len(row["input"]["shape"]) for row in rows} == set(range(65))
    for dtype in (5, 6):
        exhaustive = [row for row in rows if row["dtype"] == dtype and "-all16-" in row["id"]]
        words = []
        for row in exhaustive:
            raw = bytes.fromhex(row["input"]["physical_hex"])
            words.extend(int.from_bytes(raw[at:at+2], "little") for at in range(0, 2048, 2))
        assert words == list(range(65536))
    return rows
