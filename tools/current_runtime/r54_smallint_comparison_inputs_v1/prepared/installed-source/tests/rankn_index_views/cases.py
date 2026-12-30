"""Frozen indexing inputs; expected geometry/errors come from actual Torch."""
import hashlib
import importlib.util
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
VIEWS = HERE.parent / 'rankn_views/cases.py'
VIEWS_SHA = '3b904c98c92fbc28c2849d8df8836b2e11ea3e42f67f6a8e365df37f441d3ea1'
assert hashlib.sha256(VIEWS.read_bytes()).hexdigest() == VIEWS_SHA
spec = importlib.util.spec_from_file_location('index_view_existing_inputs', VIEWS)
views = importlib.util.module_from_spec(spec)
spec.loader.exec_module(views)
DTYPES = views.DTYPES
MAX, MIN = (1 << 63) - 1, -(1 << 63)

def digest(value):
    return hashlib.sha256(json.dumps(value, sort_keys=True, separators=(',', ':')).encode()).hexdigest()

def operations(shape):
    rank = len(shape)
    rows, seen = [], set()
    def add(action, dim, *arguments):
        key = (action, dim, *arguments)
        if key not in seen:
            seen.add(key)
            rows.append(dict(action=action, dims=[dim, *arguments]))
    axes = sorted({0, rank // 2, rank - 1}) if rank else [0]
    for dim in axes:
        size = shape[dim] if rank else 0
        for index in (-size - 1, -size, -1, 0, size - 1, size, MIN, MAX):
            add(1, dim, index)
        for start, length in ((0, size), (0, 0), (size, 0), (-size, size), (-1, 1),
                              (size + 1, 0), (0, -1), (0, size + 1), (MIN, 0), (0, MAX)):
            add(2, dim, start, length)
        for start, end, step in ((0, MAX, 1), (1, MAX, 2), (-2, MAX, 1), (0, -1, 1),
                                 (size, size, 1), (MIN, MAX, 1), (MAX, MIN, 1),
                                 (0, MAX, 0), (0, MAX, -1), (0, MAX, 3), (0, MAX, MAX)):
            add(3, dim, start, end, step)
        if rank:
            add(1, dim - rank, -1)
            add(2, dim - rank, 0, size)
            add(3, dim - rank, 0, MAX, 1)
    for dim in (rank, -rank - 1, MIN, MAX):
        add(1, dim, 0)
        add(2, dim, 0, 0)
        add(3, dim, 0, MAX, 1)
    return rows

def cases():
    rows = [dict(input=row['input'], operations=operations(row['input']['shape'])) for row in views.cases()]
    assert len(rows) == 1732 and len({row['input']['id'] for row in rows}) == len(rows)
    return rows
