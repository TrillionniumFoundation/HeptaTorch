"""Fixed IEEE input recipes; numerical expectations come from actual Torch."""
import hashlib
import itertools
import json
import math

ACTIONS = {19: "trunc", 20: "floor", 21: "ceil", 22: "frac"}
DTYPES = {4: (8, "torch.float64", 3)}
SIGN = 1 << 63


def digest(value):
    return hashlib.sha256(json.dumps(value, sort_keys=True, separators=(",", ":")).encode()).hexdigest()


def contiguous(shape):
    result, step = [0] * len(shape), 1
    for axis in reversed(range(len(shape))):
        result[axis] = step
        step *= max(shape[axis], 1)
    return result


def words():
    # Signaling NaNs lead so the old public trunc defect fails the first case.
    magnitudes = [0x7ff0000000000001, 0x7ff0000000001234, 0x7ff7ffffffffffff,
                  0x7ff8000000000000, 0x7ff8000000001234, 0x7fffffffffffffff,
                  0, 1, 3, 0x000fffffffffffff, 0x0010000000000000,
                  0x7fefffffffffffff, 0x7ff0000000000000]
    # Immediate bit neighbors of .25, .5, 1, 2, 2**51, 2**52 and 2**53.
    for anchor in (0x3fd0000000000000, 0x3fe0000000000000, 0x3ff0000000000000,
                   0x4000000000000000, 0x4320000000000000,
                   0x4330000000000000, 0x4340000000000000):
        magnitudes.extend((anchor - 1, anchor, anchor + 1))
    return list(dict.fromkeys(value | sign for value in magnitudes for sign in (0, SIGN)))


def operand(shape, pattern=None, phase=0):
    pattern = words() if pattern is None else pattern
    elements = max(math.prod(shape), 1)
    data = b"".join(pattern[(index + phase) % len(pattern)].to_bytes(8, "little")
                    for index in range(elements))
    return dict(dtype=4, width=8, shape=list(shape), strides=contiguous(shape), offset=0,
                storage_elements=elements, physical_hex=data.hex())


def snapshot(recipe):
    raw = bytes.fromhex(recipe["physical_hex"])
    addresses = [recipe["offset"] + sum(i * stride for i, stride in zip(coordinate, recipe["strides"]))
                 for coordinate in itertools.product(*(range(size) for size in recipe["shape"]))]
    return dict(dtype="torch.float64", width=8, shape=recipe["shape"], strides=recipe["strides"],
                offset=recipe["offset"], numel=math.prod(recipe["shape"]), storage_bytes=len(raw),
                physical_hex=raw.hex(), logical_hex=b"".join(raw[8 * at:8 * at + 8] for at in addresses).hex(),
                version=0, is_view=False)


def cases():
    rows = []
    def add(name, recipe):
        rows.append(dict(id="legacy-f64-" + name, input=recipe))
    for index, word in enumerate(words()):
        add(f"scalar{index:02d}", operand([], [word]))
    for count in (1, 2, 3, 4, 7, 8, 9, 15, 16, 17, 31, 32, 33, 65, 129):
        add(f"vector{count}", operand([count], phase=count % 11))
    for rank, shape in ((2, [3, 17]), (3, [2, 3, 9]), (4, [2, 1, 3, 9])):
        add(f"rank{rank}", operand(shape, phase=rank))
    for rank in range(1, 5):
        shape = [2] * rank
        shape[rank // 2] = 0
        add(f"empty{rank}", operand(shape))
    exponent_words = [sign | (exponent << 52) | fraction
                      for exponent in range(2048) for sign in (0, SIGN)
                      for fraction in (0, 1, (1 << 51) - 1, (1 << 52) - 1)]
    add("all-exponent-classes", operand([len(exponent_words)], exponent_words))
    state, raw = 0x9e3779b97f4a7c15, []
    for unused in range(257):
        state = (state * 6364136223846793005 + 1442695040888963407) & ((1 << 64) - 1)
        raw.append(state)
    add("raw257", operand([257], raw))
    assert len(rows) == len({row["id"] for row in rows}) == 92
    assert {len(row["input"]["shape"]) for row in rows} == set(range(5))
    return rows
