"""Fixed public I64 unary inputs and route names; no numeric implementation or Torch import."""
import math
import struct

MIN = -(1 << 63)
MAX = (1 << 63) - 1
VALUES = (MIN, MIN + 1, MAX, MAX - 1, -7, 7, -1, 1, 0,
          (1 << 53) - 1, 1 << 53, (1 << 53) + 1, -((1 << 53) + 1))
ACTIONS = {1: "neg", 2: "abs", 3: "sign", 4: "bitwise_not"}
RANKS = (0, 1, 2, 4, 5, 16, 32, 64)
MODES = ("function", "method", "operator", "alias-function", "alias-method")
CASE_COUNT = 19
ACTION_COUNT = 76
LEGACY_COUNT = 16
RANKN_COUNT = 60
OWNER_COUNT = 172


def need(ok, message):
    if not ok:
        raise ValueError(message)


def strides_for(shape):
    result, step = [0] * len(shape), 1
    for axis in reversed(range(len(shape))):
        result[axis] = step
        step *= max(1, shape[axis])
    return result


def operand(shape, layout, values=VALUES):
    shape = list(shape)
    need(all(type(value) is int and MIN <= value <= MAX for value in values) and values,
         "nonempty complete signed input words")
    strides, offset = strides_for(shape), 0
    if layout == "permuted":
        need(len(shape) >= 2, "permutation needs two axes")
        order = list(range(len(shape)))
        order[0], order[-1] = order[-1], order[0]
        step = 1
        for axis in reversed(order):
            strides[axis] = step
            step *= max(1, shape[axis])
        offset = 1
    elif layout == "gapped":
        strides, offset = [2 * value for value in strides], 1
    elif layout == "zero":
        strides, offset = [0] * len(shape), 0
    elif layout == "overlap":
        strides, offset = [1] * len(shape), 1
    elif layout == "max-stride":
        need(shape and all(size == 1 for size in shape), "only singleton maximal stride")
        strides, offset = [MAX] * len(shape), 1
    else:
        need(layout == "dense", "fixed bounded layout")
    if math.prod(shape):
        count = offset + 1 + sum((size - 1) * stride for size, stride in zip(shape, strides))
    else:
        # Existing public metadata permits offset equal to extent, not beyond it.
        # This gate does not relabel the raw-kernel empty-overhang domain.
        count, offset = 2, 2
    need(0 < count <= 256 and len(shape) <= 64, "bounded complete physical input")
    raw = b"".join(struct.pack("<q", values[index % len(values)]) for index in range(count))
    return dict(dtype=2, width=8, shape=shape, strides=strides, offset=offset,
                storage_elements=count, physical_hex=raw.hex())


def cases():
    descriptions = []
    for rank in RANKS:
        shape = [] if rank == 0 else ([13] if rank == 1 else [2] + [1] * (rank - 2) + [7])
        descriptions.append(("rank-%02d-dense" % rank, operand(shape, "dense")))
    for rank, layout, values in ((2, "permuted", VALUES), (5, "permuted", VALUES),
                                 (2, "gapped", VALUES), (5, "zero", (0,)),
                                 (5, "overlap", VALUES)):
        descriptions.append(("rank-%02d-%s" % (rank, layout),
                             operand([2] + [1] * (rank - 2) + [3], layout, values)))
    for rank in (1, 5, 64):
        descriptions.append(("rank-%02d-max-stride" % rank,
                             operand([1] * rank, "max-stride", (MIN,))))
    for rank in (1, 5, 64):
        shape = [1] * rank
        shape[rank // 2] = 0
        descriptions.append(("rank-%02d-empty-at-extent" % rank, operand(shape, "gapped")))
    result = [dict(id=name, relation="same-handle", left=value, right=dict(value),
                   actions=[1, 2, 3, 4], expected_error=None)
              for name, value in descriptions]
    need(len(result) == CASE_COUNT and len({row["id"] for row in result}) == CASE_COUNT,
         "all nineteen unique fixed public unary inputs")
    for row in result:
        left, right = row["left"], row["right"]
        need(left == right and type(left["dtype"]) is int and left["dtype"] == 2
             and type(left["width"]) is int and left["width"] == 8
             and len(left["shape"]) == len(left["strides"]) <= 64
             and all(type(size) is int and 0 <= size < (1 << 63) for size in left["shape"])
             and all(type(stride) is int and 0 <= stride < (1 << 63) for stride in left["strides"])
             and 0 <= left["offset"] <= left["storage_elements"]
             and len(bytes.fromhex(left["physical_hex"])) == left["storage_elements"] * 8,
             "whole exact I64 descriptor including every physical word")
    return result


def plan():
    result = []
    for index, row in enumerate(cases()):
        result.append((row["id"], MODES[index % len(MODES)], len(row["left"]["shape"]) > 4))
    need(sum(2 for name, mode, rankn in result if not rankn) == LEGACY_COUNT
         and ACTION_COUNT - LEGACY_COUNT == RANKN_COUNT
         and CASE_COUNT * (3 + 4 + 2) + 1 == OWNER_COUNT,
         "exact original3 input/four output/two release Owner observations per case")
    return result


def routes(row, mode, input_rankn):
    need(type(input_rankn) is bool and input_rankn is (len(row["left"]["shape"]) > 4)
         and mode in MODES and row["actions"] == [1, 2, 3, 4] and row["expected_error"] is None
         and row["relation"] == "same-handle" and row["left"] == row["right"],
         "one actual unary operand and exact public route selection")
    return [dict(family="unary", case_id=row["id"], action=action, name=name,
                 opcode=157 if input_rankn or action in (3, 4) else 3,
                 method=mode, input_rankn=input_rankn)
            for action, name in ACTIONS.items()]
