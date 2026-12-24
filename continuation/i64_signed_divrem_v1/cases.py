"""Fixed bounded I64 tensor operands; no Torch or native execution in this module."""
import hashlib
import itertools
import json
import math
import struct

MIN = -(1 << 63)
MAX = (1 << 63) - 1
MASK = (1 << 64) - 1
ACTIONS = {1: "add", 2: "sub", 3: "mul", 4: "floor_divide", 5: "remainder", 6: "fmod"}
DIVREM_ACTIONS = [4, 5, 6]
RANKS = (0, 1, 2, 4, 5, 16, 32, 64)
LEFT_VALUES = (MIN, MIN + 1, MAX, MAX - 1, -7, 7, -1, 1, 0, 17, -17, 1 << 53, -(1 << 53))
RIGHT_VALUES = (-1, 1, -2, 2, -3, 3, MIN, MAX, -7, 7, MIN + 1, MAX - 1)


def need(ok, message):
    if not ok:
        raise ValueError(message)


def digest(value):
    return hashlib.sha256(json.dumps(value, sort_keys=True, separators=(",", ":"),
                                     allow_nan=False).encode()).hexdigest()


def c_strides(shape):
    strides, step = [0] * len(shape), 1
    for axis in reversed(range(len(shape))):
        strides[axis] = step
        step *= max(1, shape[axis])
    return strides


def operand(shape, layout, values, phase=0):
    shape = list(shape)
    need(values and all(type(v) is int and MIN <= v <= MAX for v in values), "signed I64 inputs")
    strides, offset = c_strides(shape), 0
    if layout == "gapped":
        strides, offset = [2 * value for value in strides], 1
    elif layout == "permuted":
        order = list(range(len(shape)))
        if len(order) >= 2:
            order[0], order[-1] = order[-1], order[0]
        step = 1
        for axis in reversed(order):
            strides[axis] = step
            step *= max(1, shape[axis])
        offset = 1
    elif layout == "zero":
        strides, offset = [0] * len(shape), 1
    elif layout == "overlap":
        strides, offset = [1] * len(shape), 1
    elif layout == "max-stride":
        need(all(size == 1 for size in shape), "singleton max stride")
        strides, offset = [MAX] * len(shape), 1
    else:
        need(layout == "dense", "fixed layout")
    if math.prod(shape):
        count = offset + 1 + sum((size - 1) * stride for size, stride in zip(shape, strides))
    else:
        # Retain real backing bytes even when the logical iterator is empty.
        count, offset = 2, 5
    need(0 < count <= 256, "bounded physical Storage")
    raw = b"".join((values[(i + phase) % len(values)] & MASK).to_bytes(8, "little") for i in range(count))
    return dict(dtype=2, width=8, shape=shape, strides=strides, offset=offset,
                storage_elements=count, physical_hex=raw.hex())


def row(name, left, right, relation="independent", actions=None, error=None):
    return dict(id=name, relation=relation, left=left, right=right,
                actions=list(DIVREM_ACTIONS if actions is None else actions), expected_error=error)


def cases():
    result = []
    for rank in RANKS:
        shape = [] if rank == 0 else ([6] if rank == 1 else [2] + [1] * (rank - 2) + [3])
        for layout in ("dense", "gapped", "permuted"):
            result.append(row("rank-%02d-%s" % (rank, layout),
                              operand(shape, layout, LEFT_VALUES), operand(shape, layout, RIGHT_VALUES, 2),
                              actions=list(ACTIONS) if layout == "dense" else None))
    for rank in (1, 2, 5, 64):
        left_shape = [2] + [1] * (rank - 1) if rank > 1 else [1]
        right_shape = [1] * (rank - 1) + [3]
        result.append(row("broadcast-rank-%02d" % rank, operand(left_shape, "gapped", LEFT_VALUES),
                          operand(right_shape, "permuted", RIGHT_VALUES)))
    result.append(row("zero-stride-and-overlap", operand([2, 3], "zero", [-7]),
                      operand([2, 3], "overlap", [2, -3, 4, -5, 6])))
    for rank in (1, 5, 64):
        operand_row = operand([1] * rank, "max-stride", [-7])
        result.append(row("same-handle-rank-%02d" % rank, operand_row, dict(operand_row),
                          relation="same-handle", actions=list(ACTIONS)))
    shared = operand([2, 3], "gapped", [-7, 2, -3, 4, -5, 6, -8, 9])
    shared_alias = dict(shared, shape=[1, 3], strides=[0, shared["strides"][1]])
    result.append(row("shared-storage-broadcast", shared, shared_alias, relation="shared-storage"))
    for name, a, b in (("boundary-min-negative-one", MIN, -1),
                       ("boundary-mixed-sign", -7, 3),
                       ("boundary-zero-divisor", 7, 0),
                       ("boundary-min-zero-divisor", MIN, 0)):
        result.append(row(name, operand([], "dense", [a]), operand([], "dense", [b]),
                          error="zero_division" if b == 0 else None))
    # Late zero forces the real transaction to discard an already written output prefix.
    result.append(row("late-zero-divisor", operand([4], "dense", [-7, 7, MIN, MAX]),
                      operand([4], "dense", [3, -3, 0, -1]), error="zero_division"))
    result.append(row("expanded-zero-divisor", operand([2, 3], "permuted", LEFT_VALUES),
                      operand([1, 3], "zero", [0]), error="zero_division"))
    for rank in (1, 5, 64):
        empty_shape = [1] * rank
        empty_shape[rank // 2] = 0
        # Both broadcast orientations retain zero in the right physical Storage.
        result.append(row("empty-left-zero-rhs-%02d" % rank, operand(empty_shape, "gapped", [MIN]),
                          operand([], "dense", [0])))
        result.append(row("empty-right-zero-rhs-%02d" % rank, operand([], "dense", [MIN]),
                          operand(empty_shape, "permuted", [0])))
        result.append(row("empty-left-min-negative-one-%02d" % rank,
                          operand(empty_shape, "gapped", [MIN]), operand([], "dense", [-1])))
    result.append(row("shape-rejection", operand([2], "dense", LEFT_VALUES),
                      operand([3], "dense", RIGHT_VALUES), error="shape"))
    result.append(row("shape-rejection-before-zero", operand([2], "dense", LEFT_VALUES),
                      operand([3], "dense", [0]), error="shape"))
    need(len(result) == 50 and len({item["id"] for item in result}) == 50, "complete fixed50 cases")
    for item in result:
        need(item["relation"] in ("independent", "same-handle", "shared-storage"), "fixed relation")
        need(item["actions"] and all(type(action) is int and action in ACTIONS for action in item["actions"]),
             "fixed action population")
        for side in ("left", "right"):
            value = item[side]
            need(len(value["shape"]) == len(value["strides"]) <= 64, "rank and strides")
            need(len(bytes.fromhex(value["physical_hex"])) == value["storage_elements"] * 8,
                 "complete physical input bytes")
    return result


def geometry(value):
    values = [value["dtype"], len(value["shape"]), value["offset"], value["storage_elements"],
              *value["shape"], *value["strides"]]
    return struct.pack("<" + "Q" * len(values), *values)


def signed(word):
    return word - (1 << 64) if word >= (1 << 63) else word


def scalar_expected(action, left, right):
    need(type(action) is type(left) is type(right) is int and action in ACTIONS, "typed scalar model input")
    if action <= 3:
        value = left + right if action == 1 else left - right if action == 2 else left * right
        return signed(value & MASK)
    if right == 0:
        raise ZeroDivisionError("fixed integral zero divisor")
    if action == 4:
        return signed((left // right) & MASK)
    if action == 5:
        return left % right
    quotient = abs(left) // abs(right)
    quotient = -quotient if (left < 0) != (right < 0) else quotient
    return left - quotient * right
