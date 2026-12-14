"""The original 496 geometry inputs plus division edge and raw-word matrices."""
import hashlib
import importlib.util
import json
from pathlib import Path
import random

HERE = Path(__file__).resolve().parent
ACTIONS = {1: 'div'}
EDGE = (0,0x80000000,1,0x80000001,2,0x80000002,0x007fffff,0x807fffff,
        0x00800000,0x80800000,0x00800001,0x3f000000,0xbf000000,0x3f7fffff,
        0x3f800000,0xbf800000,0x3f800001,0x3eaaaaab,0xbeaaaaab,0x40000000,
        0xc0000000,0x7f7fffff,0xff7fffff,0x7f800000,0xff800000,0x7fc00001,
        0xffc00002,0x7f800003,0xff800004,0x7fffffff,0xffffffff)


def load(path, name, expected=None):
    raw = path.read_bytes()
    if expected is not None and hashlib.sha256(raw).hexdigest() != expected:
        raise ValueError('frozen input recipe source changed')
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    exec(compile(raw, str(path), 'exec'), module.__dict__)
    return module


def digest(value):
    return hashlib.sha256(json.dumps(value, sort_keys=True, separators=(',', ':')).encode()).hexdigest()


def baseline():
    return load(HERE.parent / 'rankn_f32_binary/cases.py', 'f32div_fixed_original496',
                '49a1ab227f6539ac903783930fd494ef273edb3d51f652c0558a5b8cf85d29c9')


def snapshot(recipe):
    return baseline().snapshot(recipe)


def recipe(words, shape, strides, offset=1):
    data = [0x40a00000] * offset + list(words) + [0xc0a00000] * 3
    return dict(dtype=0, width=4, shape=list(shape), strides=list(strides), offset=offset,
                storage_elements=len(data), physical_hex=b''.join(x.to_bytes(4,'little') for x in data).hex())


def cases():
    base = baseline()
    oracle = load(HERE / 'oracle.py', 'f32div_independent_rational')
    rows = [{k:v for k,v in sample.items() if k != 'expected'} for sample in base.cases()]
    assert len(rows) == 496
    def add(name, left, right, same_handle=False):
        rows.append(dict(id=name,left=left,right=right,same_handle=same_handle,
                         rank=max(len(left['shape']),len(right['shape']))))
    n = len(EDGE)
    add('all-special-broadcast-matrix',recipe(EDGE,[n,1],[1,1]),recipe(EDGE,[1,n],[n,1]))
    add('all-special-transposed-matrix',recipe(EDGE,[1,n],[1,1]),recipe(EDGE,[n,1],[1,n]))
    for i, value in enumerate(EDGE):
        vector = recipe(EDGE,[n],[1])
        scalar = recipe([value],[],[],offset=2)
        add(f'special-{i:02d}-scalar-right',vector,scalar)
        add(f'special-{i:02d}-scalar-left',scalar,vector)
    rng=random.Random(0x1671531)
    for i in range(12):
        a=[rng.getrandbits(32) for unused in range(65)]
        b=[rng.getrandbits(32) for unused in range(65)]
        # Finite raw values isolate rounding and underflow from NaN selection.
        a=[x if (x & 0x7f800000)!=0x7f800000 else x & 0xff7fffff for x in a]
        b=[x if (x & 0x7f800000)!=0x7f800000 else x & 0xff7fffff for x in b]
        add(f'raw-finite-{i:02d}',recipe(a,[65],[1]),recipe(b,[65],[1],offset=3))
    for row in rows:
        row['expected']={'1':oracle.expected(row)}
    assert len(rows)==572 and len({r['id'] for r in rows})==572
    assert {r['rank'] for r in rows}==set(range(65))
    return rows
