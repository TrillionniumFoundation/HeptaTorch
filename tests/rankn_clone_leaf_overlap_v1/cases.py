"""Fixed overlapping direct leaves; no clone values or gradients are computed."""
import hashlib
import importlib.util
import itertools
import json
import math
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
ORIGINAL = ROOT / "tests/rankn_clone_autograd_v1/cases.py"


def canonical(value):
    return json.dumps(value, sort_keys=True, separators=(",", ":"), allow_nan=False).encode()


def digest(value):
    return hashlib.sha256(canonical(value)).hexdigest()


def cases():
    spec = importlib.util.spec_from_file_location("clone_overlap_original_literal_input_helpers", ORIGINAL)
    old = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(old)
    rows = []

    def append(rank, profile, tail, steps, storage=64, phase=0):
        shape = [1] * (rank - len(tail)) + list(tail)
        strides = [0 if i % 2 else 13 + i for i in range(rank - len(tail))] + list(steps)
        leaf = old.tensor(shape, strides, 2, storage, phase)
        for mode in (0, 1):
            rows.append(old.recipe("overlap-r%02d-%s-m%d" % (rank, profile, mode),
                                   leaf, [], mode, "direct-overlapping-leaf"))

    for rank in range(5, 65):
        append(rank, "zero-row", (3, 4), (0, 1), 32, rank)
        append(rank, "positive-overlap", (3, 3), (1, 1), 32, rank)
    profiles = (
        ("zero-column", (3, 4), (1, 0)),
        ("all-zero", (3, 4), (0, 0)),
        ("cross-axis-permuted-zero", (2, 3, 4), (1, 0, 2)),
        ("reverse-positive-overlap", (2, 3, 2), (2, 1, 1)),
        ("biaxial-overlap", (3, 3, 2), (1, 1, 0)),
        ("interleaved-overlap", (3, 3), (2, 2)),
        ("partial-overlap", (3, 4), (2, 1)),
        ("permuted-gapped-overlap", (3, 2, 3), (1, 10, 1)),
    )
    for rank in (5, 16, 64):
        for i, (profile, tail, strides) in enumerate(profiles):
            append(rank, profile, tail, strides, phase=rank+i)
    for rank in (5, 64):
        append(rank, "cap256-zero-row", (16, 16), (0, 1), phase=rank)
        append(rank, "cap256-positive-overlap", (16, 16), (1, 1), phase=rank+1)
        append(rank, "cap256-two-zero-axes", (2, 4, 32), (0, 0, 1), phase=rank+2)
    if len(rows) != 300 or len({row["id"] for row in rows}) != 300:
        raise ValueError("exact300 ordered unique overlapping direct-leaf cases")
    for row in rows:
        leaf = row["leaf"]
        count = math.prod(leaf["shape"])
        addresses = [leaf["offset"] + sum(i*s for i, s in zip(coords, leaf["strides"]))
                     for coords in itertools.product(*(range(n) for n in leaf["shape"]))]
        if not (0 < count <= 256 and len(addresses) == count and len(set(addresses)) < count
                and min(addresses) >= 0 and max(addresses) < leaf["storage_elements"]):
            raise ValueError("each literal new-domain input overlaps inside its complete original Storage")
    return rows


def coverage(rows):
    return dict(cases=len(rows), clone_calls=len(rows), backward_calls=4*len(rows),
                ranks=sorted({len(row["leaf"]["shape"]) for row in rows}),
                formats=sorted({row["format"] for row in rows}),
                maximum_leaf_elements=max(math.prod(row["leaf"]["shape"]) for row in rows),
                all_actual_outputs_required_from_fixed_Torch=True, expected_numeric_values_computed=False)
