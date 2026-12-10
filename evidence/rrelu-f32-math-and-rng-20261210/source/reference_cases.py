"""Immutable bounded F32 RReLU cases; expected words are observed independently."""
import struct


def f64(value):
    return struct.unpack('<Q', struct.pack('<d', value))[0]


SPECIAL = [0xff800000, 0xff7fffff, 0xc47a0000, 0xc2c80000, 0xc1a00000,
    0xc0400000, 0xbf800000, 0x80800000, 0x807fffff, 0x80000001, 0x80000000,
    0, 1, 0x007fffff, 0x00800000, 0x3dcccccd, 0x3ee00000, 0x3f800000,
    0x40200000, 0x7f7fffff, 0x7f800000, 0x7fc00123, 0xffc00456,
    0x7f800001, 0xff800001, 0x7fffffff, 0xffffffff]
GRAD = [0, 0x80000000, 0x3f800000, 0xbf800000, 0x7f800000, 0xff800000,
    0x7fc00123, 0xffc00456, 0x00800000, 1, 0x80000001, 0x7f800001]
BOUNDS = [tuple(map(f64, v)) for v in [
    (0.125, 1 / 3), (0., 0.), (-0., -0.), (-0., 0.), (0., 1.),
    (0.1, 0.1), (1., 1.), (-1., -1.), (-2., -0.25), (-1., 2.),
    (2 ** -149, 2 ** -148), (-2 ** -149, 2 ** -149),
    (1.0000000000000002, 1.0000000596046448),
    (-3.4028234663852886e38, 3.4028234663852886e38),
    (3.4028234663852886e38, 3.4028234663852886e38)]]
INVALID_AND_OVERFLOW = [tuple(map(f64, v)) for v in [
    (1., 0.), (float('inf'), float('inf')), (-float('inf'), 1.),
    (0., float('inf')), (float('nan'), 1.), (0., float('nan')),
    (1e39, 1e39), (-1e39, -1e39), (-1e39, 1e39),
    (1.7976931348623157e308, 1.7976931348623157e308)]]
LAYOUTS = [([], [], 0), ([0], [1], 2), ([1], [17], 2),
    ([2, 3], [3, 1], 1), ([2, 3], [1, 2], 2), ([2, 3], [10, 2], 3),
    ([2, 3], [0, 1], 1), ([2, 1, 3], [3, 3, 1], 2),
    ([2, 1, 3], [1, 100, 2], 1), ([2, 1, 3], [9, 100, 2], 1),
    ([2, 3, 2, 2], [12, 4, 2, 1], 2),
    ([2, 3, 2, 2], [12, 1, 6, 3], 1),
    ([2, 3, 2, 2], [1, 2, 6, 12], 3),
    ([2, 3, 2, 2], [0, 1, 0, 3], 2),
    ([2, 3, 2, 2], [50, 1, 9, 3], 1),
    ([2, 0, 3], [99, 5, 2], 3), ([0, 3, 2, 2], [12, 1, 6, 3], 2)]
SEEDS = [0, 1, 1729, 0xffffffff, 0x100000000, 0xffffffffffffffff]
WARMUPS = [0, 1, 311, 312, 623, 624, 625, 1247]


def contiguous(shape):
    values = [0] * len(shape); step = 1
    for axis in reversed(range(len(shape))):
        values[axis] = step; step *= max(1, shape[axis])
    return values


def specifications():
    rows = []
    def add(kind, training, bounds, shape, strides, offset, words, gradients,
            seed_strides=None, seed_offset=0, seed=None, warmup=None, normal_cache='none'):
        index = len(rows)
        rows.append(dict(kind=kind, training=training, lower_word=bounds[0], upper_word=bounds[1],
            shape=shape, strides=strides, offset=offset, input_words=words, seed_words=gradients,
            seed_strides=strides if seed_strides is None else seed_strides, seed_offset=seed_offset,
            generator_seed=SEEDS[index % len(SEEDS)] if seed is None else seed,
            generator_warmup=WARMUPS[index % len(WARMUPS)] if warmup is None else warmup,
            generator_normal_cache=normal_cache))
    for training in (False, True):
        for bounds in BOUNDS:
            for i, word in enumerate(SPECIAL):
                add('scalar-special-parameter-cross', training, bounds, [], [], 0,
                    [word], [GRAD[i % len(GRAD)]])
        for n in (0, 1, 7, 8, 9, 15, 16, 17, 31, 32, 33, 311, 312, 313, 623, 624, 625, 1247):
            for bounds in (BOUNDS[0], BOUNDS[1], BOUNDS[8], BOUNDS[9]):
                for pattern in ([0xbf800000], [0x3f800000], SPECIAL):
                    add('rng-consumption-and-vector-tail', training, bounds, [n], [1], 0, pattern, GRAD)
        for shape, strides, offset in LAYOUTS:
            for bounds in (BOUNDS[0], BOUNDS[8], BOUNDS[9], BOUNDS[13]):
                for gs in (contiguous(shape), strides, [0] * len(shape)):
                    add('strided-and-overlapping-view', training, bounds, shape, strides, offset,
                        SPECIAL, GRAD, gs, 1)
        for bounds in INVALID_AND_OVERFLOW:
            for shape, words in [([0], [0]), ([], [0x3f800000]), ([], [0xbf800000]),
                                 ([4], [0x3f800000, 0xbf800000, 0, 0x7f800001])]:
                add('parameter-error-priority', training, bounds, shape, contiguous(shape), 0, words, GRAD)
    for cache in ('float32', 'float64'):
        for seed in SEEDS:
            for warmup in WARMUPS:
                add('normal-cache-preservation', True, BOUNDS[0], [17], [1], 0,
                    SPECIAL, GRAD, seed=seed, warmup=warmup, normal_cache=cache)
    assert len(rows) == 1826
    return rows
