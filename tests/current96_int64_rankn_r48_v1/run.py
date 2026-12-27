#!/usr/bin/env python3
"""Compare native int64 arithmetic with independent broadcast and modular laws."""
import argparse
import hashlib
import itertools
import json
import math
import operator
from pathlib import Path
import struct
import sys


RANKS = (0, 1, 4, 5, 6, 8, 16, 64)
VALUES = (-(1 << 63), (1 << 63) - 1, -3, 0, 2, 17)
OPERATIONS = {"add": operator.add, "sub": operator.sub, "mul": operator.mul}


def require(condition, message):
    if not condition:
        raise AssertionError(message)


def pin(raw):
    return {"bytes": len(raw), "sha256": hashlib.sha256(raw).hexdigest()}


def packed(values):
    return struct.pack("<" + "q" * len(values), *values)


def wrap(value):
    return ((value + (1 << 63)) % (1 << 64)) - (1 << 63)


def strides(shape):
    result, current = [], 1
    for extent in reversed(shape):
        result.append(current)
        current *= max(extent, 1)
    return tuple(reversed(result))


def coordinates(shape):
    return itertools.product(*(range(extent) for extent in shape))


def layout(rank, kind):
    shape = () if rank == 0 else (6,) if rank == 1 else (2,) + (1,) * (rank - 2) + (3,)
    physical = list(VALUES[:math.prod(shape)])
    geometry = strides(shape)
    if kind == "transpose":
        shape = (shape[-1],) + shape[1:-1] + (shape[0],)
        geometry = (geometry[-1],) + geometry[1:-1] + (geometry[0],)
    elif kind == "strided":
        geometry = tuple(2 * step for step in geometry)
        physical = [value for value in physical for _ in (0, 1)]
    elif kind == "overlap":
        geometry = (0,) + geometry[1:]
    elif kind == "empty":
        shape = (0,) + shape[1:]
        physical = []
        geometry = strides(shape)
    logical = [physical[sum(i * step for i, step in zip(index, geometry))]
               for index in coordinates(shape)]
    return shape, geometry, physical, logical


def broadcast(left_shape, left, right_shape, right, op, alpha=1):
    rank = max(len(left_shape), len(right_shape))
    a = (1,) * (rank - len(left_shape)) + tuple(left_shape)
    b = (1,) * (rank - len(right_shape)) + tuple(right_shape)
    shape = []
    for x, y in zip(a, b):
        require(x == y or x == 1 or y == 1, "independent broadcast geometry")
        shape.append(y if x == 1 else x)
    a_stride, b_stride = strides(a), strides(b)
    result = []
    for index in coordinates(shape):
        ai = sum((0 if extent == 1 else i) * step for i, extent, step in zip(index, a, a_stride))
        bi = sum((0 if extent == 1 else i) * step for i, extent, step in zip(index, b, b_stride))
        result.append(wrap(op(left[ai], wrap(alpha * right[bi]))))
    return tuple(shape), result


def execute(session, ht, rank, kind, form, operation, reverse=False, alpha=None):
    shape, geometry, physical, logical = layout(rank, kind)
    owned = []
    def make(values, dimensions):
        value = session.from_bytes(packed(values), dimensions, dtype=ht.int64)
        owned.append(value)
        return value
    try:
        if kind in ("contiguous", "empty"):
            left = make(physical, shape)
        else:
            storage = make(physical, (len(physical),))
            left = storage.as_strided(shape, geometry, 0)
            owned.append(left)
        if form == "python":
            right, right_shape, right_values = -3, (), [-3]
        elif form == "scalar":
            right_shape, right_values = (), [-3]
            right = make(right_values, right_shape)
        elif form == "row":
            right_shape = (shape[-1],) if shape else ()
            right_values = [VALUES[(i + 2) % len(VALUES)] for i in range(math.prod(right_shape))]
            right = make(right_values, right_shape)
        else:
            right_shape = shape
            right_values = [VALUES[-1 - (i % len(VALUES))] for i in range(math.prod(shape))]
            right = make(right_values, right_shape)
        before = left.to_bytes(), left.metadata().version
        op = OPERATIONS[operation]
        if alpha is not None:
            result = getattr(left, operation)(right, alpha=alpha)
            expected_shape, expected = broadcast(shape, logical, right_shape, right_values, op, alpha)
        elif reverse:
            result = op(right, left)
            expected_shape, expected = broadcast(right_shape, right_values, shape, logical, op)
        else:
            result = op(left, right)
            expected_shape, expected = broadcast(shape, logical, right_shape, right_values, op)
        owned.append(result)
        meta = result.metadata()
        require(meta.shape == expected_shape and meta.dtype is ht.int64, "broadcast shape and int64 dtype")
        observed = result.to_bytes()
        require(observed == packed(expected), "independent signed 64-bit wrap arithmetic")
        require(not result.requires_grad, "integer result is untracked")
        require((left.to_bytes(), left.metadata().version) == before, "left operand is unchanged")
        if form != "python":
            require(right.to_bytes() == packed(right_values), "right operand is unchanged")
        return {"shape": expected_shape, "strides": meta.strides, "result": observed.hex()}
    finally:
        seen = set()
        for value in reversed(owned):
            if id(value) not in seen:
                seen.add(id(value))
                value.release()


def main():
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument("--client", type=Path, required=True)
    parser.add_argument("--native", type=Path, required=True)
    parser.add_argument("--native-sha256", required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    sys.dont_write_bytecode = True
    client, native = args.client.resolve(strict=True), args.native.resolve(strict=True)
    require(pin(native.read_bytes())["sha256"] == args.native_sha256, "native identity")
    output = args.output.absolute()
    output.mkdir(parents=True, exist_ok=False)
    sys.path.insert(0, str(client))
    import heptatorch as ht
    require(Path(ht.__file__).resolve().is_relative_to(client), "selected client imported")
    rows = []
    for rank in RANKS:
        kinds = ["contiguous"] if rank == 0 else ["contiguous", "strided", "overlap", "empty"]
        if rank >= 2:
            kinds.append("transpose")
        for kind in kinds:
            with ht.TensorSession(native, expected_sha256=args.native_sha256,
                                  trace_directory=output / "wire" / (str(rank) + "-" + kind)) as session:
                population = [(form, op, rev, None) for form in ("python", "scalar", "row", "full")
                              for op in OPERATIONS for rev in (False, True)]
                population += [(form, op, False, alpha) for form in ("python", "full")
                               for op in ("add", "sub") for alpha in (-2, 0, (1 << 63) - 1)]
                for form, op, reverse, alpha in population:
                    row = dict(rank=rank, layout=kind, form=form, operation=op, reverse=reverse,
                               alpha=alpha, passed=False)
                    try:
                        row["observed"] = execute(session, ht, rank, kind, form, op, reverse, alpha)
                        require(session.audit(), "native ownership audit after cleanup")
                        row["passed"] = True
                    except Exception as error:
                        row.update(error_type=type(error).__name__, error=str(error))
                    rows.append(row)
                require(session.audit(), "final native ownership audit")
    passed = sum(row["passed"] for row in rows)
    result = dict(schema="heptatorch.int64-rankn.native-matrix.r48.v1",
                  status="PASS" if passed == len(rows) else "FAIL", cases=len(rows), passed=passed,
                  failed=len(rows) - passed, rows=rows, native=pin(native.read_bytes()),
                  client_files={p.relative_to(client).as_posix(): pin(p.read_bytes()) for p in client.rglob("*.py")},
                  qualifier=pin(Path(__file__).read_bytes()), native_executed=True, torch_executed=False,
                  reference="independent broadcast indexing and signed modular integer laws")
    (output / "RESULT.json").write_text(json.dumps(result, indent=2, sort_keys=True) + "\n")
    print(json.dumps({k: result[k] for k in ("status", "cases", "passed", "failed")}, sort_keys=True))
    return int(result["status"] != "PASS")


if __name__ == "__main__":
    raise SystemExit(main())
