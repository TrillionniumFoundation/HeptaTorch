"""Frozen legal geometries and native diagnostic mutations for the owner fix."""
import hashlib
import json
import math
import struct

AD_OFFSETS = [24, 32, 40, 48, 56, 288, 384, 584, 592, 608, 616, 624, 632]
GEOMETRIES = [
    ('singleton', 1, [1], [1], 0),
    ('scalar', 1, [], [], 0),
    ('vector17', 17, [17], [1], 0),
    ('vector1025', 1025, [1025], [1], 0),
    ('step2', 1025, [513], [2], 0),
    ('step2-offset1', 1025, [512], [2], 1),
    ('transpose16x17', 272, [16, 17], [1, 16], 0),
    ('rank3', 30, [2, 3, 5], [15, 5, 1], 0),
    ('singleton-large-stride', 6, [2, 1, 3], [3, 99, 1], 0),
    ('overlap', 5, [3, 3], [1, 1], 0),
    ('zero-stride', 1, [33], [0], 0),
    ('zero-axis', 17, [2, 17], [0, 1], 0),
    ('empty', 0, [0], [1], 0),
    ('rank3-empty', 6, [2, 0, 3], [3, 3, 1], 0),
    ('empty-offset37', 2, [0], [9], 37),
    ('empty-offset-2pow30', 2, [0, 2], [17, 1], 1 << 30),
    ('empty-huge-stride', 2, [0, 3], [(1 << 63) - 1, 1], 5),
    ('scalar-offset7', 9, [], [], 7),
]
DTYPES = {0: 'float32', 4: 'float64', 5: 'float16', 6: 'bfloat16'}
WIDTHS = {0: 4, 4: 8, 5: 2, 6: 2}
WORDS = {
    0: [0, 0x80000000, 1, 0x7f800000, 0xff800000, 0x7fc12345, 0x3f800000],
    4: [0, 0x8000000000000000, 1, 0x7ff0000000000000, 0xfff0000000000000, 0x7ff8000000001234, 0x3ff0000000000000],
    5: [0, 0x8000, 1, 0x7c00, 0xfc00, 0x7e31, 0x3c00],
    6: [0, 0x8000, 1, 0x7f80, 0xff80, 0x7fc3, 0x3f80],
}
ONE = {0: 0x3f800000, 4: 0x3ff0000000000000, 5: 0x3c00, 6: 0x3f80}
TWO = {0: 0x40000000, 4: 0x4000000000000000, 5: 0x4000, 6: 0x4000}


def raw_input(dtype, count):
    return b''.join(WORDS[dtype][i % len(WORDS[dtype])].to_bytes(WIDTHS[dtype], 'little') for i in range(count))


def legal_specs():
    result = []
    for dtype in (5, 6):
        for name, base, shape, strides, offset in GEOMETRIES:
            result.append(dict(name='dtype%d/%s' % (dtype, name), dtype=dtype,
                               base=base, shape=shape, strides=strides, offset=offset))
    for dtype in (0, 4):
        for name, base, shape, strides, offset in (GEOMETRIES[0], GEOMETRIES[6]):
            result.append(dict(name='unchanged-dtype%d/%s' % (dtype, name), dtype=dtype,
                               base=base, shape=shape, strides=strides, offset=offset))
    return result


LEGAL = legal_specs()


def operations(spec):
    result = []
    if spec['base']:
        result.append(dict(kind='write', name='root', numeric=1.0, word=ONE[spec['dtype']]))
    result += [dict(kind='view', name='view', source='root'), dict(kind='view', name='alias', source='view')]
    if math.prod(spec['shape']):
        result.append(dict(kind='write', name='alias', numeric=2.0, word=TWO[spec['dtype']]))
    result += [dict(kind='release', name=name) for name in ('root', 'view', 'alias')]
    return result


FAULTS = []
for dtype in (5, 6):
    for target in ('root', 'view'):
        for field in AD_OFFSETS:
            FAULTS.append(dict(name='dtype%d/%s/forbidden-%d' % (dtype, target, field),
                dtype=dtype, kind='descriptor', target=target, field=field, value=1, with_view=True))
    for view, flag in ((0, 1), (1, 0), (2, 1), (1, 2), (3, 3), (0, 0)):
        FAULTS.append(dict(name='dtype%d/view-flags-%d-%d' % (dtype, view, flag), dtype=dtype,
            kind='view_flags', target='view', view=view, flag=flag, with_view=True))
    for view, flag in ((1, 0), (0, 1), (1, 1), (2, 2)):
        FAULTS.append(dict(name='dtype%d/orphan-flags-%d-%d' % (dtype, view, flag), dtype=dtype,
            kind='view_flags', target='root', view=view, flag=flag, with_view=False))
    for kind in ('odd-offset', 'out-of-storage', 'missing-root-index', 'wrong-root-incarnation',
                 'future-version', 'root-children-zero', 'root-children-two', 'root-retains-zero',
                 'root-retains-two', 'storage-strong-plus-one', 'version-strong-plus-one', 'tensor-span-plus-one'):
        FAULTS.append(dict(name='dtype%d/%s' % (dtype, kind), dtype=dtype, kind=kind, with_view=True))

COUNTS = dict(legal_cases=40, half_legal_cases=36, unchanged_dtype_cases=4, fault_controls=96,
              rollback_controls=4, native_sessions=140, strict_Torch_reference_rows=40)
assert len(LEGAL) == 40 and len(FAULTS) == 96
CASE_SHA256 = hashlib.sha256(json.dumps(dict(legal=LEGAL, faults=FAULTS, counts=COUNTS),
    sort_keys=True, separators=(',', ':')).encode()).hexdigest()
