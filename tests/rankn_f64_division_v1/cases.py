"""The original 512 geometry inputs plus division edge and raw-word matrices."""
import hashlib
import importlib.util
import json
from pathlib import Path
import random

HERE = Path(__file__).resolve().parent
ACTIONS = {1: 'div'}
EDGE = (0x0,
        0x8000000000000000,
        0x1,
        0x8000000000000001,
        0x2,
        0x8000000000000002,
        0xfffffffffffff,
        0x800fffffffffffff,
        0x10000000000000,
        0x8010000000000000,
        0x10000000000001,
        0x3fe0000000000000,
        0xbfe0000000000000,
        0x3fefffffffffffff,
        0x3ff0000000000000,
        0xbff0000000000000,
        0x3ff0000000000001,
        0x3fd5555555555555,
        0xbfd5555555555555,
        0x4000000000000000,
        0xc000000000000000,
        0x7fefffffffffffff,
        0xffefffffffffffff,
        0x7ff0000000000000,
        0xfff0000000000000,
        0x7ff8000000000001,
        0xfff8000000000002,
        0x7ff0000000000003,
        0xfff0000000000004,
        0x7fffffffffffffff,
        0xffffffffffffffff)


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
    raw = (HERE.parent / "rankn_f64_binary_v1/oracle.py").read_bytes()
    if hashlib.sha256(raw).hexdigest() != "98c143ce249dc41fb00dcb6611cb7863d81f0b1c7d94bb5dcbf8afbe46c66aec":
        raise ValueError("frozen original binary64 recipe oracle changed")
    return load(HERE.parent / 'rankn_f64_binary_v1/cases.py', 'f64div_fixed_original512',
                '9d61a32342452c5f7d5f3e6c991c26d070f1f2a56c874807699c0340b72e4cd8')


def snapshot(recipe):
    return baseline().snapshot(recipe)


def recipe(words, shape, strides, offset=1):
    data = [0x4014000000000000] * offset + list(words) + [0xc014000000000000] * 3
    return dict(dtype=4, width=8, shape=list(shape), strides=list(strides), offset=offset,
                storage_elements=len(data), physical_hex=b''.join(x.to_bytes(8,'little') for x in data).hex())


def cases():
    base = baseline()
    oracle = load(HERE / 'oracle.py', 'f64div_independent_rational')
    rows = [{k:v for k,v in sample.items() if k != 'expected'} for sample in base.cases()]
    assert len(rows) == 512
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
    rng=random.Random(0x1661545)
    for i in range(12):
        a=[rng.getrandbits(64) for unused in range(65)]
        b=[rng.getrandbits(64) for unused in range(65)]
        # Finite raw values isolate rounding and underflow from NaN selection.
        a=[x if (x & 0x7ff0000000000000)!=0x7ff0000000000000 else x & 0xffefffffffffffff for x in a]
        b=[x if (x & 0x7ff0000000000000)!=0x7ff0000000000000 else x & 0xffefffffffffffff for x in b]
        add(f'raw-finite-{i:02d}',recipe(a,[65],[1]),recipe(b,[65],[1],offset=3))
    for row in rows:
        row['expected']={'1':oracle.expected(row)}
    assert len(rows)==588 and len({r['id'] for r in rows})==588
    assert {r['rank'] for r in rows}==set(range(65))
    return rows
