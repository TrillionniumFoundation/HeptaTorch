#!/usr/bin/env python3
"""Deterministic two-input PReLU corpus, fixed before native measurement."""
import hashlib
import itertools
import json
import math
import struct

MASK = (1 << 64) - 1
SPECIAL = (0, 0x80000000, 1, 0x80000001, 0x007fffff, 0x807fffff,
           0x00800000, 0x80800000, 0x7f7fffff, 0xff7fffff,
           0x7f800000, 0xff800000, 0x7f800001, 0xff800001,
           0x7fc00042, 0xffc000ef)
SHAPES = ((), (0,), (1,), (7,), (8,), (17,), (33,),
          (1, 1), (1, 3), (2, 3), (3, 4), (2, 7), (2, 8), (2, 17),
          (0, 4), (1, 0), (0, 0), (0, 1),
          (2, 1, 6), (2, 3, 4), (1, 3, 1), (2, 0, 3), (2, 3, 0),
          (2, 4, 3, 2), (1, 3, 1, 1), (2, 1, 3, 2),
          (0, 4, 3, 2), (2, 0, 3, 2), (2, 4, 0, 2), (2, 4, 3, 0))


def word(value):
    return struct.unpack('<I', struct.pack('<f', value))[0]


def raw(words):
    return struct.pack('<' + 'I' * len(words), *words).hex()


def ordered(shape, fastest):
    result, step = [0] * len(shape), 1
    for axis in fastest:
        result[axis] = step
        step *= max(1, shape[axis])
    return result


def contiguous(shape):
    return ordered(shape, reversed(range(len(shape))))


def extent(shape, strides, offset=0):
    return max(4, offset) if math.prod(shape) == 0 else offset + 1 + sum(
        (n - 1) * s for n, s in zip(shape, strides))


def layouts(shape):
    c = contiguous(shape)
    rows = [('C', c)]
    if shape:
        rows += [('F', ordered(shape, range(len(shape)))), ('gaps', [2 * s for s in c]),
                 ('zero-first', [0] + c[1:])]
    if len(shape) > 1:
        rows += [('overlap', [1] * len(shape)), ('zero-last', c[:-1] + [0])]
    if len(shape) == 4:
        rows.append(('channels-last', ordered(shape, (1, 3, 2, 0))))
    if 1 in shape:
        rows.append(('singleton-100', [100 if n == 1 else s for n, s in
                                      zip(shape, ordered(shape, range(len(shape))))]))
    return rows


def tensor(shape, strides=None, offset=0, mode='view', requires=True, words=None, phase=0):
    shape = list(shape)
    strides = contiguous(shape) if strides is None else list(strides)
    size = math.prod(shape) if mode == 'root' else extent(shape, strides, offset) + 2
    if words is None:
        values = [word(x) for x in (-2., -1., -.5, -.125, .125, .5, 1., 2.)]
        words = [values[(i + phase) % len(values)] for i in range(size)]
    assert mode in ('root', 'view', 'tracked-view') and len(shape) == len(strides)
    assert mode != 'root' or (offset == 0 and strides == contiguous(shape) and len(words) == math.prod(shape))
    assert math.prod(shape) == 0 or len(words) >= extent(shape, strides, offset)
    return dict(shape=shape, strides=strides, offset=offset, leaf_mode=mode,
                root_shape=shape if mode == 'root' else [len(words)], root_hex=raw(words),
                requires_grad=bool(requires))


def seed(shape, strides=None, offset=0, words=None, phase=0):
    result = tensor(shape, strides, offset, 'view', False, words, phase)
    return {key: result[key] for key in ('shape', 'strides', 'offset', 'root_hex', 'root_shape')}


def case(index, family, x, weight, gradient, alias='distinct', **metadata):
    assert gradient['shape'] == x['shape']
    if alias == 'same-node':
        assert x == weight
    if alias == 'shared-storage':
        assert x['leaf_mode'] == weight['leaf_mode'] == 'view'
        assert x['root_hex'] == weight['root_hex'] and x['root_shape'] == weight['root_shape']
    return dict(index=index, family=family, input=x, weight=weight, seed=gradient,
                alias_mode=alias, requires_grad=bool(x['requires_grad'] or weight['requires_grad']),
                **metadata)


def cases():
    rows = []
    def append(family, x, w, g, alias='distinct', **extra):
        rows.append(case(len(rows), family, x, w, g, alias, **extra))
    masks = ((0, 0), (1, 0), (0, 1), (1, 1))
    for si, shape in enumerate(SHAPES):
        channels = shape[1] if len(shape) >= 2 else 1
        weight_shapes = [(), (1,), (channels,)]
        for li, (label, xs) in enumerate(layouts(shape)):
            for wi, wshape in enumerate(weight_shapes):
                for mode in ('tracked-view', 'view'):
                    ws = [] if not wshape else [((1, 3, 0)[(si + li + wi) % 3])]
                    gs = (contiguous(shape) if (li + wi) % 3 == 0 else
                          ordered(shape, range(len(shape))) if (li + wi) % 3 == 1 else [0] * len(shape))
                    for gx, gw in masks:
                        append('shape-layout-gradient-mask',
                            tensor(shape, xs, 3, mode, gx, phase=si+li),
                            tensor(wshape, ws, 2, mode, gw, phase=si+wi+3),
                            seed(shape, gs, 1, phase=li+wi+5),
                            layout=label, weight_role=('scalar', 'shared-vector', 'per-channel')[wi],
                            shape_index=si)
    # Independent leaf/view roles and all weight/seed layouts are crossed on fixed geometries.
    for shape in ((3, 4), (2, 1, 6), (2, 3, 2, 2), (1, 3), (2, 0, 3)):
        channels = shape[1]
        for xm, wm in itertools.product(('view', 'tracked-view'), repeat=2):
            for ws in (1, 3, 0):
                for gs in (contiguous(shape), ordered(shape, range(len(shape))), [0] * len(shape)):
                    for gx, gw in masks:
                        append('independent-input-weight-leaf-layouts',
                            tensor(shape, ordered(shape, range(len(shape))), 2, xm, gx),
                            tensor((channels,), (ws,), 1, wm, gw, phase=3),
                            seed(shape, gs, 2, phase=6))
    # All 16^3 F32 special input/weight/seed tuples, including both NaN operand orders.
    for ix, xw in enumerate(SPECIAL):
        for iw, ww in enumerate(SPECIAL):
            for ig, gw in enumerate(SPECIAL):
                shape = () if (ix + iw + ig) % 2 else (1,)
                append('scalar-three-word-complete-cross',
                    tensor(shape, mode='root', words=[xw]),
                    tensor((), mode='root', words=[ww]),
                    seed(shape, words=[gw]), input_word=xw, weight_word=ww, seed_word=gw)
    # R==1 explicitly checks sum_to sign preservation for shared and per-channel weights.
    for channels in (1, 2, 3, 7, 8, 17):
        for shape in ((1, channels), (1, channels, 1, 1)):
            for wshape in ((), (1,), (channels,)):
                for xw, gw in itertools.product((word(-1.), 0x80000000, 0, word(1.)), repeat=2):
                    for gx, gweight in ((False, True), (True, True)):
                        append('reduction-one-and-signed-zero',
                            tensor(shape, mode='root', requires=gx, words=[xw] * math.prod(shape)),
                            tensor(wshape, mode='root', requires=gweight,
                                   words=[word(-.5) if i % 2 else word(.25) for i in range(math.prod(wshape))]),
                            seed(shape, words=[gw] * math.prod(shape)),
                            channel_reduction_count=1, actual_weight_reduction_count=math.prod(shape)//math.prod(wshape),
                            weight_role='shared' if math.prod(wshape) == 1 else 'per-channel')
    for xw, ww, gw in itertools.product((0, 0x80000000, word(-1.), word(1.)), repeat=3):
        for gx in (False, True):
            append('rank-one-unit-reduction', tensor((1,), mode='root', requires=gx, words=[xw]),
                   tensor((1,), mode='root', words=[ww]), seed((1,), words=[gw]))
    # SIMD boundaries and reduction paths use actual reference comparisons, independent of source models.
    for n in (0, 1, 7, 8, 15, 16, 17, 31, 32, 33, 63, 64, 65, 255, 256, 257):
        for phase in range(8):
            words = [SPECIAL[(i + phase) % len(SPECIAL)] for i in range(n)]
            for gx, gw in ((True, False), (False, True), (True, True)):
                append('vector-tail-and-shared-reduction',
                    tensor((n,), mode='root', requires=gx, words=words),
                    tensor((1,), mode='root', requires=gw, words=[SPECIAL[(phase+7) % len(SPECIAL)]]),
                    seed((n,), words=[SPECIAL[(i+phase+3) % len(SPECIAL)] for i in range(n)]),
                    reduction_count=n, lane_phase=phase)
    for reduction in (15, 16, 17, 63, 64, 65, 255, 256, 257):
        for channels in (4, 7, 8, 31, 32, 33):
            shape = (reduction, channels)
            for name, xs in (('C', [channels, 1]), ('F', [1, reduction])):
                append('per-channel-reduction-boundary', tensor(shape, xs, 1, 'view', True),
                       tensor((channels,), (3,), 2, 'view', True, phase=3),
                       seed(shape, ordered(shape, range(2)), 1, phase=4),
                       reduction_count=reduction, layout=name)
    # A parameter that is also the data is two real differentiable edges to the same node.
    for shape in ((), (1,)):
        for value, gword in itertools.product(SPECIAL, (0, 0x80000000, word(-1.), word(1.))):
            for requires in (False, True):
                x = tensor(shape, mode='root', requires=requires, words=[value])
                append('same-node-two-parent-edges', x, dict(x), seed(shape, words=[gword]), 'same-node')
    for shape in ((2, 3), (1, 3, 1, 1), (2, 0, 3)):
        for gx, gw in masks:
            xs = ordered(shape, range(len(shape)))
            n = max(extent(shape, xs, 2), extent((shape[1],), (2,), 1)) + 2
            data = [word((i % 7 - 3) / 4.) for i in range(n)]
            append('shared-storage-independent-leaves',
                   tensor(shape, xs, 2, 'view', gx, data),
                   tensor((shape[1],), (2,), 1, 'view', gw, data),
                   seed(shape, [0] * len(shape), 1), 'shared-storage')
    assert [row['index'] for row in rows] == list(range(len(rows)))
    return rows


def rejection_cases():
    rows = []
    def append(shape, wshape, reason, xdtype=0, wdtype=0):
        widths = {0: 4, 1: 1, 2: 8, 3: 8, 4: 8, 5: 2, 6: 2}
        if xdtype == 3:
            shape = ()
        if wdtype == 3:
            wshape = ()
        rows.append(dict(index=len(rows), family=reason, shape=list(shape), weight_shape=list(wshape),
            input_dtype=xdtype, weight_dtype=wdtype, expected_status=7 if xdtype or wdtype else 2,
            input_hex=(bytes(widths[xdtype]) * math.prod(shape)).hex(),
            weight_hex=(bytes(widths[wdtype]) * math.prod(wshape)).hex(),
            reference_parity_claimed=not (xdtype or wdtype)))
    for shape in ((), (3,), (2, 3), (2, 3, 4), (2, 3, 2, 2), (2, 0, 3), (0, 3)):
        channel = shape[1] if len(shape) >= 2 else 1
        for count in sorted({0, 2, channel + 1} - {1, channel}):
            append(shape, (count,), 'weight-channel-mismatch')
        for wshape in ((1, 1), (1, channel), (1, 1, 1), (1, 1, 1, 1)):
            append(shape, wshape, 'weight-rank-greater-than-one')
    for dtype in range(1, 7):
        append((2, 3), (3,), 'explicit-input-F32-boundary', xdtype=dtype)
        append((2, 3), (3,), 'explicit-weight-F32-boundary', wdtype=dtype)
    return rows


def summary(rows=None):
    rows = cases() if rows is None else rows
    return dict(cases=len(rows), first_backwards=sum(row['requires_grad'] for row in rows),
        two_grad_inputs=sum(row['input']['requires_grad'] and row['weight']['requires_grad'] for row in rows),
        weight_only=sum(not row['input']['requires_grad'] and row['weight']['requires_grad'] for row in rows),
        input_only=sum(row['input']['requires_grad'] and not row['weight']['requires_grad'] for row in rows),
        no_grad=sum(not row['requires_grad'] for row in rows),
        direct_input_leaves=sum(row['input']['leaf_mode'] != 'tracked-view' for row in rows),
        direct_weight_leaves=sum(row['weight']['leaf_mode'] != 'tracked-view' for row in rows),
        ranks=sorted({len(row['input']['shape']) for row in rows}),
        families={key: sum(row['family'] == key for row in rows) for key in sorted({row['family'] for row in rows})},
        rejection_cases=len(rejection_cases()))


def digest(value):
    return hashlib.sha256(json.dumps(value, sort_keys=True, separators=(',', ':'), allow_nan=False).encode()).hexdigest()
