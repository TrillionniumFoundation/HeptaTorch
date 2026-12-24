"""Deterministic I64 tensor shift inputs and independent integer expectations."""
import hashlib
import itertools
import json
import math
import struct

MASK = (1 << 64) - 1
MIN = -(1 << 63)
MAX = (1 << 63) - 1
ACTIONS = {1: "bitwise_and", 2: "bitwise_or", 3: "bitwise_xor",
           4: "bitwise_left_shift", 5: "bitwise_right_shift"}
VALUE_POOL = [MIN, MIN + 1, -((1 << 62) + 1), -(1 << 32), -257, -7, -2, -1,
              0, 1, 2, 3, 7, 255, (1 << 31) - 1, 1 << 32, MAX]
COUNT_POOL = [0, 1, 2, 7, 8, 15, 31, 32, 62, 63, 64, 65, 127, MAX, -1, MIN]


def need(ok, message):
    if not ok:
        raise ValueError(message)


def encode(value):
    return (json.dumps(value, sort_keys=True, indent=2, allow_nan=False) + "\n").encode()


def c_strides(shape):
    result, stride = [0] * len(shape), 1
    for axis in reversed(range(len(shape))):
        result[axis] = stride
        stride *= max(shape[axis], 1)
    return result


def strided(shape, strides=None, values=None, offset=1, physical_hex=None):
    shape = list(shape)
    strides = c_strides(shape) if strides is None else list(strides)
    need(len(shape) == len(strides) <= 64 and all(type(x) is int and 0 <= x <= MAX for x in shape + strides),
         "fixed bounded nonnegative I64 tensor geometry")
    count = math.prod(shape)
    elements = offset + sum((n - 1) * stride for n, stride in zip(shape, strides)) + 1 if count else 2
    need(elements <= 64, "largest input Storage is the explicit 64-count vector")
    if physical_hex is None:
        pool = VALUE_POOL if values is None else list(values)
        need(pool, "explicit nonempty physical value pool")
        raw = b"".join((pool[i % len(pool)] & MASK).to_bytes(8, "little") for i in range(elements))
    else:
        raw = bytes.fromhex(physical_hex)
        need(len(raw) == elements * 8, "exact shared physical storage length")
    return dict(dtype=2, width=8, shape=shape, strides=strides, offset=offset,
                storage_elements=elements, physical_hex=raw.hex())


def tensor(shape, values):
    need(math.prod(shape) == len(values), "exact dense logical input values")
    return strided(shape, values=values, offset=0)


def geometry(row):
    words = [row["dtype"], len(row["shape"]), row["offset"], row["storage_elements"],
             *row["shape"], *row["strides"]]
    return struct.pack("<" + "Q" * len(words), *words)


def pair(name, left, right, relation="independent", error=None):
    need(relation in ("independent", "same-handle", "shared-storage"), "fixed relation")
    return dict(id=name, relation=relation, left=left, right=right,
                actions=[1, 2, 3, 4, 5], expected_error=error)


def cases():
    rows = []
    for i, (left, right) in enumerate(((MIN, 0), (MIN, 1), (-1, 63), (MAX, 63),
                                      (MIN, -1), (MAX, 64), (3, 2), (-7, 1))):
        rows.append(pair("scalar-%02d" % i, tensor([], [left]), tensor([], [right])))
    rows.append(pair("all-valid-counts", tensor([len(VALUE_POOL), 1], VALUE_POOL),
                     tensor([1, 64], list(range(64)))))
    invalid = [64, 65, 127, 255, (1 << 31) - 1, (1 << 32) - 1, MAX, -1, -2, MIN]
    rows.append(pair("boundary-and-invalid-counts", tensor([len(VALUE_POOL), 1], VALUE_POOL),
                     tensor([1, len(invalid)], invalid)))
    rows.append(pair("permuted-rank3", strided([2, 3, 4], [1, 8, 2]),
                     strided([1, 3, 1], [3, 1, 1], COUNT_POOL)))
    rows.append(pair("zero-stride", strided([2, 3], [0, 1]),
                     strided([1, 3], [3, 1], COUNT_POOL)))
    rows.append(pair("overlap", strided([3, 3], [1, 1]),
                     strided([3, 3], [0, 1], COUNT_POOL)))
    rows.append(pair("singleton-huge-stride", strided([2, 1, 3], [3, MAX, 1]),
                     strided([1, 1, 3], [3, MAX, 1], COUNT_POOL)))
    cl = [12, 1, 6, 3]
    rows.append(pair("channels-last-both", strided([2, 3, 2, 2], cl),
                     strided([2, 3, 2, 2], cl, COUNT_POOL)))
    rows.append(pair("channels-last-vs-contiguous", strided([2, 3, 2, 2], cl),
                     strided([2, 3, 2, 2], values=COUNT_POOL)))
    for rank in (5, 16, 32, 63, 64):
        shape = [1] * rank
        shape[0], shape[-1] = 2, 3
        right = [1] * rank
        right[-1] = 3
        rows.append(pair("rank-%02d" % rank, strided(shape),
                         strided(right, values=COUNT_POOL)))
    rows.append(pair("empty-rank3", strided([2, 0, 3], offset=5),
                     strided([1, 1, 3], values=COUNT_POOL)))
    empty64 = [1] * 64
    empty64[31] = 0
    rows.append(pair("empty-rank64", strided(empty64, offset=5),
                     strided([1] * 64, values=COUNT_POOL)))
    rows.append(pair("incompatible-broadcast", strided([2, 3]),
                     strided([4, 3], values=COUNT_POOL), error=2))
    same = tensor([8], [0, 1, 2, 63, 64, -1, MIN, MAX])
    rows.append(pair("same-handle", same, dict(same), "same-handle"))
    left = strided([2, 2], [2, 1], [0, 1, 63, -1, MIN, MAX])
    right = strided([2, 2], [1, 2], physical_hex=left["physical_hex"])
    rows.append(pair("shared-transposed-storage", left, right, "shared-storage"))
    rows.append(pair("zero-values", tensor([3], [0, 0, 0]), tensor([3], [0, 63, MIN])))
    need(len(rows) == 27 and len({row["id"] for row in rows}) == len(rows), "exact finite case roster")
    return rows


def signed(word):
    return word if word < (1 << 63) else word - (1 << 64)


def scalar(action, left, right):
    if action == 1:
        return left & right
    if action == 2:
        return left | right
    if action == 3:
        return left ^ right
    count = signed(right)
    if action == 4:
        return ((left << count) & MASK) if 0 <= count < 64 else 0
    need(action == 5, "exact shift action")
    return (signed(left) >> (count if 0 <= count < 63 else 63)) & MASK


def broadcast_shape(left, right):
    rank = max(len(left), len(right))
    a, b = [1] * (rank - len(left)) + list(left), [1] * (rank - len(right)) + list(right)
    out = []
    for x, y in zip(a, b):
        if x != y and x != 1 and y != 1:
            return None
        out.append(y if x == 1 else x)
    return out


def logical_words(desc, target_shape=None):
    shape = desc["shape"] if target_shape is None else target_shape
    physical = bytes.fromhex(desc["physical_hex"])
    lead = len(shape) - len(desc["shape"])
    result = []
    for coordinates in itertools.product(*(range(n) for n in shape)):
        offset = desc["offset"]
        for axis, (size, stride) in enumerate(zip(desc["shape"], desc["strides"])):
            offset += (0 if size == 1 else coordinates[lead + axis]) * stride
        at = offset * 8
        need(0 <= at <= len(physical) - 8, "independent logical address lies in complete Storage")
        result.append(int.from_bytes(physical[at:at + 8], "little"))
    return result


def expected_logical(row, action):
    shape = broadcast_shape(row["left"]["shape"], row["right"]["shape"])
    if shape is None:
        return None
    left = logical_words(row["left"], shape)
    right = logical_words(row["right"], shape)
    return dict(shape=shape, logical_hex=b"".join(scalar(action, a, b).to_bytes(8, "little")
                                                for a, b in zip(left, right)).hex())


def case_identity():
    raw = encode(cases())
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())
