"""Independent finite view-chain/lifetime requests; no expected Torch outputs."""
import hashlib
import importlib.util
import json
from pathlib import Path

MAIN_CASES_SHA = "3b904c98c92fbc28c2849d8df8836b2e11ea3e42f67f6a8e365df37f441d3ea1"


def digest(value):
    return hashlib.sha256(json.dumps(value, sort_keys=True, separators=(",", ":")).encode()).hexdigest()


def cases():
    path = Path(__file__).with_name("cases.py")
    if hashlib.sha256(path.read_bytes()).hexdigest() != MAIN_CASES_SHA:
        raise AssertionError("frozen main view input pin")
    spec = importlib.util.spec_from_file_location("view_chain_frozen_inputs", path)
    inputs = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(inputs)
    rows = []
    for fixture in inputs.cases():
        recipe = fixture["input"]
        rank = len(recipe["shape"])
        if rank not in (0, 1, 4, 5, 64):
            continue
        first_dims = [0, rank - 1] if rank else [-1, 0]
        third_dims = [-1, 0] if rank else [0, -1]
        operations = [
            dict(name="transposed", parent="root", action=1, dims=first_dims),
            dict(name="permuted", parent="transposed", action=2, dims=list(reversed(range(rank)))),
            dict(name="identity", parent="transposed", action=2, dims=list(range(rank))),
            dict(name="descendant", parent="permuted", action=1, dims=third_dims),
            dict(name="survivor", parent="descendant", action=2, dims=list(range(rank))),
        ]
        fill = True if recipe["dtype"] == 1 else -7 if recipe["dtype"] == 2 else 0.75
        rows.append(dict(input=recipe, operations=operations, mutation=dict(target="permuted", method="fill_", scalar=fill),
                         first_release=["root", "transposed"], second_release=["permuted", "identity"],
                         final_release=["descendant", "survivor"]))
    if len(rows) != 208 or len({row["input"]["id"] for row in rows}) != 208:
        raise AssertionError("fixed chain fixture count")
    return rows
