"""Evaluate finite F64 reduction/binary DAGs using exact rational calculus.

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
        elif kind in ('sum', 'mean'):
            parent = node['parent']
            count = len(values[parent])
            assert kind == 'sum' or count > 0, 'finite mean requires nonempty input'
            shapes[name] = []
            values[name] = [sum(values[parent], Fraction(0)) / (count if kind == 'mean' else 1)]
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
        if kind in ('sum', 'mean'):
            parent = node['parent']
            count = len(values[parent])
            coefficient = Fraction(1, count) if kind == 'mean' else Fraction(1)
            if required[parent]:
                reached.add(parent)
                for index in range(count):
                    gradients[parent][index] += gradients[name][0] * coefficient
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

