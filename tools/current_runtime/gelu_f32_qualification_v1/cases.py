#!/usr/bin/env python3
"""The unchanged original 5442 GELU specifications and explicit wire encodings."""
import hashlib
import importlib.util
import json
import math
from pathlib import Path
import struct

HERE = Path(__file__).resolve().parent
STUDY_SHA = '8218051a712594a3e4255a0c92b3574df573c908ccf679add29a245eaf1f3031'
ORIGINAL_CASES_SHA = 'f50308d04a4dfc66cc16160a1838eee55b71a1a02a9664f0275413fd3c777f11'
_study = None


def study():
    global _study
    if _study is None:
        path = HERE / 'reference_study.py'
        raw = path.read_bytes()
        assert hashlib.sha256(raw).hexdigest() == STUDY_SHA
        spec = importlib.util.spec_from_file_location('gelu_unchanged_original_reference_study', path)
        _study = importlib.util.module_from_spec(spec)
        exec(compile(raw, str(path), 'exec', dont_inherit=True, optimize=0), _study.__dict__)
    return _study


def digest(value):
    return hashlib.sha256(json.dumps(value, sort_keys=True, separators=(',', ':'),
                                     allow_nan=False).encode()).hexdigest()


def original_specifications():
    rows = study().specifications()
    raw = (json.dumps(rows, sort_keys=True, indent=2, allow_nan=False) + '\n').encode()
    assert len(rows) == 5442 and hashlib.sha256(raw).hexdigest() == ORIGINAL_CASES_SHA
    return rows


def storage(shape, strides, offset, pattern):
    size = math.prod(shape)
    extent = offset + 1 + (sum((n-1)*s for n, s in zip(shape, strides)) if size else 0)
    assert extent >= 1 and len(shape) == len(strides) and all(s >= 0 for s in strides)
    raw = b''.join(struct.pack('<I', pattern[i % len(pattern)]) for i in range(extent))
    return extent, raw.hex()


def encode(index, row):
    extent, raw = storage(row['shape'], row['strides'], row['offset'], row['input_words'])
    seed_extent, seed_raw = storage(row['shape'], row['seed_strides'], row['seed_offset'], row['seed_words'])
    mode = {'none': 0, 'tanh': 1, '': 2, 'NONE': 3, 'TANH': 4, 'bogus': 5}[row['approximate']]
    return dict(index=index, original_index=index, original=row, approximate=row['approximate'],
                wire_mode=mode, family=row['kind'], shape=row['shape'],
                input_strides=row['strides'], input_offset=row['offset'],
                root_shape=[extent], root_hex=raw, output_shape=row['shape'],
                seed_strides=row['seed_strides'], seed_offset=row['seed_offset'],
                seed_extent=seed_extent, seed_root_hex=seed_raw,
                direct_leaf=True, leaf_mode='view', requires_grad=True)


def cases():
    original = original_specifications()
    rows = [encode(i, row) for i, row in enumerate(original) if row['approximate'] in ('none', 'tanh')]
    assert len(rows) == 5430 and [r['index'] for r in rows] == list(range(5430))
    return rows


def rejection_cases():
    original = original_specifications()
    rows = []
    for original_index, row in enumerate(original):
        if row['approximate'] in ('none', 'tanh'):
            continue
        spec = encode(original_index, row)
        spec.update(index=len(rows), family='original-invalid-approximation', dtype=0,
                    expected_status=1, reference_parity_claimed=True)
        rows.append(spec)
    assert len(rows) == 12
    for approximate, mode in (('none', 0), ('tanh', 1)):
        for dtype, width in ((1, 1), (2, 8), (3, 8), (4, 8), (5, 2), (6, 2)):
            for shape in ([[]] if dtype == 3 else [[2], [0]]):
                rows.append(dict(index=len(rows), family='explicit-non-F32-boundary',
                    dtype=dtype, shape=shape, root_hex=bytes(width * math.prod(shape)).hex(),
                    approximate=approximate, wire_mode=mode, expected_status=7,
                    reference_parity_claimed=False))
    assert len(rows) == 34
    return rows


def summary(rows=None):
    rows = cases() if rows is None else rows
    return dict(cases=len(rows), first_backwards=len(rows), repeat_backwards=len(rows),
                actual_seeded_backward_transactions=2*len(rows), direct_leaf_cases=len(rows),
                strided_direct_leaf_cases=len(rows), ranks=sorted({len(r['shape']) for r in rows}),
                approximation_modes=sorted({r['approximate'] for r in rows}),
                families={name: sum(r['family'] == name for r in rows)
                          for name in sorted({r['family'] for r in rows})},
                rejection_cases=len(rejection_cases()), original_invalid_approximation_cases=12,
                explicit_non_F32_boundaries=22, original_reference_cases=5442)
