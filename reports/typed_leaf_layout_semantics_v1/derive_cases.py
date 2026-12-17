#!/usr/bin/env python3
"""Integer index mathematics only. Does not import or execute Torch or HIA."""
import hashlib
import itertools
import json
import math
import struct
from pathlib import Path

ROOT = Path(__file__).resolve().parent

def logical_indices(shape):
    return list(itertools.product(*(range(n) for n in shape)))

def offset(index, strides, base=0):
    return base + sum(i * s for i, s in zip(index, strides))

def contiguous(shape):
    strides = [0] * len(shape)
    running = 1
    for i in range(len(shape) - 1, -1, -1):
        strides[i] = running
        running *= max(shape[i], 1)
    return strides

def nonoverlapping_dense(shape, strides):
    # Fixed TensorImpl first short-circuits contiguous, including every empty
    # tensor. Remaining nonempty active dimensions follow Contiguity.h.
    if math.prod(shape) == 0:
        return True
    want = 1
    for d in sorted((d for d, n in enumerate(shape) if n > 1), key=lambda d: strides[d]):
        if strides[d] != want:
            return False
        want *= shape[d]
    return True

def physical(values, shape, strides):
    ix = logical_indices(shape)
    if not ix:
        return []
    positions = [offset(i, strides) for i in ix]
    result = [None] * (max(positions) + 1)
    for p, value in zip(positions, values):
        assert result[p] is None
        result[p] = value
    assert None not in result  # these proposed .grad layouts are dense
    return result

def bits(values):
    return {
        'float16': [struct.unpack('<H', struct.pack('<e', x))[0] for x in values],
        'bfloat16': [struct.unpack('<I', struct.pack('<f', x))[0] >> 16 for x in values],
    }

SPECS = [
    {'name':'rank2_transpose_dense', 'shape':[2,3], 'strides':[1,2], 'offset':1,
     'view_shape':[3,2], 'view_strides':[0,2], 'view_offset':1,
     'expected_view_grad':[9,12,0,0,0,0], 'expected_grad_strides':[1,2]},
    {'name':'rank3_permute_dense', 'shape':[2,2,3], 'strides':[1,6,2], 'offset':2,
     'view_shape':[3,2,1], 'view_strides':[0,6,2], 'view_offset':3,
     'expected_view_grad':[0,0,0,0,0,0,9,0,0,12,0,0], 'expected_grad_strides':[1,6,2]},
    {'name':'rank2_positive_holes', 'shape':[2,3], 'strides':[8,2], 'offset':1,
     'view_shape':[3,2], 'view_strides':[0,8], 'view_offset':3,
     'expected_view_grad':[0,9,0,0,12,0], 'expected_grad_strides':[3,1]},
    {'name':'rank3_positive_holes', 'shape':[2,2,3], 'strides':[20,8,2], 'offset':1,
     'view_shape':[3,2,1], 'view_strides':[0,20,2], 'view_offset':3,
     'expected_view_grad':[0,9,0,0,0,0,0,12,0,0,0,0], 'expected_grad_strides':[6,3,1]},
    {'name':'rank2_empty', 'shape':[0,3], 'strides':[7,2], 'offset':0,
     'view_shape':[0,3], 'view_strides':[7,2], 'view_offset':0,
     'expected_view_grad':[], 'expected_grad_strides':[7,2]},
    {'name':'rank3_empty', 'shape':[2,0,3], 'strides':[20,8,2], 'offset':0,
     'view_shape':[2,0,3], 'view_strides':[20,8,2], 'view_offset':0,
     'expected_view_grad':[], 'expected_grad_strides':[20,8,2]},
]

def derive(spec):
    shape, strides, base = spec['shape'], spec['strides'], spec['offset']
    ix = logical_indices(shape)
    addresses = [offset(i, strides, base) for i in ix]
    assert len(set(addresses)) == len(addresses)
    lookup = {p: k for k, p in enumerate(addresses)}
    view_ix = logical_indices(spec['view_shape'])
    view_addresses = [offset(i, spec['view_strides'], spec['view_offset']) for i in view_ix]
    assert set(view_addresses) <= set(addresses)
    seeds = list(range(1, len(view_ix) + 1))
    grad = [0] * len(ix)
    for address, seed in zip(view_addresses, seeds):
        grad[lookup[address]] += seed
    assert grad == spec['expected_view_grad']
    dense = nonoverlapping_dense(shape, strides)
    gs = strides if dense else contiguous(shape)
    assert gs == spec['expected_grad_strides']
    identity = list(range(1, len(ix) + 1))
    return {
        **spec,
        'logical_count':len(ix), 'source_dense_layout':dense,
        'source_visible_offsets_in_logical_order':addresses,
        'source_storage_minimum_elements':max(addresses) + 1 if addresses else 0,
        'source_relative_span_elements':max(addresses) - base + 1 if addresses else 0,
        'offset_to_logical_index':[
            {'offset':address, 'logical_index':list(index), 'rowmajor_index':k}
            for k, (address, index) in enumerate(zip(addresses, ix))],
        'view_offsets_in_logical_order':view_addresses,
        'view_seed_in_logical_order':seeds,
        'fresh_leaf_grad_shape':shape, 'fresh_leaf_grad_strides':gs,
        'fresh_leaf_grad_offset_in_these_constructed_cases':0,
        'fresh_leaf_grad_storage_elements_in_these_cases':len(ix),
        'fresh_view_grad_physical_values':physical(grad, shape, gs),
        'fresh_view_grad_logical_bits':bits(grad),
        'identity_clone_grad_logical_values':identity,
        'identity_clone_grad_physical_values':physical(identity, shape, gs),
        'identity_clone_grad_logical_bits':bits(identity),
        'same_seed_three_backward_logical_grad':[[n*x for x in grad] for n in (1,2,3)],
        'scope':'Pinned-source mathematical expectation, not a Torch or HIA execution result',
    }

def main():
    report = {
        'schema':'heptatorch.leaf-layout.mathematical-cases.v1',
        'status':'INTEGER_INDEX_DERIVATIONS_CHECKED_ONLY',
        'pytorch_commit':'d0f2af8b66b20da4baa50644c0cd3f887a2eae2e',
        'Torch_executed':False, 'HIA_executed':False,
        'assumptions':['Ordinary strided CPU Half/BF16 leaves, no sparse/nested/vmap/custom layouts.',
            'Default gradient layout enforcement; .grad starts None; create_graph=False.',
            'No user-preinitialized grad, hooks, or higher-order accumulation.',
            'Every nonempty view storage address belongs to the injective leaf visible set.',
            'All proposed integer gradient sums are exactly representable in both dtypes.',
            'Storage offset0 is derived for these cases, not a general gradient layout contract.'],
        'cases':[derive(x) for x in SPECS],
        'source_admission_sha256':hashlib.sha256((ROOT/'source-admission.json').read_bytes()).hexdigest(),
    }
    (ROOT/'derived-cases.json').write_text(json.dumps(report,sort_keys=True,indent=2)+'\n')
    print(json.dumps({'status':report['status'],'cases':len(report['cases']),
                      'Torch_executed':False,'HIA_executed':False},sort_keys=True))

if __name__ == '__main__':
    main()
