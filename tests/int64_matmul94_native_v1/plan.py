#!/usr/bin/env python3
"""Literal Int64 matmul inputs only. This producer computes no expected matmul value."""
import argparse
import hashlib
import json
import math
from pathlib import Path

def pattern(count, salt=0):
    return [((i * 5 + salt) % 17) - 8 for i in range(count)]

def tensor(shape, dtype=2, salt=0, values=None, strides=None, offset=0, storage_count=None):
    shape = list(shape)
    count = math.prod(shape) if strides is None else storage_count
    value = dict(dtype=dtype, shape=shape, values=pattern(count, salt) if values is None else list(values), requires=0)
    assert len(value['values']) == count
    if strides is not None:
        value.update(strides=list(strides), offset=offset, storage_count=storage_count)
    return value

def plan():
    cases = []
    def add(name, a, b, error=0, reference=True):
        cases.append(dict(name=name, a=a, b=b, error=error, actual_reference=reference))
    for rank in range(1, 65):
        left = [3] if rank == 1 else [1] * (rank - 2) + [2, 3]
        right = [3] if rank == 1 else [1] * (rank - 2) + [3, 2]
        add('rank_%02d' % rank, tensor(left, salt=rank), tensor(right, salt=rank + 3))
    add('vector_matrix', tensor([3]), tensor([3, 2], salt=2))
    add('matrix_vector', tensor([2, 3]), tensor([3], salt=3))
    add('batch_vector', tensor([2, 2, 3]), tensor([3], salt=2))
    add('vector_batch', tensor([3]), tensor([2, 3, 2], salt=3))
    add('broadcast_two_axes_rank4', tensor([2, 1, 2, 3]), tensor([1, 3, 3, 2], salt=2))
    add('broadcast_two_axes_rank6', tensor([1, 2, 1, 1, 2, 3]), tensor([3, 1, 1, 1, 3, 2], salt=2))
    add('zero_inner_matrix', tensor([2, 0]), tensor([0, 3]))
    add('zero_inner_rank64', tensor([1] * 62 + [2, 0]), tensor([1] * 62 + [0, 3]))
    add('zero_rows', tensor([0, 3]), tensor([3, 2]))
    add('zero_columns', tensor([2, 3]), tensor([3, 0]))
    add('zero_batch', tensor([0, 2, 3]), tensor([1, 3, 2]))
    add('empty_dot', tensor([0]), tensor([0]))
    add('left_offset', tensor([2, 3], strides=[4, 1], offset=1, storage_count=9), tensor([3, 2], salt=2))
    add('right_transpose', tensor([2, 3]), tensor([3, 2], strides=[1, 3], storage_count=6, salt=2))
    shape = [1] * 59 + [2, 1, 2, 2, 3]
    add('zero_stride_rank64', tensor(shape, values=[-3], strides=[0] * 64, storage_count=1),
        tensor([1] * 62 + [3, 2], salt=2))
    add('signed_wrap_dot', tensor([4], values=[-(1 << 63), (1 << 63) - 1, 1 << 62, -1]),
        tensor([4], values=[-1, 2, 4, -(1 << 63)]))
    assert len(cases) == 80
    add('refuse_scalar_left', tensor([]), tensor([1, 1]), 2)
    add('refuse_scalar_right', tensor([1, 1]), tensor([]), 2)
    add('refuse_inner_dot', tensor([2]), tensor([3]), 2)
    add('refuse_inner_matrix', tensor([2, 3]), tensor([4, 2]), 2)
    add('refuse_batch_rank5', tensor([2, 1, 1, 2, 3]), tensor([3, 1, 1, 3, 2]), 2)
    add('refuse_batch_rank64', tensor([2] + [1] * 61 + [2, 3]), tensor([3] + [1] * 61 + [3, 2]), 2)
    for dtype in (0, 4, 5, 6):
        add('refuse_mixed_dtype_%d' % dtype, tensor([2, 3]), tensor([3, 2], dtype=dtype), 7)
    add('refuse_Bool', tensor([2, 2], dtype=1, values=[1, 0, 0, 1]), tensor([2, 2], dtype=1, values=[0, 1, 1, 0]), 7)
    add('refuse_UInt64', tensor([2, 2], dtype=3, values=[1, 2, 3, 4]), tensor([2, 2], dtype=3, values=[4, 3, 2, 1]), 7)
    add('refuse_contraction_work_cap', tensor([257, 257], values=[1], strides=[0, 0], storage_count=1),
        tensor([257, 257], values=[2], strides=[0, 0], storage_count=1), 2, False)
    add('refuse_output_count_cap', tensor([4097, 1], values=[1], strides=[0, 0], storage_count=1),
        tensor([1, 4097], values=[2], strides=[0, 0], storage_count=1), 2, False)
    assert len(cases) == len({r['name'] for r in cases}) == 94
    assert sum(r['error'] == 0 for r in cases) == 80
    assert sum(r['actual_reference'] for r in cases) == 92
    return dict(schema='heptatorch.int64-matmul94.literal-plan.v1', cases=cases, success_cases=80,
                refusal_cases=14, reference_cases=92, native_resource_cases=2,
                host_expected_matmul_values_computed=False)

def main():
    p = argparse.ArgumentParser(allow_abbrev=False)
    p.add_argument('--output', type=Path, required=True)
    p.add_argument('--reference-only', action='store_true')
    a = p.parse_args(); value = plan()
    if a.reference_only:
        value['cases'] = [r for r in value['cases'] if r['actual_reference']]
        value['refusal_cases'] = 12
        value['native_resource_cases'] = 0
        value['schema'] = 'heptatorch.int64-matmul92.actual-reference-literal-plan.v1'
    raw = (json.dumps(value, sort_keys=True, indent=2, allow_nan=False) + '\n').encode()
    with a.output.open('xb') as f: f.write(raw)
    print(json.dumps(dict(cases=len(value['cases']), bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())), flush=True)

if __name__ == '__main__': main()
