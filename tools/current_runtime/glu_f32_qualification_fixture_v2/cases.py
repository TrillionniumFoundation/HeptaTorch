#!/usr/bin/env python3
"""Deterministic GLU F32 inputs; generation performs no native/oracle execution."""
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
MAGNITUDES = (2.0**-24, 2.0**-12, .125, .5, 1., 2., 4., 8., 16., 20.,
              32., 64., 2.0**12, 2.0**16, 2.0**23, 2.0**24, 2.0**25,
              2.0**48, 2.0**64, 2.0**96, 2.0**126, 1e-20, 1e-30, 1e-40, 128.)
BOUNDARIES = (0x3efffff0, 0x3f7ffff0, 0x3f800010, 0x4b800010,
              0x3f98a196, 0x410aa123, 0x42aeac50, 0x42b17218, 0x42cff1b4)
SEEDS = (0, 0x80000000, 0x3f800000, 0xbf800000, 0x7f800000,
         0xff800000, 0x7f800001, 0xff8000ef, 0x7fc00042, 0xffc000ef,
         1, 0x80000001)
SHAPES = ((0,), (2,), (6,), (16,), (32,), (34,), (66,),
          (2, 6), (6, 4), (4, 8), (2, 0), (0, 4), (0, 0), (2, 2), (2, 34), (34, 2),
          (2, 1, 6), (4, 2, 3), (2, 3, 4), (2, 4, 6), (2, 0, 4), (0, 2, 4),
          (2, 4, 0), (2, 2, 2), (2, 4, 3, 2), (2, 2, 4, 6), (1, 2, 2, 6),
          (2, 4, 0, 2), (0, 2, 4, 6), (2, 0, 4, 6), (2, 4, 6, 0))


def word(value):
    return struct.unpack('<I', struct.pack('<f', value))[0]


def raw(words):
    return struct.pack('<' + 'I' * len(words), *words).hex()


def contiguous(shape):
    return ordered(shape, tuple(reversed(range(len(shape)))))


def ordered(shape, fastest):
    result = [0] * len(shape)
    step = 1
    for axis in fastest:
        result[axis] = step
        step *= max(1, shape[axis])
    return result


def extent(shape, strides, offset=0):
    if math.prod(shape) == 0:
        return max(4, offset)
    return offset + 1 + sum((n - 1) * s for n, s in zip(shape, strides))


def half_shape(shape, axis):
    result = list(shape)
    assert 0 <= axis < len(shape) and result[axis] % 2 == 0
    result[axis] //= 2
    return result


def layouts(shape):
    c = contiguous(shape)
    candidates = [('contiguous', c), ('reversed-order', ordered(shape, range(len(shape)))),
                  ('strided-gaps', [2 * x for x in c]),
                  ('broadcast-first', [0] + c[1:])]
    if len(shape) > 1:
        candidates += [('overlap-all', [1] * len(shape)),
                       ('broadcast-last', c[:-1] + [0])]
    if len(shape) == 4:
        candidates.append(('channels-last', ordered(shape, (1, 3, 2, 0))))
    if 1 in shape:
        candidates.append(('singleton-100', [100 if n == 1 else s for n, s in
                                            zip(shape, ordered(shape, range(len(shape))))]))
    # Named roles remain distinct even where a degenerate shape makes strides equal.
    return candidates


def values():
    words = list(SPECIAL)
    words.extend(word(sign * x) for x in MAGNITUDES for sign in (1., -1.))
    words.extend((center + delta) ^ sign for center in BOUNDARIES
                 for delta in (-1, 0, 1) for sign in (0, 0x80000000))
    assert len(words) == len(set(words)) == 120
    return words


def cases():
    rows = []
    finite = [word(x) for x in (-2., -1., -.5, -.125, .125, .5, 1., 2., 4.)]
    finite_seeds = [word(x) for x in (2., -.5, 1., 3., -2., .25, .125)]

    def append(family, shape, strides, offset, axis, dim, seed_strides,
               root_words, seed_words, leaf_mode, **metadata):
        out = half_shape(shape, axis)
        assert -(len(shape)) <= dim < len(shape) and dim % len(shape) == axis
        assert len(root_words) >= extent(shape, strides, offset) or math.prod(shape) == 0
        for requires in (0, 1):
            rows.append(dict(index=len(rows), family=family, shape=list(shape),
                input_strides=list(strides), input_offset=offset, axis=axis, dim=dim,
                dim_u64=dim & MASK, output_shape=out, root_hex=raw(root_words),
                root_shape=list(shape) if leaf_mode == 'root' else [len(root_words)],
                seed_root_hex=raw(seed_words), seed_strides=list(seed_strides), seed_offset=0,
                leaf_mode=leaf_mode, direct_leaf=leaf_mode != 'tracked-view',
                requires_grad=requires, **metadata))

    for shape_index, shape in enumerate(SHAPES):
        for axis, size in enumerate(shape):
            if size % 2:
                continue
            out = half_shape(shape, axis)
            for layout_index, (label, istr) in enumerate(layouts(shape)):
                offset = 3
                size = extent(shape, istr, offset) + 2
                root_words = [finite[(i + shape_index + layout_index) % len(finite)] for i in range(size)]
                for seed_label, gstr in [('contiguous', contiguous(out)),
                                         ('reversed-order', ordered(out, range(len(out))))]:
                    seed_words = [finite_seeds[(i + axis) % len(finite_seeds)]
                                  for i in range(extent(out, gstr))]
                    for dim in (axis, axis - len(shape)):
                        append('rank-axis-layout', shape, istr, offset, axis, dim, gstr,
                               root_words, seed_words, 'tracked-view', layout=label,
                               seed_layout=seed_label, shape_index=shape_index)
                # No-grad base -> public as_strided -> requires_grad_ is an actual strided leaf.
                gstr = contiguous(out)
                seed_words = [finite_seeds[(i + axis) % len(finite_seeds)]
                              for i in range(extent(out, gstr))]
                append('strided-direct-leaf', shape, istr, offset, axis, axis - len(shape),
                       gstr, root_words, seed_words, 'view', layout=label,
                       seed_layout='contiguous', shape_index=shape_index)

    for left_index, left in enumerate(SPECIAL):
        for right_index, right in enumerate(SPECIAL):
            dim = -1 if (left_index + right_index) % 2 else 0
            append('both-half-special-cross-product', (2,), (1,), 0, 0, dim, (1,),
                   [left, right], [word(-.5 if left_index % 2 else 2.)], 'root',
                   left_word=left, right_word=right)
    words = values()
    for word_index, value in enumerate(words):
        for half in (8, 17, 33):
            shape = (half * 2,)
            inputs = [value] * half + [words[(word_index + 37) % len(words)]] * half
            seeds = [SEEDS[(i + word_index) % len(SEEDS)] for i in range(half)]
            append('special-vector-tail', shape, (1,), 0, 0, -1 if word_index % 2 else 0,
                   (1,), inputs, seeds, 'root', half_length=half, word_index=word_index)
    for half in (0, 1, 7, 8, 15, 16, 17, 31, 32, 33, 37, 65):
        for phase in range(8):
            inputs = [words[(i + 11 * phase + half) % len(words)] for i in range(half * 2)]
            seeds = [SEEDS[(i + phase) % len(SEEDS)] for i in range(half)]
            append('mixed-vector-and-tail', (half * 2,), (1,), 0, 0, -1 if phase % 2 else 0,
                   (1,), inputs, seeds, 'root', half_length=half, lane_phase=phase)
    assert [r['index'] for r in rows] == list(range(len(rows)))
    return rows


def rejection_cases():
    rows = []
    def append(shape, dim, reason):
        rows.append(dict(index=len(rows), family=reason, shape=list(shape), dim=dim,
                         dim_u64=dim & MASK, expected_status=2, dtype=0,
                         root_hex=raw([word(.5)] * math.prod(shape))))
    for dim in (0, -1, 1, -(1 << 63), (1 << 63) - 1):
        append((), dim, 'rank-zero')
    for rank in range(1, 5):
        shape = [2] * rank
        for dim in (rank, rank + 1, -rank - 1, -rank - 2, -(1 << 63), (1 << 63) - 1):
            append(shape, dim, 'signed-dim-out-of-range')
        for axis in range(rank):
            odd = list(shape)
            odd[axis] = 3
            for dim in (axis, axis - rank):
                append(odd, dim, 'odd-split-extent')
    for dtype, width in ((1, 1), (2, 8), (3, 8), (4, 8), (5, 2), (6, 2)):
        rows.append(dict(index=len(rows), family='explicit-non-F32-boundary', shape=[] if dtype == 3 else [2],
                         dim=-1, dim_u64=MASK, expected_status=7, dtype=dtype,
                         root_hex=bytes(width if dtype == 3 else 2 * width).hex(), reference_parity_claimed=False))
    assert len(rows) == 55
    return rows


def summary(rows=None):
    rows = cases() if rows is None else rows
    families = {family: sum(r['family'] == family for r in rows)
                for family in sorted({r['family'] for r in rows})}
    return dict(cases=len(rows), first_backwards=sum(r['requires_grad'] for r in rows),
                direct_leaf_cases=sum(r['direct_leaf'] for r in rows),
                strided_direct_leaf_cases=sum(r['leaf_mode'] == 'view' for r in rows),
                positive_axes=sum(r['dim'] >= 0 for r in rows), negative_axes=sum(r['dim'] < 0 for r in rows),
                ranks=sorted({len(r['shape']) for r in rows}), families=families,
                rejection_cases=len(rejection_cases()))


def digest(value):
    return hashlib.sha256(json.dumps(value, sort_keys=True, separators=(',', ':'),
                                     allow_nan=False).encode()).hexdigest()
