"""All 311 original Bool recipes, with only the public unary action changed."""
import copy
import hashlib
import importlib.util
from pathlib import Path

HERE = Path(__file__).resolve().parent
ORIGINAL = HERE.parent / "rankn_logical_not_v2/cases.py"
ORIGINAL_SHA256 = "93ab5fec4621f37b2b62283d19a90f5fe8ecb40ac937fc7f9f309275ea633a55"
if hashlib.sha256(ORIGINAL.read_bytes()).hexdigest() != ORIGINAL_SHA256:
    raise ValueError("entire original 731-case fixture producer")
spec = importlib.util.spec_from_file_location("bool_not_all_original_inputs", ORIGINAL)
parent = importlib.util.module_from_spec(spec)
spec.loader.exec_module(parent)
DTYPES, WIDTHS = parent.DTYPES, parent.WIDTHS
snapshot, digest = parent.snapshot, parent.digest
source, custom = parent.source, parent.custom
ACTIONS = {4: "bitwise_not"}


def original_cases():
    full = parent.cases()
    assert len(full) == 731
    rows = [row for row in full if "gradient" not in row
            and all(recipe["dtype"] == 1 for recipe in row["tensors"])]
    assert len(rows) == len({row["id"] for row in rows}) == 311
    assert all(row["actions"] == [1] and row["same_input"]
               and row["tensors"][0] == row["tensors"][1] for row in rows)
    return rows


def cases():
    original = original_cases()
    rows = copy.deepcopy(original)
    for row in rows:
        row["actions"] = [4]
    inverse = copy.deepcopy(rows)
    for row in inverse:
        row["actions"] = [1]
    assert inverse == original
    return rows
