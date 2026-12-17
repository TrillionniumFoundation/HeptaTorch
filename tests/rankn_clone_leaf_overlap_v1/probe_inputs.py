"""Small pre-implementation overlap counterexamples; no expected outputs."""
import hashlib
import importlib.util
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
ORIGINAL = ROOT / "tests/rankn_clone_autograd_v1/cases.py"


def canonical(value):
    return json.dumps(value, sort_keys=True, separators=(",", ":"), allow_nan=False).encode()


def digest(value):
    return hashlib.sha256(canonical(value)).hexdigest()


def cases():
    spec = importlib.util.spec_from_file_location("overlap_original_input_recipes", ORIGINAL)
    old = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(old)
    rows = []
    for rank in (5, 64):
        for profile, tail, strides in (("zero-row", (3, 4), (0, 1)),
                                       ("positive-overlap", (3, 3), (1, 1))):
            shape = [1] * (rank - 2) + list(tail)
            steps = [0 if i % 2 else 13 + i for i in range(rank - 2)] + list(strides)
            leaf = old.tensor(shape, steps, 2, 32, phase=rank)
            for mode in (0, 1):
                rows.append(old.recipe("overlap-r%02d-%s-m%d" % (rank, profile, mode),
                                       leaf, [], mode, "direct-overlapping-leaf"))
    if len(rows) != 8 or len({row["id"] for row in rows}) != 8:
        raise ValueError("exact eight independent pre-implementation counterexamples")
    return rows
