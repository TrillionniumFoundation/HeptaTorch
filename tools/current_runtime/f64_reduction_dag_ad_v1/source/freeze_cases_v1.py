"""Freeze ordinary scalar reductions within a bounded F64 binary DAG.

Expected values and derivatives come only from exact rational arithmetic.
No HeptaTorch process, HIA evaluator, or PyTorch module is imported here.
"""
import argparse
import hashlib
import importlib.util
import itertools
import json
import math
import os
from pathlib import Path

REFERENCE = '72fab9613bd272d2aac76d6a8275e214b7e2b417313eda41adbedba3d7da431e'


def save(path, obj):
    raw = (json.dumps(obj, indent=2, sort_keys=True, allow_nan=False) + '\n').encode()
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open('xb') as f:
        f.write(raw); f.flush(); os.fsync(f.fileno())
    return {'bytes': len(raw), 'sha256': hashlib.sha256(raw).hexdigest()}


def cstrides(shape):
    stride, result = 1, []
    for size in reversed(shape):
        result.append(stride)
        stride *= max(size, 1)
    return list(reversed(result))


def main():
    p = argparse.ArgumentParser(allow_abbrev=False)
    p.add_argument('--output', type=Path, required=True)
    a = p.parse_args()
    reference = Path(__file__).with_name('fraction_reference_v1.py')
    assert hashlib.sha256(reference.read_bytes()).hexdigest() == REFERENCE
    spec = importlib.util.spec_from_file_location('independent_fraction_reference', reference)
    ref = importlib.util.module_from_spec(spec); spec.loader.exec_module(ref)
    leaf, binary = ref.leaf, ref.binary
    reduction = lambda name, kind, parent: {'name': name, 'kind': kind, 'parent': parent}
    cases = []

    def add(name, nodes, seed=None, target='y', mode='normal', **options):
        row = {'id': name, 'nodes': nodes, 'target': target, 'mode': mode,
               'retain_nodes': [], **options}
        if mode == 'unsupported_empty_mean':
            row.update(seed=[], expected=None)
        else:
            if seed is None:
                probe = ref.evaluate(nodes, target, [1])
                assert probe[target]['shape'] == []
                seed = [1]
            row['seed'] = seed
            row['expected'] = ref.evaluate(nodes, target, seed)
            for node in nodes:
                item = row['expected'][node['name']]
                item['strides'] = cstrides(item['shape'])
                if node['kind'] == 'transpose':
                    parent = row['expected'][node['parent']]
                    item['strides'] = [parent['strides'][i] for i in node['order']]
                item['gradient_strides'] = cstrides(item['shape'])
                item['storage_offset'] = 0
                item['is_leaf'] = node['kind'] == 'leaf' or not item['requires_grad']
            if mode == 'freed_saved':
                row['expected_before_refusal'] = ref.evaluate(nodes, row['consume_node'], row['consume_seed'])
                for key, item in row['expected_before_refusal'].items():
                    for field in ('strides', 'gradient_strides', 'storage_offset', 'is_leaf'):
                        item[field] = row['expected'][key][field]
        cases.append(row)

    # Each noncommutative operand position is independent; all four VJPs are used.
    for kind, operation, side in itertools.product(('sum', 'mean'), ('add', 'sub', 'mul', 'div'), ('left', 'right')):
        nodes = [leaf('x', [2, 4, 6, 8], [2, 2]), leaf('w', [2, 4], [2]), reduction('r', kind, 'x')]
        nodes += [binary('y', operation, 'r' if side == 'left' else 'w', 'w' if side == 'left' else 'r')]
        add(kind + '_' + operation + '_' + side, nodes, seed=[1, 2], retain_nodes=['r', 'y'])

    # Reductions can consume a prior binary graph and then feed another operation.
    for kind, inner in itertools.product(('sum', 'mean'), ('add', 'sub', 'mul', 'div')):
        nodes = [leaf('x', [4, 8, 16, 32], [2, 2]), leaf('w', [2, 4], [2]),
                 leaf('z', [2, 4], [2]), binary('h', inner, 'x', 'w'), reduction('r', kind, 'h'),
                 binary('y', 'mul', 'r', 'z')]
        add(kind + '_after_' + inner, nodes, seed=[1, 2], retain_nodes=['h', 'r', 'y'])

    for first, second in itertools.product(('sum', 'mean'), repeat=2):
        nodes = [leaf('x', [2, 4, 6, 8], [2, 2]), leaf('w', [2, 4], [2]),
                 reduction('a', first, 'x'), binary('h', 'mul', 'a', 'w'),
                 reduction('b', second, 'h'), binary('y', 'div', 'b', 'a')]
        add('mixed_' + first + '_' + second, nodes, retain_nodes=['a', 'h', 'b', 'y'])

    for kind in ('sum', 'mean'):
        base = [leaf('x', [2, 4, 6, 8], [2, 2]), reduction('r', kind, 'x')]
        add(kind + '_shared_same_parent', base + [binary('y', 'mul', 'r', 'r')], retain_nodes=['r', 'y'])
        add(kind + '_shared_diamond', base + [leaf('w', [2, 4], [2]), leaf('z', [4, 8], [2]),
            binary('a', 'mul', 'r', 'w'), binary('b', 'div', 'z', 'r'), binary('y', 'add', 'a', 'b')],
            seed=[1, 2], retain_nodes=['r', 'a', 'b', 'y'])
        add(kind + '_transpose_input', [leaf('x', [1, 2, 4, 8, 16, 32], [2, 3]),
            {'name': 't', 'kind': 'transpose', 'parent': 'x', 'order': [1, 0]},
            reduction('r', kind, 't'), leaf('w', [2, 4], [2]), binary('y', 'mul', 'r', 'w')],
            seed=[1, 2], retain_nodes=['r', 'y'])
        add(kind + '_rank4', [leaf('x', [1, 2, 4, 8, 16, 32, 64, 128], [2, 1, 2, 2]),
            reduction('r', kind, 'x'), leaf('w', [2, 4], [1, 1, 1, 2]), binary('y', 'div', 'r', 'w')],
            seed=[1, 2], retain_nodes=['r', 'y'])
        add(kind + '_scalar_implicit', [leaf('x', [8], []), reduction('r', kind, 'x'),
            leaf('w', [4], []), binary('y', 'div', 'r', 'w')], mode='implicit', retain_nodes=['r', 'y'])
        add(kind + '_noad_reduction_constant', [leaf('x', [2, 4], [2], False), reduction('r', kind, 'x'),
            leaf('w', [4, 8], [2]), binary('y', 'mul', 'r', 'w')], seed=[1, 2], retain_nodes=['y'])
        add(kind + '_broadcast_before_after', [leaf('x', [2, 4], [2, 1]), leaf('w', [1, 2, 4], [1, 3]),
            binary('h', 'mul', 'x', 'w'), reduction('r', kind, 'h'),
            leaf('z', [2, 4, 8], [1, 3]), binary('y', 'mul', 'r', 'z')],
            seed=[1, 2, 3], retain_nodes=['h', 'r', 'y'])

    for shape in ([0], [0, 2], [2, 0, 3], [0, 1, 2, 3]):
        name = '_'.join(map(str, shape))
        add('sum_empty_' + name, [leaf('x', [], list(shape)), reduction('r', 'sum', 'x'),
            leaf('w', [2, 4], [2]), binary('y', 'add', 'r', 'w')], seed=[1, 2], retain_nodes=['r', 'y'])
    add('sum_empty_broadcast_output', [leaf('x', [2, 4], [2]), reduction('r', 'sum', 'x'),
        leaf('w', [], [0, 2]), binary('y', 'mul', 'r', 'w')], seed=[], retain_nodes=['r', 'y'])

    graph = [leaf('x', [2, 4, 6, 8], [2, 2]), leaf('w', [2, 4], [2]),
             binary('h', 'mul', 'x', 'w'), reduction('r', 'mean', 'h'), binary('y', 'mul', 'r', 'w')]
    add('retained_repeated_backward', graph, seed=[1, 2], mode='repeat',
        retain_nodes=['h', 'r', 'y'], expected_refusal_status=5)
    no_saved = [leaf('x', [2, 4, 6, 8], [2, 2]), leaf('w', [2, 4], [2]),
                reduction('r', 'sum', 'x'), binary('y', 'add', 'r', 'w')]
    add('repeat_without_saved', no_saved, seed=[1, 2], mode='repeat_nosaved', retain_nodes=['r', 'y'])
    add('wrong_seed_preflight', graph, seed=[1, 2], mode='seed_error', retain_nodes=['h', 'r', 'y'],
        expected_refusal_status=2)
    add('freed_ancestor_saved_preflight', graph, seed=[1, 2], mode='freed_saved',
        consume_node='h', consume_seed=[1, 1, 1, 1], retain_nodes=['h', 'r', 'y'], expected_refusal_status=5)
    for released in (['r'], ['h', 'r'], ['x', 'h', 'r']):
        add('release_' + '_'.join(released), graph, seed=[1, 2], mode='release_many',
            release_names=released, retain_nodes=['y'])
    for order in (['y', 'r', 'h', 'w', 'x'], ['x', 'w', 'h', 'r', 'y']):
        add('release_order_' + order[0], graph, seed=[1, 2], mode='release_order', release_order=order)
    add('slot_reuse_between_nodes', graph, seed=[1, 2], reuse_between_nodes=2, retain_nodes=['r', 'y'])
    add('slot_reuse_after_release', graph, seed=[1, 2], mode='release_many', release_names=['h', 'r'],
        reuse_after_release=3, retain_nodes=['y'])
    add('stale_saved_constant_preflight', [leaf('x', [2, 4], [2]), reduction('r', 'sum', 'x'),
        leaf('c', [2, 4], [2], False), binary('y', 'mul', 'r', 'c')], seed=[1, 2],
        mode='stale_saved', mutate_node='c', mutate_value=9, retain_nodes=['r', 'y'], expected_refusal_status=6)
    for kind in ('sum', 'mean'):
        nodes = [leaf('x', [2, 4], [2]), leaf('c', [2], [], False)]
        parent = 'x'
        for index in range(1, 17):
            name = 'y' if index == 16 else 'n' + str(index)
            nodes.append(reduction(name, kind, parent) if index % 2 else binary(name, 'add', parent, 'c'))
            parent = name
        add('sixteen_mixed_' + kind, nodes, mode='capacity', capacity_rhs='c',
            expected_refusal_status=5, retain_nodes=['n1', 'n15', 'y'])

    # The new worklist extension intentionally requires a nonempty mean input.
    # Existing standalone mean([]) remains unchanged; its further binary use is bounded.
    for operation in ('add', 'sub', 'mul', 'div'):
        add('empty_mean_binary_refusal_' + operation,
            [leaf('x', [], [0, 2]), reduction('r', 'mean', 'x'), leaf('w', [2, 4], [2])],
            target='r', mode='unsupported_empty_mean', operation=operation,
            refusal_left='r', refusal_right='w', expected_refusal_status=5)

    assert len({c['id'] for c in cases}) == len(cases)
    fixture = {'schema': 'heptatorch.f64-reduction-dag.fixture.v1', 'cases': cases, 'case_count': len(cases),
        'dtype': 'float64', 'rtol': 1e-13, 'atol': 1e-13,
        'reference': 'Exact rational all-element sum/mean, binary arithmetic, broadcasting and reverse chain rule.',
        'reference_sha256': REFERENCE,
        'scope': 'no axis/tuple reduction; tracked sum and nonempty mean inside a binary-root graph; at most 16 worklist nodes',
        'gradient_layout': 'contiguous leaves and retained nonleaves; transpose parent gradient returns to original contiguous leaf',
        'torch_executed': False, 'source33_qualified': False, 'original35_qualified': False}
    pin = save(a.output, fixture)
    print(json.dumps({'cases': len(cases), **pin}), flush=True)


if __name__ == '__main__':
    main()
