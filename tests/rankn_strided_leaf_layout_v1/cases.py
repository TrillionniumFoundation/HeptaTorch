#!/usr/bin/env python3
"""Fixed112 independent leaf-layout diagnostics; no Torch or gradient model."""
import hashlib
import importlib.util
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
ORIGINAL = HERE.parent / "rankn_strided_autograd_v1/cases.py"
ORIGINAL_SHA256 = "5ede238052cd82660de3269ad05f57b4207c1071d40a91ecbe810726a240f368"
raw = ORIGINAL.read_bytes()
if hashlib.sha256(raw).hexdigest() != ORIGINAL_SHA256:
    raise ValueError("complete original2088 recipe helper")
spec = importlib.util.spec_from_file_location("strided_leaf_layout_original_fixtures", ORIGINAL)
original = importlib.util.module_from_spec(spec)
spec.loader.exec_module(original)
if ORIGINAL.read_bytes() != raw:
    raise ValueError("original fixture helper changed during import")

SCHEMA = "heptatorch.rankn-strided-autograd.leaf-layout.v1"
RANKS = (5, 64)
LAYOUTS = ("canonical", "positive-singletons", "first-singleton-zero", "all-singletons-zero")
PROFILES = (
    ("identity", (2, 3), (2, 3), (3, 1), 0),
    ("transpose", (2, 3), (3, 2), (1, 3), 0),
    ("outside-leaf-logical-span", (2, 3), (2, 3), (3, 1), -2),
    ("zero-row", (2, 3), (2, 3), (0, 1), 0),
    ("positive-overlap", (2, 3), (2, 3), (1, 1), 0),
    ("empty-view", (2, 3), (0, 3), (3, 1), 17),
    ("empty-leaf", (0, 3), (0, 3), (3, 1), 17),
)
canonical = original.canonical
digest = original.digest


def cases():
    rows = []
    for rank in RANKS:
        for layout in LAYOUTS:
            for name, leaf_tail, view_tail, strides, offset in PROFILES:
                for variant in range(2):
                    row = original.make_case(
                        f"leaf-layout-rank{rank:02d}-{layout}-{name}-v{variant}",
                        rank, rank, leaf_tail, view_tail, strides, offset, variant,
                        "independent-leaf-singleton-layout")
                    row["schema"] = SCHEMA
                    row["leaf_layout"] = layout
                    for axis, size in enumerate(row["leaf"]["shape"]):
                        if size == 1:
                            if layout == "positive-singletons":
                                row["leaf"]["strides"][axis] = 37 + 3 * axis
                            elif layout == "all-singletons-zero" or layout == "first-singleton-zero" and axis == 0:
                                row["leaf"]["strides"][axis] = 0
                    rows.append(row)
    if len(rows) != 112 or len({row["id"] for row in rows}) != 112:
        raise ValueError("fixed112 distinct complete population")
    if ORIGINAL.read_bytes() != raw:
        raise ValueError("complete original fixture source remains unchanged")
    return rows


if __name__ == "__main__":
    rows = cases()
    print(json.dumps(dict(schema=SCHEMA, cases=len(rows), population_sha256=digest(rows),
        leaf_layouts=list(LAYOUTS), ranks=list(RANKS), backward_calls=448,
        clear_calls=112, actual_torch_executed=False, native_executed=False,
        numerical_expected_values_computed=False), sort_keys=True))
