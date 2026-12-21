"""Freeze finite, ordinary depth-two examples using exact rational calculus.

This fixture generator knows mathematical add/sub/mul/div and right-aligned
broadcasting, not HIA descriptors, saved rows, or implementation branches.
No native process or PyTorch import is used.
"""
import argparse
from fractions import Fraction
import hashlib
import itertools
import json
import math
import os
from pathlib import Path
import struct


def indices(shape):
    return itertools.product(*(range(n) for n in shape))


def flat(shape, coordinate):
    index = 0
    for size, value in zip(shape, coordinate):
        index = index * size + value
    return index


def broadcast(left, right):
    rank = max(len(left), len(right))
    a, b = [1] * (rank-len(left)) + left, [1] * (rank-len(right)) + right
    return [x if x == y or y == 1 else y if x == 1 else (_ for _ in ()).throw(ValueError('shape'))
            for x, y in zip(a, b)]


def parent_index(shape, coordinate):
    coord = coordinate[len(coordinate)-len(shape):] if shape else ()
    return flat(shape, [0 if size == 1 else value for size, value in zip(shape, coord)])


def evaluate(nodes, target, seed):
    values, shapes, required, maps = {}, {}, {}, {}
    for node in nodes:
        name, kind = node['name'], node['kind']
        if kind == 'leaf':
            shapes[name] = node['shape']
            values[name] = list(map(Fraction, node['values']))
            required[name] = node['requires_grad']
            assert len(values[name]) == math.prod(shapes[name])
        elif kind == 'transpose':
            parent = node['parent']
            order = node['order']
            shape = [shapes[parent][axis] for axis in order]
            mapping = []
            for coordinate in indices(shape):
                original = [0] * len(shape)
                for axis, value in zip(order, coordinate):
                    original[axis] = value
                mapping.append(flat(shapes[parent], original))
            shapes[name], maps[name] = shape, mapping
            values[name] = [values[parent][index] for index in mapping]
            required[name] = required[parent]
        else:
            left, right = node['left'], node['right']
            shape = broadcast(shapes[left], shapes[right])
            mapping = [(parent_index(shapes[left], c), parent_index(shapes[right], c))
                       for c in indices(shape)]
            shapes[name], maps[name] = shape, mapping
            result = []
            for i, j in mapping:
                a, b = values[left][i], values[right][j]
                result.append({'add': lambda: a+b, 'sub': lambda: a-b,
                               'mul': lambda: a*b, 'div': lambda: a/b}[kind]())
            values[name], required[name] = result, required[left] or required[right]
    gradients = {name: [Fraction(0)] * len(value) for name, value in values.items()}
    gradients[target] = [Fraction(value) for value in seed]
    assert len(gradients[target]) == len(values[target])
    reached = {target}
    for node in reversed(nodes):
        name, kind = node['name'], node['kind']
        if name not in reached or not required[name] or kind == 'leaf':
            continue
        if kind == 'transpose':
            parent = node['parent']
            for g, index in zip(gradients[name], maps[name]):
                gradients[parent][index] += g
            reached.add(parent)
            continue
        left, right = node['left'], node['right']
        if required[left]:
            reached.add(left)
        if required[right]:
            reached.add(right)
        for g, (i, j) in zip(gradients[name], maps[name]):
            a, b = values[left][i], values[right][j]
            da, db = {'add': lambda: (1, 1), 'sub': lambda: (1, -1),
                      'mul': lambda: (b, a), 'div': lambda: (1/b, -a/(b*b))}[kind]()
            if required[left]:
                gradients[left][i] += g*da
            if required[right]:
                gradients[right][j] += g*db
    def packed(data):
        return {'values': [float(x) for x in data],
                'rational': [str(x) for x in data],
                'raw_f64_hex': b''.join(struct.pack('<d', float(x)) for x in data).hex()}
    return {name: {'shape': shape, 'requires_grad': required[name], 'value': packed(values[name]),
                   'gradient': packed(gradients[name]) if name in reached and required[name] else None}
            for name, shape in shapes.items()}


def leaf(name, values, shape=None, requires=True):
    return {'name': name, 'kind': 'leaf', 'values': values,
            'shape': [len(values)] if shape is None else shape, 'requires_grad': requires}


def binary(name, kind, left, right):
    return {'name': name, 'kind': kind, 'left': left, 'right': right}


def main():
    p = argparse.ArgumentParser(allow_abbrev=False)
    p.add_argument('--output', type=Path, required=True)
    a = p.parse_args()
    cases = []
    base = [leaf('x', [4, 8]), leaf('w', [2, 4]), leaf('z', [2, 4])]
    def add(name, nodes, seed=None, mode='normal', **options):
        target = options.pop('target', 'y')
        if seed is None:
            seed = [1, 2]
        row = {'id': name, 'nodes': nodes, 'target': target, 'seed': seed,
               'mode': mode, 'retain_nodes': [], **options}
        row['expected'] = evaluate(nodes, target, seed)
        if mode == 'freed_inner':
            row['expected_before_refusal'] = evaluate(nodes, 'h', [1, 1])
        cases.append(row)
    for inner, outer in itertools.product(('add', 'sub', 'mul', 'div'), repeat=2):
        add('chain_' + inner + '_' + outer,
            base + [binary('h', inner, 'x', 'w'), binary('y', outer, 'h', 'z')])
    for outer in ('sub', 'div'):
        add('right_nested_' + outer, base + [binary('h', 'mul', 'x', 'w'), binary('y', outer, 'z', 'h')])
    add('shared_inner', base + [binary('h', 'mul', 'x', 'w'), binary('y', 'mul', 'h', 'h')],
        retain_nodes=['h', 'y'])
    for outer in ('add', 'mul'):
        add('shared_leaf_two_branches_' + outer,
            base + [binary('h', 'mul', 'x', 'w'), binary('k', 'div', 'x', 'z'), binary('y', outer, 'h', 'k')])
    add('same_leaf_inner', base + [binary('h', 'mul', 'x', 'x'), binary('y', 'mul', 'h', 'z')])
    broad = [leaf('x', [2, 4], [2, 1]), leaf('w', [1, 2, 4], [1, 3]), leaf('z', [2, 4, 8], [3]),
             binary('h', 'mul', 'x', 'w')]
    add('broadcast_nested_left', broad + [binary('y', 'mul', 'h', 'z')], seed=[1, 2, 3, 4, 5, 6])
    add('broadcast_nested_right', broad + [binary('y', 'div', 'z', 'h')], seed=[1, 2, 3, 4, 5, 6])
    add('transpose_leaf', [leaf('x', [1, 2, 4, 8, 16, 32], [2, 3]),
                          {'name': 't', 'kind': 'transpose', 'parent': 'x', 'order': [1, 0]},
                          leaf('w', [2, 4, 2, 4, 2, 4], [3, 2]), leaf('z', [2, 4]),
                          binary('h', 'mul', 't', 'w'), binary('y', 'mul', 'h', 'z')],
        seed=[1, 2, 3, 4, 5, 6])
    add('empty_broadcast', [leaf('x', [], [0, 2]), leaf('w', [2, 4], [1, 2]), leaf('z', [2], []),
                            binary('h', 'mul', 'x', 'w'), binary('y', 'mul', 'h', 'z')], seed=[])
    add('scalar_implicit', [leaf('x', [4], []), leaf('w', [2], []), leaf('z', [4], []),
                            binary('h', 'mul', 'x', 'w'), binary('y', 'div', 'h', 'z')],
        seed=[1], mode='implicit')
    add('constant_edges', [leaf('x', [4, 8]), leaf('w', [2, 4], requires=False),
                           leaf('z', [2, 4], requires=False), binary('h', 'mul', 'x', 'w'),
                           binary('y', 'mul', 'h', 'z')])
    add('constant_left_div', [*base[:2], leaf('z', [2, 4], requires=False),
                             binary('h', 'mul', 'x', 'w'), binary('y', 'div', 'z', 'h')])
    add('rank4', [leaf('x', [1, 2, 4, 8], [1, 2, 1, 2]), leaf('w', [2, 4], [2]),
                  leaf('z', [2], []), binary('h', 'mul', 'x', 'w'), binary('y', 'div', 'h', 'z')],
        seed=[1, 2, 3, 4])
    graph = base + [binary('h', 'mul', 'x', 'w'), binary('y', 'mul', 'h', 'z')]
    add('sum_backward', graph, seed=[1, 1], mode='sum')
    add('mean_backward', graph, seed=['1/2', '1/2'], mode='mean')
    add('retained_repeated_backward', graph, mode='repeat', retain_nodes=['h', 'y'],
        expected_refusal_status=5)
    add('release_inner_before_backward', graph, mode='release_inner')
    add('release_leaf_and_inner_before_backward', graph, mode='release_leaf_inner')
    add('release_output_first', graph, mode='release_order', release_order=['y', 'h', 'z', 'w', 'x'])
    add('release_ancestors_first', graph, mode='release_order', release_order=['x', 'w', 'h', 'z', 'y'])
    add('seed_shape_refusal', graph, mode='seed_error', expected_refusal_status=2)
    add('third_layer_refusal', graph, mode='third_layer', expected_refusal_status=5)
    add('freed_inner_saved_refusal', graph, mode='freed_inner', retain_nodes=['y'], expected_refusal_status=5)
    for op in ('add', 'sub', 'mul', 'div'):
        add('unchanged_single_' + op, base[:2] + [binary('y', op, 'x', 'w')])
    assert len(cases) == 44 and len({x['id'] for x in cases}) == len(cases)
    fixture = {'schema': 'heptatorch.f64-binary.depth2-fixture.v1', 'cases': cases,
               'case_count': len(cases), 'dtype': 'float64', 'rtol': 1e-13, 'atol': 1e-13,
               'reference': 'exact rational finite arithmetic and chain rule; independent of HIA',
               'torch_reference': 'separate frozen ModuleList Torch56 observations',
               'source33_qualified': False, 'original35_qualified': False}
    raw = (json.dumps(fixture, indent=2, sort_keys=True, allow_nan=False) + '\n').encode()
    a.output.parent.mkdir(parents=True, exist_ok=True)
    with a.output.open('xb') as f:
        f.write(raw); f.flush(); os.fsync(f.fileno())
    print(json.dumps({'cases': len(cases), 'bytes': len(raw), 'sha256': hashlib.sha256(raw).hexdigest()}))


if __name__ == '__main__':
    main()
