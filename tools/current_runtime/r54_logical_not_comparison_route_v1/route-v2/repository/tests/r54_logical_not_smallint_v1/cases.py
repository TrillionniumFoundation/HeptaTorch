"""Exactly the 244 previously frozen inputs; Torch alone supplies expected results."""
import copy
import hashlib
import importlib.util
import itertools
import json
import math
from pathlib import Path
HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
spec = importlib.util.spec_from_file_location("logical_not_original_cases", HERE.parent / "rankn_logical_not_v2/cases.py")
original = importlib.util.module_from_spec(spec)
spec.loader.exec_module(original)
SMALL_DTYPES = {9: "uint8", 10: "int8", 11: "int16", 12: "int32"}
SMALL_WIDTHS = {9: 1, 10: 1, 11: 2, 12: 4}
DTYPES = dict(original.DTYPES, **{})
DTYPES.update(SMALL_DTYPES)
WIDTHS = dict(original.WIDTHS)
WIDTHS.update(SMALL_WIDTHS)
ACTIONS = {1: "logical_not"}
digest = original.digest
source, custom, make = original.source, original.custom, original.make
def need(value, message):
    if not value:
        raise ValueError(message)
def snapshot(recipe):
    if recipe["dtype"] not in SMALL_DTYPES:
        return original.snapshot(recipe)
    raw = bytes.fromhex(recipe["physical_hex"])
    width = SMALL_WIDTHS[recipe["dtype"]]
    need(recipe["width"] == width and len(raw) == width * recipe["storage_elements"], "complete input extent")
    logical = bytearray()
    for coordinate in itertools.product(*(range(n) for n in recipe["shape"])):
        at = width * (recipe["offset"] + sum(i * s for i, s in zip(coordinate, recipe["strides"])))
        need(0 <= at <= len(raw) - width, "complete input physical address")
        logical.extend(raw[at:at + width])
    return {"dtype": "torch." + SMALL_DTYPES[recipe["dtype"]], "width": width,
            "shape": recipe["shape"], "strides": recipe["strides"], "offset": recipe["offset"],
            "numel": math.prod(recipe["shape"]), "storage_bytes": len(raw),
            "physical_hex": raw.hex(), "logical_hex": logical.hex(), "version": 0, "is_view": False}

def frozen():
    raw = (HERE / "ADDITIONAL244_CASES.json").read_bytes()
    need(len(raw) == 170244 and hashlib.sha256(raw).hexdigest() == "e819d809aa7b30099dad92a6b64a80f858814f2bf38974d6d5f8b7ce7b368cc5", "all original frozen 244 recipe bytes")
    value = json.loads(raw)
    need(len(value) == 244 and len({r["id"] for r in value}) == 244, "complete distinct frozen population")
    need(all(set(r) == {"id", "actions", "recipe"} and r["actions"] == [1] and r["recipe"]["dtype"] in SMALL_DTYPES for r in value), "closed frozen integer unary domain")
    return value
def cases():
    original_rows = frozen()
    rows = [dict(id=r["id"], actions=copy.deepcopy(r["actions"]), group="logical-not-small-integer-native",
                 tensors=[copy.deepcopy(r["recipe"]), copy.deepcopy(r["recipe"])], same_input=True) for r in original_rows]
    restored = [dict(id=r["id"], actions=r["actions"], recipe=r["tensors"][0]) for r in rows]
    need(restored == original_rows and all(r["tensors"][0] == r["tensors"][1] for r in rows), "complete lossless unary-to-two-slot carrier relation")
    need(sum(len(r["actions"]) for r in rows) == 244, "exact original 244 logical_not calls")
    for r in rows:
        snapshot(r["tensors"][0])
    return rows
