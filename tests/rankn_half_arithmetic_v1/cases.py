"""Frozen raw half arithmetic inputs, independent of native output values."""
import hashlib
import importlib.util
import itertools
import json
import math
from pathlib import Path

HERE = Path(__file__).resolve().parent
BASE_PATH = HERE.parent / "rankn_half_compare_v1/half_inputs.py"
BASE_SHA256 = "866d6ed10504d600a8566d0dc689a89f90159f0e59a52775f8c16027245f4a36"
assert hashlib.sha256(BASE_PATH.read_bytes()).hexdigest() == BASE_SHA256
spec = importlib.util.spec_from_file_location("half_arithmetic_raw_inputs", BASE_PATH)
base = importlib.util.module_from_spec(spec)
exec(compile(BASE_PATH.read_bytes(), str(BASE_PATH), "exec"), base.__dict__)
ACTIONS = {1: "add", 2: "sub", 3: "mul", 4: "true_divide"}
OPCODES = {5: 183, 6: 184}


def digest(value):
    return hashlib.sha256(json.dumps(value, sort_keys=True, separators=(",", ":")).encode()).hexdigest()


def broadcast(left, right):
    rank = max(len(left), len(right))
    result = []
    for a, b in zip([1] * (rank - len(left)) + list(left), [1] * (rank - len(right)) + list(right)):
        if a == b:
            result.append(a)
        elif a == 1:
            result.append(b)
        elif b == 1:
            result.append(a)
        else:
            raise ValueError("incompatible broadcast")
    return result


def cases():
    rows = []

    def add(label, left, right, same=False, coverage=None):
        assert left["dtype"] == right["dtype"] and (not same or left == right)
        shape = broadcast(left["shape"], right["shape"])
        row = dict(id=label, dtype=left["dtype"], left=left, right=right, same_handle=same)
        row["expected"] = {str(a): dict(dtype=base.DTYPES[left["dtype"]][1],
            width=2, shape=shape, numel=math.prod(shape)) for a in ACTIONS}
        if coverage is not None:
            row["coverage"] = coverage
        rows.append(row)

    for dtype in (5, 6):
        prefix = "f16" if dtype == 5 else "bf16"
        for rank in range(65):
            shape = base.base_shape(rank)
            left = base.operand(dtype, shape, phase=rank % 32)
            add(f"{prefix}-r{rank:02d}-dense", left, base.operand(dtype, shape, phase=(rank + 9) % 32))
            add(f"{prefix}-r{rank:02d}-scalar-right", left, base.operand(dtype, [], phase=(rank + 13) % 32))
            add(f"{prefix}-r{rank:02d}-scalar-left", base.operand(dtype, [], phase=(rank + 23) % 32), left)
            add(f"{prefix}-r{rank:02d}-same-handle", left, dict(left), True)
            if rank:
                smaller = list(shape)
                smaller[0] = 1
                add(f"{prefix}-r{rank:02d}-broadcast", left, base.operand(dtype, smaller, phase=31-rank % 32))
        for rank in (1, 2, 3, 4, 8, 16, 32, 64):
            shape = base.base_shape(rank)
            for name, strides in (
                ("permuted", base.dense(shape, list(reversed(range(rank))))),
                ("step2", [2*n for n in base.contiguous(shape)]),
                ("overlap", [1]*rank), ("zero", [0]*rank)):
                add(f"{prefix}-r{rank:02d}-{name}", base.operand(dtype, shape, strides, 27),
                    base.operand(dtype, shape, phase=24))
            for axis in sorted({0, rank // 2, rank - 1}):
                empty, other = list(shape), list(shape)
                empty[axis], other[axis] = 0, 1
                add(f"{prefix}-r{rank:02d}-empty{axis}", base.operand(dtype, empty, phase=1),
                    base.operand(dtype, other, phase=2))
        for size in (0, 1, 2, 3, 4, 7, 8, 15, 16, 17, 31, 32, 33, 47, 63, 64, 65, 95, 96, 97):
            for name, left_step, right_step in (("dense", 1, 1), ("gapped-left", 2, 1),
                    ("gapped-right", 1, 2), ("zero-left", 0, 1), ("zero-right", 1, 0)):
                add(f"{prefix}-n{size:03d}-{name}", base.operand(dtype, [size], [left_step], 25),
                    base.operand(dtype, [size], [right_step], 29))
        for index, shape in enumerate(([2, 3, 2, 4], [1, 3, 2, 4], [2, 1, 2, 4], [2, 3, 1, 4],
                                       [2, 3, 2, 1], [1, 1, 2, 4], [1, 3, 1, 4], [1, 1, 1, 1])):
            n, c, h, w = shape
            layouts = {"c":base.contiguous(shape), "cl":[c*h*w,1,c*w,c]}
            for a,b in (("c","cl"),("cl","c"),("cl","cl")):
                add(f"{prefix}-channels-{index}-{a}-{b}", base.operand(dtype,shape,layouts[a],3),
                    base.operand(dtype,shape,layouts[b],24))
        pairs = list(itertools.product(base.SPECIAL[dtype], repeat=2))
        for batch in range(16):
            add(f"{prefix}-ieee-pairs-{batch:02d}",
                base.vector(dtype,[a for a,b in pairs[64*batch:64*(batch+1)]]),
                base.vector(dtype,[b for a,b in pairs[64*batch:64*(batch+1)]],1))
        for number,(shape,strides) in enumerate((([0,1<<62],[1,1]),
                ([1<<61,0,3],[3,3,1]),([0,3,1<<60],[1,0,3]))):
            empty=base.operand(dtype,shape,strides,1)
            scalar=base.operand(dtype,[],phase=13)
            add(f"{prefix}-huge-empty{number}-same",empty,dict(empty),True)
            add(f"{prefix}-huge-empty{number}-left",empty,scalar)
            add(f"{prefix}-huge-empty{number}-right",scalar,empty)
        for number,strides in enumerate(((1,1<<62,3),(1,(1<<62)+1,3),
                (1,(1<<63)-1,3),((1<<63)-1,3,(1<<62)+1))):
            empty=base.operand(dtype,[0,2,3],strides,1)
            normal=base.operand(dtype,[1,2,3],phase=9)
            add(f"{prefix}-wide-empty{number}-left",empty,normal)
            add(f"{prefix}-wide-empty{number}-right",normal,empty)
        for rank in (0, 1, 4, 8, 64):
            recipe = base.operand(dtype, base.base_shape(rank), phase=27)
            transformed = dict(recipe, shape=list(recipe["shape"]), strides=list(recipe["strides"]))
            if rank:
                for field in ("shape", "strides"):
                    transformed[field][0], transformed[field][-1] = transformed[field][-1], transformed[field][0]
            add(f"control-retained-{dtype}-{rank}", transformed, dict(transformed), True)
        unit=0x3c00 if dtype==5 else 0x3f80
        recovery = dict(dtype=dtype, width=2, shape=[4096, 1], strides=[0, 0], offset=0,
            storage_elements=1, physical_hex=unit.to_bytes(2, "little").hex())
        add(f"control-recovery-{dtype}", recovery, dict(recovery), True)
        for start in range(0,65536,4096):
            words=list(range(start,start+4096))
            other=[(40503*w+173)&65535 for w in words]
            left,right=base.vector(dtype,words),base.vector(dtype,other,1)
            for name,a,b in (("permutation",left,right),("identity",left,dict(left)),
                    ("unit-right",left,base.operand(dtype,[],words=(unit,))),
                    ("unit-left",base.operand(dtype,[],words=(unit,)),left)):
                add(f"{prefix}-allwords-{name}-{start:05d}",a,b,
                    coverage=dict(mode=name,start=start,words=4096))
    assert len({row["id"] for row in rows})==len(rows)
    return rows


def coverage(rows):
    return dict(cases=len(rows),dtype_cases={str(d):sum(r["dtype"]==d for r in rows) for d in (5,6)},
        ranks=sorted({len(r[side]["shape"]) for r in rows for side in ("left","right")}),
        actions={str(key): value for key, value in ACTIONS.items()},scalar_encodings_per_dtype=65536,
        full_cartesian_16bit_pair_product=False,
        output_layout_independently_predicted=False,
        numerical_oracle="actual pinned Torch CPU execution")

