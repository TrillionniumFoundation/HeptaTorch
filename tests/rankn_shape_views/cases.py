"""Frozen singleton-axis inputs and requests; no HIA-dependent expectations."""
import hashlib
import importlib.util
import json
from pathlib import Path

VIEWS = Path(__file__).resolve().parents[1] / "rankn_views/cases.py"
VIEWS_SHA = "3b904c98c92fbc28c2849d8df8836b2e11ea3e42f67f6a8e365df37f441d3ea1"
assert hashlib.sha256(VIEWS.read_bytes()).hexdigest() == VIEWS_SHA
spec = importlib.util.spec_from_file_location("shape_views_existing_inputs", VIEWS)
views = importlib.util.module_from_spec(spec)
spec.loader.exec_module(views)
DTYPES = views.DTYPES


def digest(value):
    return hashlib.sha256(json.dumps(value, sort_keys=True, separators=(",", ":")).encode()).hexdigest()


def operations(shape):
    rank = len(shape)
    rows, seen = [], set()
    def add(action, dims):
        key = action, tuple(dims)
        if key not in seen:
            seen.add(key)
            rows.append(dict(action=action, dims=list(dims)))
    for axis in (range(rank + 1) if rank < 64 else ()):
        add(1, [axis])
    for axis in (sorted({0, rank // 2, rank}) if rank < 64 else ()):
        add(1, [axis - rank - 1])
    for axis in ((rank + 1, -rank - 2) if rank < 64 else ()):
        add(1, [axis])
    add(2, [])
    axes = list(range(rank)) if rank else [0]
    for axis in axes:
        add(3, [axis])
    for axis in sorted({0, max(rank - 1, 0), rank // 2}):
        add(3, [axis - max(rank, 1)])
    for axis in (max(rank, 1), -max(rank, 1) - 1):
        add(3, [axis])
    canonical = list(range(rank))
    nonunit = [i for i, size in enumerate(shape) if size != 1]
    units = [i for i, size in enumerate(shape) if size == 1]
    for dimensions in ([], canonical, canonical[::-1], [i - rank for i in canonical],
                       units, nonunit, units[::-1], canonical[::2], canonical[1::2],
                       sorted({0, rank // 2, rank - 1}) if rank else [0]):
        add(4, dimensions)
    for axis in sorted({0, max(rank - 1, 0), rank // 2}):
        add(4, [axis])
        add(4, [axis - max(rank, 1)])
        add(4, [axis, axis])
        add(4, [axis, axis - max(rank, 1)])
    for axis in (max(rank, 1), -max(rank, 1) - 1):
        add(4, [axis])
        add(4, [0, axis])
    return rows


def cases():
    # Ordinary bounded layouts only. Large-empty/overflow probes are excluded;
    # rank64 is qualified for squeeze, while unsqueeze outputs stay <=64.
    inputs = [row["input"] for row in views.cases()
              if all(0 <= value <= 4096 for value in row["input"]["shape"]
                     + row["input"]["strides"] + [row["input"]["offset"], row["input"]["storage_elements"]])]
    assert len({row["id"] for row in inputs}) == len(inputs)
    assert {len(row["shape"]) for row in inputs} == set(range(65))
    assert {row["dtype"] for row in inputs} == set(DTYPES)
    return [dict(input=row, operations=operations(row["shape"])) for row in inputs]
