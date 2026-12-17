#!/usr/bin/env python3
"""Emit the complete bounded leaf-layout HIA bodies; never execute HIA/Torch."""
from __future__ import annotations
import argparse
from pathlib import Path
import json


class Function:
    def __init__(self, name, parameters):
        self.name = name
        self.parameters = parameters
        self.lines = [f'fn {name}({self.signature(parameters)}) -> (u64) effects(read,write,trap) entry(start)']
        self.number = 0

    @staticmethod
    def signature(parameters):
        return ','.join(f'{name}:{kind}' for name, kind in parameters)

    def block(self, label, names):
        parameters = [(name if label == 'start' else label + '_' + name,
                       'mutbuf' if name == 's' else 'u64') for name in names]
        self.lines.append(f'block {label}({self.signature(parameters)})')
        return {name: value for name, (value, _) in zip(names, parameters)}

    def op(self, operation, arguments=(), kind='u64', attributes=None):
        self.number += 1
        result = f'v{self.number}'
        suffix = '' if attributes is None else ' ' + json.dumps(attributes, separators=(',', ':'))
        self.lines.append(f'  {result}:{kind} = {operation}({",".join(arguments)}){suffix}')
        return result

    def const(self, value):
        return self.op('const', attributes={'value': value})

    def call(self, name, *arguments):
        return self.op('call', arguments, attributes={'function': name})

    def read(self, state, pointer, offset=0):
        address = pointer if offset == 0 else self.op('int.add.wrap', (pointer, self.const(offset)))
        return self.call('getw', state, address)

    def field(self, state, node, offset=0):
        return self.read(state, self.call('dptr', state, node), offset)

    def write(self, state, pointer, value, offset=0):
        address = pointer if offset == 0 else self.op('int.add.wrap', (pointer, self.const(offset)))
        return self.call('putw', state, address, value)

    def compare(self, operation, left, right):
        return self.op('compare.' + operation, (left, right), 'bool')

    def both(self, *conditions):
        result = conditions[0]
        for condition in conditions[1:]:
            result = self.op('bool.and', (result, condition), 'bool')
        return result

    def either(self, left, right):
        return self.op('bool.or', (left, right), 'bool')

    def branch(self, condition, yes, yes_arguments, no, no_arguments=()):
        self.lines.append(f'  branch {condition} {yes}({",".join(yes_arguments)}) {no}({",".join(no_arguments)})')

    def jump(self, label, *arguments):
        self.lines.append(f'  jump {label}({",".join(arguments)})')

    def ret(self, value):
        self.lines.append(f'  ret({value})')

    def constant_return(self, label, value):
        self.block(label, [])
        self.ret(self.const(value))

    def finish(self):
        return '\n'.join([*self.lines, 'end', ''])


def values(parameters, names):
    return [parameters[name] for name in names]


def fn(name, names):
    return Function(name, [(name, 'mutbuf' if name == 's' else 'u64') for name in names])


def selected():
    e = fn('leaflayout2849_selected', ['s', 'node'])
    p = e.block('start', ['s', 'node'])
    header = e.call('typedclone2711_header', p['s'], p['node'])
    e.branch(e.compare('eq', header, e.const(1)), 'inspect', values(p, ['s', 'node']), 'no')
    p = e.block('inspect', ['s', 'node'])
    count = e.field(p['s'], p['node'], 8)
    contiguous = e.call('strided60015_contiguous', p['s'], p['node'])
    choice = e.either(e.compare('eq', count, e.const(0)), e.compare('ne', contiguous, e.const(1)))
    e.ret(e.op('select', (choice, e.const(1), e.const(0))))
    e.constant_return('no', 0)
    return e.finish()


def geometry():
    e = fn('leaflayout2849_geometry', ['s', 'node'])
    p = e.block('start', ['s', 'node'])
    dtype = e.call('tensor_dtype', p['s'], p['node'])
    typed = e.either(e.compare('eq', dtype, e.const(5)), e.compare('eq', dtype, e.const(6)))
    e.branch(typed, 'typed', values(p, ['s', 'node']), 'original', values(p, ['s', 'node']))
    p = e.block('original', ['s', 'node'])
    e.ret(e.call('u1555_rankn_typed_view_vjp_base_contiguous', p['s'], p['node']))
    p = e.block('typed', ['s', 'node'])
    rank = e.field(p['s'], p['node'])
    count = e.field(p['s'], p['node'], 8)
    bounded = e.both(e.compare('le', rank, e.const(64)), e.compare('le', count, e.const(262144)))
    e.branch(bounded, 'empty', [p['s'], p['node'], count], 'no')
    p = e.block('empty', ['s', 'node', 'count'])
    e.branch(e.compare('eq', p['count'], e.const(0)), 'yes', [], 'nonempty', values(p, ['s', 'node']))
    p = e.block('nonempty', ['s', 'node'])
    e.ret(e.call('leaflayout2849_nonoverlap', p['s'], p['node']))
    e.constant_return('yes', 1)
    e.constant_return('no', 0)
    return e.finish()


def dense():
    e = fn('leaflayout2849_dense', ['s', 'node'])
    p = e.block('start', ['s', 'node'])
    valid = e.call('leaflayout2849_geometry', p['s'], p['node'])
    e.branch(e.compare('eq', valid, e.const(1)), 'inspect', values(p, ['s', 'node']), 'no')
    p = e.block('inspect', ['s', 'node'])
    count = e.field(p['s'], p['node'], 8)
    e.branch(e.compare('eq', count, e.const(0)), 'yes', [], 'prepare', [p['s'], p['node'], count])
    p = e.block('prepare', ['s', 'node', 'count'])
    rank = e.field(p['s'], p['node'])
    shape = e.call('rankn_shape_base', p['s'], p['node'])
    strides = e.call('rankn_stride_base', p['s'], p['node'])
    names = ['s', 'rank', 'shape', 'strides', 'count', 'axis', 'span']
    e.jump('loop', p['s'], rank, shape, strides, p['count'], e.const(0), e.const(1))
    p = e.block('loop', names)
    e.branch(e.compare('lt', p['axis'], p['rank']), 'axis', values(p, names), 'done', [p['span'], p['count']])
    p = e.block('axis', names)
    delta = e.op('int.mul.wrap', (p['axis'], e.const(8)))
    size = e.read(p['s'], e.op('int.add.wrap', (p['shape'], delta)))
    stride = e.read(p['s'], e.op('int.add.wrap', (p['strides'], delta)))
    e.branch(e.compare('gt', size, e.const(1)), 'bound', [*values(p, names), size, stride], 'next', values(p, names))
    p = e.block('bound', [*names, 'size', 'stride'])
    extent = e.op('int.sub.wrap', (p['size'], e.const(1)))
    room = e.op('int.sub.wrap', (p['count'], p['span']))
    limit = e.op('int.div.checked', (room, extent))
    e.branch(e.compare('le', p['stride'], limit), 'extend', [*values(p, names), extent, p['stride']], 'no')
    p = e.block('extend', [*names, 'extent', 'stride'])
    span = e.op('int.add.wrap', (p['span'], e.op('int.mul.wrap', (p['extent'], p['stride']))))
    e.jump('next', *values(p, names[:-1]), span)
    p = e.block('next', names)
    axis = e.op('int.add.wrap', (p['axis'], e.const(1)))
    e.jump('loop', *values(p, names[:5]), axis, p['span'])
    p = e.block('done', ['span', 'count'])
    equal = e.compare('eq', p['span'], p['count'])
    e.ret(e.op('select', (equal, e.const(1), e.const(0))))
    e.constant_return('yes', 1)
    e.constant_return('no', 0)
    return e.finish()


def allocate():
    e = fn('leaflayout2849_allocate', ['s', 'leaf'])
    p = e.block('start', ['s', 'leaf'])
    header = e.call('typedclone2711_header', p['s'], p['leaf'])
    geometry = e.call('leaflayout2849_geometry', p['s'], p['leaf'])
    ready = e.both(e.compare('eq', header, e.const(1)), e.compare('eq', geometry, e.const(1)))
    e.branch(ready, 'prepare', values(p, ['s', 'leaf']), 'bad', [p['s']])
    p = e.block('prepare', ['s', 'leaf'])
    rank = e.field(p['s'], p['leaf'])
    count = e.field(p['s'], p['leaf'], 8)
    dtype = e.call('tensor_dtype', p['s'], p['leaf'])
    byte_count = e.op('int.add.wrap', (e.const(64), e.op('int.mul.wrap', (rank, e.const(16)))))
    geo = e.call('alloc', p['s'], byte_count)
    hold = e.read(p['s'], e.const(80))
    zero = e.const(0)
    healthy = e.both(e.compare('ne', geo, zero), e.compare('eq', e.read(p['s'], zero), zero))
    names = ['s', 'leaf', 'rank', 'count', 'dtype', 'geo', 'hold']
    e.branch(healthy, 'shape', [p['s'], p['leaf'], rank, count, dtype, geo, hold], 'zero')
    p = e.block('shape', names)
    shape = e.call('rankn_shape_base', p['s'], p['leaf'])
    destination = e.op('int.add.wrap', (p['geo'], e.const(64)))
    width = e.op('int.mul.wrap', (p['rank'], e.const(8)))
    copied = e.call('rankn_copy_same_buffer_bytes', p['s'], shape, destination, width)
    e.branch(e.compare('eq', copied, e.const(1)), 'layout', [*values(p, names), destination, width], 'bad', [p['s']])
    layout_names = [*names, 'shape', 'width']
    p = e.block('layout', layout_names)
    dense = e.call('leaflayout2849_dense', p['s'], p['leaf'])
    strides = e.op('int.add.wrap', (p['shape'], p['width']))
    e.branch(e.compare('eq', dense, e.const(1)), 'preserve', [*values(p, layout_names), strides], 'canonical', [*values(p, layout_names), strides])
    p = e.block('preserve', [*layout_names, 'strides'])
    source = e.call('rankn_stride_base', p['s'], p['leaf'])
    copied = e.call('rankn_copy_same_buffer_bytes', p['s'], source, p['strides'], p['width'])
    e.branch(e.compare('eq', copied, e.const(1)), 'make', values(p, names), 'bad', [p['s']])
    p = e.block('canonical', [*layout_names, 'strides'])
    complete = e.call('rankn_i64_binary_strides', p['s'], p['rank'], p['shape'], p['strides'])
    e.branch(e.compare('eq', complete, e.const(1)), 'make', values(p, names), 'bad', [p['s']])
    p = e.block('make', names)
    zero = e.const(0)
    node = e.call('rankn_make_descriptor', p['s'], p['dtype'], p['rank'], p['count'], p['count'], zero, p['geo'], p['hold'], zero)
    complete = e.both(e.compare('ne', node, zero), e.compare('eq', e.read(p['s'], zero), zero))
    e.branch(complete, 'clear', [p['s'], node, p['count']], 'zero')
    p = e.block('clear', ['s', 'node', 'count'])
    pointer = e.field(p['s'], p['node'], 16)
    length = e.op('int.mul.wrap', (p['count'], e.const(2)))
    zero = e.const(0)
    cleared = e.call('memory_fill', p['s'], pointer, length, zero)
    healthy = e.both(e.compare('eq', cleared, zero), e.compare('eq', e.read(p['s'], zero), zero))
    e.branch(healthy, 'done', [p['node']], 'bad', [p['s']])
    p = e.block('done', ['node']); e.ret(p['node'])
    p = e.block('bad', ['s']); e.ret(e.call('terror', p['s'], e.const(9)))
    e.constant_return('zero', 0)
    return e.finish()


def identity():
    e = fn('typedclone2711_identity_gradient', ['s', 'leaf', 'seed'])
    p = e.block('start', ['s', 'leaf', 'seed'])
    selected = e.call('leaflayout2849_selected', p['s'], p['leaf'])
    e.branch(e.compare('eq', selected, e.const(1)), 'allocate', values(p, ['s', 'leaf', 'seed']), 'original', values(p, ['s', 'leaf', 'seed']))
    p = e.block('original', ['s', 'leaf', 'seed'])
    e.ret(e.call('leaflayout2849_previous_identity_gradient', p['s'], p['leaf'], p['seed']))
    p = e.block('allocate', ['s', 'leaf', 'seed'])
    node = e.call('leaflayout2849_allocate', p['s'], p['leaf'])
    zero = e.const(0)
    healthy = e.both(e.compare('ne', node, zero), e.compare('eq', e.read(p['s'], zero), zero))
    e.branch(healthy, 'copy', [p['s'], p['leaf'], p['seed'], node], 'zero')
    p = e.block('copy', ['s', 'leaf', 'seed', 'node'])
    count = e.field(p['s'], p['leaf'], 8)
    copied = e.call('rankn_clone_ad_identity_fill', p['s'], p['seed'], p['node'], count)
    zero = e.const(0)
    complete = e.both(e.compare('eq', copied, e.const(1)), e.compare('eq', e.read(p['s'], zero), zero))
    e.branch(complete, 'version', [p['s'], p['node']], 'bad', [p['s']])
    p = e.block('version', ['s', 'node'])
    bumped = e.call('bump_version', p['s'], p['node'])
    e.branch(e.compare('eq', bumped, e.const(1)), 'done', [p['node']], 'bad', [p['s']])
    p = e.block('done', ['node']); e.ret(p['node'])
    p = e.block('bad', ['s']); e.ret(e.call('terror', p['s'], e.const(9)))
    e.constant_return('zero', 0)
    return e.finish()


def gradient_valid():
    e = fn('typed_autograd217_gradient_valid', ['s', 'node', 'scratch'])
    p = e.block('start', ['s', 'node', 'scratch'])
    result = e.call('leaflayout2849_previous_gradient_valid', *values(p, ['s', 'node', 'scratch']))
    e.branch(e.compare('eq', result, e.const(1)), 'yes', [], 'layout', values(p, ['s', 'node', 'scratch']))
    p = e.block('layout', ['s', 'node', 'scratch'])
    e.ret(e.call('leaflayout2849_gradient_valid', *values(p, ['s', 'node', 'scratch'])))
    e.constant_return('yes', 1)
    return e.finish()


def public_tensor():
    e = fn('tvjp216_tensor', ['s', 'view', 'base', 'seed'])
    p = e.block('start', ['s', 'view', 'base', 'seed'])
    result = e.call('leaflayout2849_selected', p['s'], p['base'])
    e.branch(e.compare('eq', result, e.const(1)), 'layout', values(p, ['s', 'view', 'base', 'seed']), 'original', values(p, ['s', 'view', 'base', 'seed']))
    p = e.block('layout', ['s', 'view', 'base', 'seed'])
    e.ret(e.call('leaflayout2849_tensor', *values(p, ['s', 'view', 'base', 'seed'])))
    p = e.block('original', ['s', 'view', 'base', 'seed'])
    e.ret(e.call('leaflayout2849_previous_tvjp216_tensor', *values(p, ['s', 'view', 'base', 'seed'])))
    return e.finish()


def view_domain():
    e = fn('leaflayout2849_view_domain', ['s', 'view'])
    p = e.block('start', ['s', 'view'])
    rank = e.field(p['s'], p['view'])
    count = e.field(p['s'], p['view'], 8)
    good = e.both(e.compare('le', rank, e.const(64)), e.compare('le', count, e.const(262144)))
    e.ret(e.op('select', (good, e.const(1), e.const(0))))
    return e.finish()


def view_span():
    e = fn('leaflayout2849_view_span', ['s', 'base', 'view'])
    p = e.block('start', ['s', 'base', 'view'])
    count = e.field(p['s'], p['view'], 8)
    e.branch(e.compare('eq', count, e.const(0)), 'empty', [], 'base', values(p, ['s', 'base', 'view']))
    p = e.block('base', ['s', 'base', 'view'])
    count = e.field(p['s'], p['base'], 8)
    e.branch(e.compare('gt', count, e.const(0)), 'span', values(p, ['s', 'base', 'view']), 'no')
    p = e.block('span', ['s', 'base', 'view'])
    e.ret(e.call('leaflayout2849_view_span_nonempty', *values(p, ['s', 'base', 'view'])))
    e.constant_return('empty', 1)
    e.constant_return('no', 0)
    return e.finish()


def plan():
    e = fn('leaflayout2849_plan', ['s', 'base', 'output'])
    p = e.block('start', ['s', 'base', 'output'])
    rank = e.field(p['s'], p['base'])
    shape = e.call('rankn_shape_base', p['s'], p['base'])
    source = e.call('rankn_stride_base', p['s'], p['base'])
    target = e.call('rankn_stride_base', p['s'], p['output'])
    size = e.op('int.add.wrap', (e.const(8), e.op('int.mul.wrap', (rank, e.const(24)))))
    storage = e.call('alloc', p['s'], size)
    zero = e.const(0)
    healthy = e.both(e.compare('ne', storage, zero), e.compare('eq', e.read(p['s'], zero), zero))
    names = ['s', 'plan', 'rank', 'shape', 'source', 'target', 'previous', 'count']
    e.branch(healthy, 'sort', [p['s'], storage, rank, shape, source, target, e.const(18446744073709551615), zero], 'zero')
    p = e.block('sort', names)
    zero = e.const(0)
    scan_names = [*names, 'axis', 'best_stride', 'best_size', 'best_output']
    e.jump('scan', *values(p, names), zero, zero, zero, zero)
    p = e.block('scan', scan_names)
    e.branch(e.compare('lt', p['axis'], p['rank']), 'axis', values(p, scan_names), 'choose', values(p, names + ['best_stride', 'best_size', 'best_output']))
    p = e.block('axis', scan_names)
    delta = e.op('int.mul.wrap', (p['axis'], e.const(8)))
    size = e.read(p['s'], e.op('int.add.wrap', (p['shape'], delta)))
    stride = e.read(p['s'], e.op('int.add.wrap', (p['source'], delta)))
    output_stride = e.read(p['s'], e.op('int.add.wrap', (p['target'], delta)))
    candidate = e.both(e.compare('gt', size, e.const(1)),
                       e.compare('lt', stride, p['previous']),
                       e.compare('gt', stride, p['best_stride']))
    best_stride = e.op('select', (candidate, stride, p['best_stride']))
    best_size = e.op('select', (candidate, size, p['best_size']))
    best_output = e.op('select', (candidate, output_stride, p['best_output']))
    axis = e.op('int.add.wrap', (p['axis'], e.const(1)))
    e.jump('scan', *values(p, names), axis, best_stride, best_size, best_output)
    p = e.block('choose', names + ['best_stride', 'best_size', 'best_output'])
    e.branch(e.compare('eq', p['best_stride'], e.const(0)), 'finish', [p['s'], p['plan'], p['count']], 'bound', values(p, names + ['best_stride', 'best_size', 'best_output']))
    p = e.block('bound', names + ['best_stride', 'best_size', 'best_output'])
    e.branch(e.compare('lt', p['count'], p['rank']), 'store', values(p, names + ['best_stride', 'best_size', 'best_output']), 'bad', [p['s']])
    p = e.block('store', names + ['best_stride', 'best_size', 'best_output'])
    delta = e.op('int.add.wrap', (e.const(8), e.op('int.mul.wrap', (p['count'], e.const(24)))))
    row = e.op('int.add.wrap', (p['plan'], delta))
    e.write(p['s'], row, p['best_stride'])
    e.write(p['s'], row, p['best_size'], 8)
    e.write(p['s'], row, p['best_output'], 16)
    count = e.op('int.add.wrap', (p['count'], e.const(1)))
    e.jump('sort', *values(p, names[:6]), p['best_stride'], count)
    p = e.block('finish', ['s', 'plan', 'count'])
    e.write(p['s'], p['plan'], p['count'])
    zero = e.const(0)
    e.branch(e.compare('eq', e.read(p['s'], zero), zero), 'done', [p['plan']], 'zero')
    p = e.block('done', ['plan']); e.ret(p['plan'])
    p = e.block('bad', ['s']); e.ret(e.call('terror', p['s'], e.const(9)))
    e.constant_return('zero', 0)
    return e.finish()


def decode():
    e = fn('leaflayout2849_decode', ['s', 'plan', 'offset', 'elements'])
    p = e.block('start', ['s', 'plan', 'offset', 'elements'])
    count = e.read(p['s'], p['plan'])
    good = e.both(e.compare('le', count, e.const(64)),
                  e.compare('gt', p['elements'], e.const(0)),
                  e.compare('le', p['elements'], e.const(262144)))
    e.branch(good, 'prepare', [*values(p, ['s', 'plan', 'offset', 'elements']), count], 'no')
    p = e.block('prepare', ['s', 'plan', 'offset', 'elements', 'count'])
    maximum = e.op('int.sub.wrap', (p['elements'], e.const(1)))
    names = ['s', 'plan', 'count', 'axis', 'remainder', 'destination', 'maximum']
    zero = e.const(0)
    e.jump('loop', p['s'], p['plan'], p['count'], zero, p['offset'], zero, maximum)
    p = e.block('loop', names)
    e.branch(e.compare('lt', p['axis'], p['count']), 'axis', values(p, names), 'finish', [p['remainder'], p['destination']])
    p = e.block('axis', names)
    delta = e.op('int.add.wrap', (e.const(8), e.op('int.mul.wrap', (p['axis'], e.const(24)))))
    row = e.op('int.add.wrap', (p['plan'], delta))
    stride = e.read(p['s'], row)
    size = e.read(p['s'], row, 8)
    target_stride = e.read(p['s'], row, 16)
    valid = e.both(e.compare('gt', stride, e.const(0)), e.compare('gt', size, e.const(1)), e.compare('gt', target_stride, e.const(0)))
    e.branch(valid, 'coordinate', [*values(p, names), stride, size, target_stride], 'no')
    p = e.block('coordinate', [*names, 'stride', 'size', 'target_stride'])
    coordinate = e.op('int.div.checked', (p['remainder'], p['stride']))
    remainder = e.op('int.rem.checked', (p['remainder'], p['stride']))
    e.branch(e.compare('lt', coordinate, p['size']), 'empty_coordinate', [*values(p, names), coordinate, remainder, p['target_stride']], 'no')
    p = e.block('empty_coordinate', [*names, 'coordinate', 'rest', 'target_stride'])
    e.branch(e.compare('eq', p['coordinate'], e.const(0)), 'next', [p['s'], p['plan'], p['count'], p['axis'], p['rest'], p['destination'], p['maximum']], 'bound', values(p, names + ['coordinate', 'rest', 'target_stride']))
    p = e.block('bound', [*names, 'coordinate', 'rest', 'target_stride'])
    room = e.op('int.sub.wrap', (p['maximum'], p['destination']))
    limit = e.op('int.div.checked', (room, p['coordinate']))
    e.branch(e.compare('le', p['target_stride'], limit), 'add', values(p, names + ['coordinate', 'rest', 'target_stride']), 'no')
    p = e.block('add', [*names, 'coordinate', 'rest', 'target_stride'])
    destination = e.op('int.add.wrap', (p['destination'], e.op('int.mul.wrap', (p['coordinate'], p['target_stride']))))
    e.jump('next', p['s'], p['plan'], p['count'], p['axis'], p['rest'], destination, p['maximum'])
    p = e.block('next', names)
    axis = e.op('int.add.wrap', (p['axis'], e.const(1)))
    e.jump('loop', p['s'], p['plan'], p['count'], axis, p['remainder'], p['destination'], p['maximum'])
    p = e.block('finish', ['remainder', 'destination'])
    e.branch(e.compare('eq', p['remainder'], e.const(0)), 'yes', [p['destination']], 'no')
    p = e.block('yes', ['destination']); e.ret(e.op('int.add.wrap', (p['destination'], e.const(1))))
    e.constant_return('no', 0)
    return e.finish()


def scatter():
    e = fn('leaflayout2849_scatter', ['s', 'view', 'base', 'seed', 'output', 'plan'])
    initial = ['s', 'view', 'base', 'seed', 'output', 'plan']
    p = e.block('start', initial)
    seed_count = e.field(p['s'], p['seed'], 8)
    e.branch(e.compare('eq', seed_count, e.const(0)), 'yes', [], 'prepare', [*values(p, initial), seed_count])
    p = e.block('prepare', [*initial, 'seed_count'])
    view_offset = e.field(p['s'], p['view'], 232)
    base_offset = e.field(p['s'], p['base'], 232)
    offsets = e.both(e.compare('ge', view_offset, base_offset),
                     e.compare('eq', e.op('int.rem.checked', (view_offset, e.const(2))), e.const(0)),
                     e.compare('eq', e.op('int.rem.checked', (base_offset, e.const(2))), e.const(0)))
    e.branch(offsets, 'difference', [*values(p, initial), p['seed_count'], view_offset, base_offset], 'no')
    p = e.block('difference', [*initial, 'seed_count', 'view_offset', 'base_offset'])
    difference = e.op('int.sub.wrap', (p['view_offset'], p['base_offset']))
    delta = e.op('int.div.checked', (difference, e.const(2)))
    available = e.call('leaflayout2849_available', p['s'], p['base'])
    e.branch(e.compare('lt', delta, available), 'geometry', [*values(p, initial), p['seed_count'], delta, available], 'no')
    p = e.block('geometry', [*initial, 'seed_count', 'delta', 'available'])
    view_available = e.op('int.sub.wrap', (p['available'], p['delta']))
    injective = e.call('leaflayout2849_reduced_nonoverlap', p['s'], p['view'])
    dtype = e.call('tensor_dtype', p['s'], p['seed'])
    names = ['s', 'view', 'seed', 'output', 'plan', 'delta', 'view_available', 'injective', 'dtype', 'count', 'index']
    e.jump('loop', p['s'], p['view'], p['seed'], p['output'], p['plan'], p['delta'], view_available,
           injective, dtype, p['seed_count'], e.const(0))
    p = e.block('loop', names)
    e.branch(e.compare('lt', p['index'], p['count']), 'element', values(p, names), 'yes')
    p = e.block('element', names)
    rank = e.field(p['s'], p['view'])
    shape = e.call('rankn_shape_base', p['s'], p['seed'])
    view_strides = e.call('rankn_stride_base', p['s'], p['view'])
    seed_strides = e.call('rankn_stride_base', p['s'], p['seed'])
    seed_available = e.call('u1555_rankn_typed_view_vjp_available', p['s'], p['seed'])
    view_offset = e.call('rankn_checked_linear_offset', p['s'], rank, shape, view_strides, p['index'], p['view_available'])
    seed_offset = e.call('rankn_checked_linear_offset', p['s'], rank, shape, seed_strides, p['index'], seed_available)
    present = e.both(e.compare('gt', view_offset, e.const(0)), e.compare('gt', seed_offset, e.const(0)))
    e.branch(present, 'decode', [*values(p, names), view_offset, seed_offset], 'no')
    p = e.block('decode', [*names, 'view_offset', 'seed_offset'])
    relative = e.op('int.sub.wrap', (p['view_offset'], e.const(1)))
    physical = e.op('int.add.wrap', (p['delta'], relative))
    output_count = e.field(p['s'], p['output'], 8)
    mapped = e.call('leaflayout2849_decode', p['s'], p['plan'], physical, output_count)
    e.branch(e.compare('gt', mapped, e.const(0)), 'load', [*values(p, names), p['seed_offset'], mapped], 'no')
    p = e.block('load', [*names, 'seed_offset', 'mapped'])
    source_index = e.op('int.sub.wrap', (p['seed_offset'], e.const(1)))
    target_index = e.op('int.sub.wrap', (p['mapped'], e.const(1)))
    seed_pointer = e.field(p['s'], p['seed'], 16)
    output_pointer = e.field(p['s'], p['output'], 16)
    source_at = e.op('int.add.wrap', (seed_pointer, e.op('int.mul.wrap', (source_index, e.const(2)))))
    target_at = e.op('int.add.wrap', (output_pointer, e.op('int.mul.wrap', (target_index, e.const(2)))))
    word = e.call('typed_load', p['s'], source_at, e.const(2))
    e.branch(e.compare('eq', p['injective'], e.const(1)), 'store', [*values(p, names), target_at, word], 'accumulate', [*values(p, names), target_at, word])
    p = e.block('accumulate', [*names, 'target_at', 'word'])
    prior = e.call('typed_load', p['s'], p['target_at'], e.const(2))
    word = e.call('rankn_as_strided_vjp_overlap_add', prior, p['word'], p['dtype'])
    e.jump('store', *values(p, names), p['target_at'], word)
    p = e.block('store', [*names, 'target_at', 'word'])
    written = e.call('typed_store', p['s'], p['target_at'], e.const(2), p['word'])
    e.branch(e.compare('eq', written, e.const(1)), 'next', values(p, names), 'no')
    p = e.block('next', names)
    index = e.op('int.add.wrap', (p['index'], e.const(1)))
    e.jump('loop', *values(p, names[:-1]), index)
    e.constant_return('yes', 1)
    e.constant_return('no', 0)
    return e.finish()


def tensor():
    e = fn('leaflayout2849_tensor', ['s', 'view', 'base', 'seed'])
    names = ['s', 'view', 'base', 'seed']
    p = e.block('start', names)
    admitted = e.call('leaflayout2849_admit', *values(p, names))
    e.branch(e.compare('eq', admitted, e.const(1)), 'allocate', values(p, names), 'zero')
    p = e.block('allocate', names)
    output = e.call('leaflayout2849_allocate', p['s'], p['base'])
    zero = e.const(0)
    ready = e.both(e.compare('ne', output, zero), e.compare('eq', e.read(p['s'], zero), zero))
    e.branch(ready, 'inspect', [*values(p, names), output], 'zero')
    names = [*names, 'output']
    p = e.block('inspect', names)
    count = e.field(p['s'], p['view'], 8)
    e.branch(e.compare('eq', count, e.const(0)), 'validate', [p['s'], p['view'], p['base'], p['output']], 'plan', values(p, names))
    p = e.block('plan', names)
    plan = e.call('leaflayout2849_plan', p['s'], p['base'], p['output'])
    hold = e.read(p['s'], e.const(80))
    zero = e.const(0)
    ready = e.both(e.compare('ne', plan, zero), e.compare('eq', e.read(p['s'], zero), zero))
    e.branch(ready, 'stages', [*values(p, names), plan, hold], 'zero')
    p = e.block('stages', [*names, 'plan', 'hold'])
    reduced = e.call('multizero2831_stages', p['s'], p['view'], p['seed'])
    zero = e.const(0)
    ready = e.both(e.compare('ne', reduced, zero), e.compare('eq', e.read(p['s'], zero), zero))
    e.branch(ready, 'scatter', [p['s'], p['view'], p['base'], reduced, p['output'], p['plan'], p['hold']], 'corrupt', [p['s']])
    p = e.block('scatter', ['s', 'view', 'base', 'seed', 'output', 'plan', 'hold'])
    complete = e.call('leaflayout2849_scatter', p['s'], p['view'], p['base'], p['seed'], p['output'], p['plan'])
    e.branch(e.compare('eq', complete, e.const(1)), 'release', [p['s'], p['view'], p['base'], p['output'], p['hold']], 'domain_error', [p['s']])
    p = e.block('release', ['s', 'view', 'base', 'output', 'hold'])
    released = e.call('hold_release', p['s'], p['hold'])
    e.branch(e.compare('eq', released, e.const(1)), 'validate', [p['s'], p['view'], p['base'], p['output']], 'corrupt', [p['s']])
    p = e.block('validate', ['s', 'view', 'base', 'output'])
    view_valid = e.call('u1542_rankn_adview_public_state_valid', p['s'], p['view'])
    base_valid = e.call('u1542_rankn_adview_public_state_valid', p['s'], p['base'])
    output_valid = e.call('u1555_rankn_descriptor_valid', p['s'], p['output'])
    zero = e.const(0)
    ready = e.both(e.compare('eq', view_valid, e.const(1)), e.compare('eq', base_valid, e.const(1)),
                   e.compare('eq', output_valid, e.const(1)), e.compare('eq', e.read(p['s'], zero), zero))
    e.branch(ready, 'done', [p['output']], 'corrupt', [p['s']])
    p = e.block('done', ['output']); e.ret(p['output'])
    p = e.block('domain_error', ['s']); e.ret(e.call('terror', p['s'], e.const(2)))
    p = e.block('corrupt', ['s']); e.ret(e.call('terror', p['s'], e.const(9)))
    e.constant_return('zero', 0)
    return e.finish()


def accumulate_fill():
    e = fn('leaflayout2849_accumulate_fill', ['s', 'left', 'right', 'output', 'action'])
    names = ['s', 'left', 'right', 'output', 'action']
    p = e.block('start', names)
    count = e.field(p['s'], p['output'], 8)
    e.branch(e.compare('eq', count, e.const(0)), 'empty', values(p, names), 'original', values(p, names))
    p = e.block('original', names)
    e.ret(e.call('rankn_half_arithmetic_fill', *values(p, names)))
    p = e.block('empty', names)
    left_count = e.field(p['s'], p['left'], 8)
    right_count = e.field(p['s'], p['right'], 8)
    left_shape = e.call('typed_autograd217_shape_equal', p['s'], p['left'], p['output'])
    right_shape = e.call('typed_autograd217_shape_equal', p['s'], p['right'], p['output'])
    complete = e.both(e.compare('eq', p['action'], e.const(1)),
        e.compare('eq', left_count, e.const(0)), e.compare('eq', right_count, e.const(0)),
        e.compare('eq', left_shape, e.const(1)), e.compare('eq', right_shape, e.const(1)))
    e.branch(complete, 'yes', [], 'bad', [p['s']])
    e.constant_return('yes', 1)
    p = e.block('bad', ['s']); e.ret(e.call('terror', p['s'], e.const(9)))
    return e.finish()


def retained_fill():
    e = fn('typedclone2711_retained_fill', ['s', 'incoming', 'previous', 'output'])
    names = ['s', 'incoming', 'previous', 'output']
    p = e.block('start', names)
    count = e.field(p['s'], p['output'], 8)
    e.branch(e.compare('eq', count, e.const(0)), 'empty', values(p, names), 'original', values(p, names))
    p = e.block('original', names)
    e.ret(e.call('leaflayout2849_previous_retained_fill', *values(p, names)))
    p = e.block('empty', names)
    count = e.field(p['s'], p['incoming'], 8)
    shape = e.call('typed_autograd217_shape_equal', p['s'], p['incoming'], p['output'])
    complete = e.both(e.compare('eq', count, e.const(0)), e.compare('eq', shape, e.const(1)))
    e.branch(complete, 'previous', values(p, names), 'bad', [p['s']])
    p = e.block('previous', names)
    e.branch(e.compare('eq', p['previous'], e.const(0)), 'yes', [], 'existing', values(p, names))
    p = e.block('existing', names)
    count = e.field(p['s'], p['previous'], 8)
    shape = e.call('typed_autograd217_shape_equal', p['s'], p['previous'], p['output'])
    complete = e.both(e.compare('eq', count, e.const(0)), e.compare('eq', shape, e.const(1)))
    e.branch(complete, 'yes', [], 'bad', [p['s']])
    e.constant_return('yes', 1)
    p = e.block('bad', ['s']); e.ret(e.call('terror', p['s'], e.const(9)))
    return e.finish()


def generate():
    return ''.join(producer() for producer in [selected, geometry, dense, allocate, identity,
        gradient_valid, public_tensor, view_domain, view_span, plan, decode, scatter, tensor,
        accumulate_fill, retained_fill]).encode('ascii')


def main():
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument('--output', required=True, type=Path)
    args = parser.parse_args()
    raw = generate()
    args.output.parent.mkdir(parents=True, exist_ok=True)
    with args.output.open('xb') as stream:
        stream.write(raw)


if __name__ == '__main__':
    main()
