#!/usr/bin/env python3
"""Complete deterministic NanToNum F32 inputs, before any native observation."""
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
SEEDS = (0, 0x80000000, 0x3f800000, 0xbf800000, 0x7f800000,
         0xff800000, 0x7f800001, 0xff8000ef, 0x7fc00042, 0xffc000ef,
         1, 0x80000001)
SHAPES = ((), (0,), (1,), (2,), (7,), (8,), (15,), (16,), (17,), (31,), (32,), (33,),
          (2, 3), (1, 5), (5, 1), (0, 3), (3, 0), (2, 1, 3), (2, 3, 1),
          (1, 3, 2), (3, 1, 1), (2, 0, 3), (0, 2, 3), (2, 3, 0),
          (2, 3, 4, 5), (2, 1, 3, 2), (1, 3, 2, 2), (2, 3, 1, 2),
          (2, 3, 2, 1), (1, 1, 1, 1), (2, 0, 3, 4), (0, 2, 3, 4),
          (2, 3, 0, 4), (2, 3, 4, 0))


def word(value):
    return struct.unpack('<I', struct.pack('<f', value))[0]


def word64(value):
    return struct.unpack('<Q', struct.pack('<d', value))[0]


def raw(words):
    return struct.pack('<' + 'I' * len(words), *words).hex()


def ordered(shape, fastest):
    result = [0] * len(shape)
    step = 1
    for axis in fastest:
        result[axis] = step
        step *= max(1, shape[axis])
    return result


def contiguous(shape):
    return ordered(shape, reversed(range(len(shape))))


def extent(shape, strides, offset=0):
    if math.prod(shape) == 0:
        return max(4, offset)
    return offset + 1 + sum((n - 1) * s for n, s in zip(shape, strides))


def layouts(shape):
    if not shape:
        return [('scalar', [])]
    c = contiguous(shape)
    result = [('contiguous', c), ('reversed-order', ordered(shape, range(len(shape)))),
              ('strided-gaps', [2 * value for value in c]),
              ('broadcast-first', [0] + c[1:]), ('broadcast-last', c[:-1] + [0]),
              ('all-broadcast', [0] * len(shape)), ('overlap-all', [1] * len(shape))]
    if len(shape) == 4:
        result.append(('channels-last', ordered(shape, (1, 3, 2, 0))))
    if 1 in shape:
        result.append(('singleton-100', [100 if n == 1 else s for n, s in
                                       zip(shape, ordered(shape, range(len(shape))))]))
    return result


def argument_words():
    # Raw64 serialization keeps every bit and avoids JSON NaN/infinity numbers.
    values = [0, 1 << 63, 1, (1 << 63) | 1,
              0x7ff0000000000000, 0xfff0000000000000,
              0x7ff0000000000001, 0xfff0000000000001,
              0x7ff8000000000042, 0xfff80000000000ef,
              0x7fefffffffffffff, 0xffefffffffffffff]
    for number in (1., -1., .5, -.5, 2.0**-149, -(2.0**-149),
                   2.0**-150, -(2.0**-150), 2.0**-126, -(2.0**-126),
                   float.fromhex('0x1.fffffep127'), -float.fromhex('0x1.fffffep127'),
                   2.0**128, -(2.0**128), 1. + 2.0**-24, 1. - 2.0**-25):
        values.append(word64(number))
    for center in (word64(2.0**-150), word64(float.fromhex('0x1.fffffep127')),
                   word64(1. + 2.0**-24)):
        values.extend((center - 1, center + 1))
    assert len(values) == len(set(values))
    return values


def parameters(present=0, phase=0):
    values = argument_words()
    return dict(present=present, reserved=0, nan_u64=values[phase % len(values)],
                posinf_u64=values[(phase + 11) % len(values)],
                neginf_u64=values[(phase + 23) % len(values)])


def cases():
    rows = []
    inputs = [word(x) for x in (-2., -1., -.5, .125, .5, 1., 2.)] + list(SPECIAL)
    finite_seeds = [word(x) for x in (2., -.5, 1., 3., -2., .25, .125)]

    def append(family, shape, strides, offset, seed_strides, seed_offset,
               root_words, seed_words, leaf_mode, params, **metadata):
        assert len(strides) == len(seed_strides) == len(shape)
        assert not math.prod(shape) or len(root_words) >= extent(shape, strides, offset)
        assert not math.prod(shape) or len(seed_words) >= extent(shape, seed_strides, seed_offset)
        for requires in (0, 1):
            rows.append(dict(index=len(rows), family=family, shape=list(shape), output_shape=list(shape),
                input_strides=list(strides), input_offset=offset,
                root_hex=raw(root_words), root_shape=list(shape) if leaf_mode == 'root' else [len(root_words)],
                seed_root_hex=raw(seed_words), seed_strides=list(seed_strides), seed_offset=seed_offset,
                leaf_mode=leaf_mode, direct_leaf=leaf_mode != 'tracked-view', requires_grad=requires,
                **params, **metadata))

    for shape_index, shape in enumerate(SHAPES):
        for layout_index, (label, istr) in enumerate(layouts(shape)):
            root_words = [inputs[(i + shape_index + layout_index) % len(inputs)]
                          for i in range(extent(shape, istr, 3) + 2)]
            seeds = [('contiguous', contiguous(shape), 0),
                     ('reversed-order', ordered(shape, range(len(shape))), 1),
                     ('strided-offset', [3 * x for x in ordered(shape, range(len(shape)))], 3),
                     ('all-broadcast', [0] * len(shape), 2)]
            for seed_index, (seed_label, gstr, goffset) in enumerate(seeds):
                seed_words = [finite_seeds[(i + shape_index) % len(finite_seeds)]
                              for i in range(extent(shape, gstr, goffset) + 2)]
                for mode in ('tracked-view', 'view'):
                    append('rank-layout-mask-and-seed', shape, istr, 3, gstr, goffset,
                           root_words, seed_words, mode,
                           parameters((shape_index + layout_index + seed_index) % 8,
                                      shape_index + 3 * layout_index + seed_index),
                           layout=label, seed_layout=seed_label, shape_index=shape_index)

    for shape in ((2, 3), (2, 1, 3), (1, 3, 2), (2, 3, 4),
                  (2, 1, 3, 2), (2, 3, 2, 1), (1, 3, 2, 2), (2, 3, 4, 2)):
        for order_index, order in enumerate(itertools.permutations(range(len(shape)))):
            istr = ordered(shape, order)
            root_words = [inputs[(i + order_index) % len(inputs)]
                          for i in range(extent(shape, istr, 1) + 2)]
            for seed_order in (order, tuple(reversed(order))):
                gstr = ordered(shape, seed_order)
                seed_words = [finite_seeds[(i + order_index) % len(finite_seeds)]
                              for i in range(extent(shape, gstr, 2) + 2)]
                for mode in ('tracked-view', 'view'):
                    append('all-dense-axis-orders', shape, istr, 1, gstr, 2, root_words,
                           seed_words, mode, parameters(order_index % 8, order_index),
                           input_order=list(order), seed_order=list(seed_order))

    for present in range(8):
        for input_index, value in enumerate(SPECIAL):
            for seed_index, seed in enumerate(SEEDS):
                append('special-input-seed-presence-cross-product', (), (), 0, (), 0,
                       [value], [seed], 'root', parameters(present, input_index + seed_index),
                       input_word=value, seed_word=seed)

    values = argument_words()
    for parameter_index, parameter in enumerate(('nan_u64', 'posinf_u64', 'neginf_u64')):
        for raw_index, raw64 in enumerate(values):
            for present in range(8):
                params = parameters(present, raw_index)
                params[parameter] = raw64
                append('all-F64-replacement-boundaries', (16,), (1,), 0, (1,), 0,
                       list(SPECIAL), [SEEDS[(i + raw_index) % len(SEEDS)] for i in range(16)],
                       'root', params, replacement_parameter=parameter, replacement_word=raw64)

    for length in (0, 1, 7, 8, 15, 16, 17, 31, 32, 33, 65):
        for present in range(8):
            append('mixed-vector-tail', (length,), (1,), 0, (1,), 0,
                   [inputs[(i + present) % len(inputs)] for i in range(length)],
                   [SEEDS[(i + present) % len(SEEDS)] for i in range(length)],
                   'root', parameters(present, length + present), length=length)
    assert [row['index'] for row in rows] == list(range(len(rows)))
    return rows


def rejection_cases():
    rows = []
    def append(family, dtype, shape, raw_hex, **overrides):
        params = parameters(0)
        params.update(overrides)
        rows.append(dict(index=len(rows), family=family, dtype=dtype, shape=list(shape),
                         root_hex=raw_hex, expected_status=7,
                         reference_parity_claimed=False, **params))
    for dtype, width in ((1, 1), (2, 8), (3, 8), (4, 8), (5, 2), (6, 2)):
        for shape in ([()] if dtype == 3 else [(2,), (0,)]):
            append('explicit-non-F32-boundary', dtype, shape, bytes(width * math.prod(shape)).hex())
    for bit in range(3, 64):
        shape = (0,) if bit % 2 else (2,)
        append('every-illegal-presence-bit', 0, shape, raw([word(.5)] * math.prod(shape)), present=1 << bit)
    for mask in (9, 15, 255, MASK):
        append('combined-illegal-presence-mask', 0, (2,), raw([word(.5)] * 2), present=mask)
    for bit in range(64):
        for present in (0, 7):
            shape = (0,) if (bit + present) % 2 else (2,)
            append('every-reserved-word-bit', 0, shape, raw([word(.5)] * math.prod(shape)),
                   present=present, reserved=1 << bit)
    assert len(rows) == 204
    return rows


def summary(rows=None):
    rows = cases() if rows is None else rows
    return dict(cases=len(rows), first_backwards=sum(r['requires_grad'] for r in rows),
                direct_leaf_cases=sum(r['direct_leaf'] for r in rows),
                strided_direct_leaf_cases=sum(r['leaf_mode'] == 'view' for r in rows),
                ranks=sorted({len(r['shape']) for r in rows}),
                presence_masks=sorted({r['present'] for r in rows}),
                replacement_raw64_boundaries=len(argument_words()),
                families={name: sum(r['family'] == name for r in rows)
                          for name in sorted({r['family'] for r in rows})},
                rejection_cases=len(rejection_cases()))


def digest(value):
    return hashlib.sha256(json.dumps(value, sort_keys=True, separators=(',', ':'),
                                     allow_nan=False).encode()).hexdigest()
