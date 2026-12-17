"""Fixed raw inputs for actual Torch any/all; no numerical result is modeled."""
import importlib.util
from pathlib import Path

HERE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("logical_existing_input_geometry", HERE.parent / "rankn_arg_reduce_v1/cases.py")
base = importlib.util.module_from_spec(spec)
spec.loader.exec_module(base)
DTYPES = base.DTYPES
ACTIONS = {1: "any", 2: "all"}
digest, operand, snapshot = base.digest, base.operand, base.snapshot
contiguous, dense, number, special = base.contiguous, base.dense, base.number, base.special
base_shape, queries = base.base_shape, base.queries


def cases():
    rows = []

    def add(name, recipe, selected=None, **options):
        rows.append(dict(id=name, input=recipe,
                         queries=queries(len(recipe["shape"])) if selected is None else selected, **options))

    for dtype in DTYPES:
        prefix = "dtype" + str(dtype) + "-"
        for rank in range(65):
            add(prefix + f"rank{rank:02d}", operand(dtype, base_shape(rank), phase=rank))
        for rank in (1, 2, 4, 5, 16, 64):
            shape = base_shape(rank)
            for label, strides in (("permuted", dense(shape)), ("gapped", [step * 3 for step in contiguous(shape)]),
                                   ("overlap", [1] * rank), ("broadcast", [0] * rank)):
                add(prefix + f"rank{rank:02d}-{label}", operand(dtype, shape, strides, phase=rank + 2))
        empty_shapes = [[0], [0, 3], [2, 0, 3], [2, 3, 0], [0] * 64,
                        [2, *([1] * 30), 0, *([1] * 31), 3]]
        for index, shape in enumerate(empty_shapes):
            axes = list(dict.fromkeys((0, len(shape) // 2, len(shape) - 1, -1,
                                      *[i for i, size in enumerate(shape) if size == 0][:2])))
            add(prefix + f"empty{index}", operand(dtype, shape), queries(len(shape), axes))
        for index, word in enumerate(special(dtype)):
            add(prefix + f"scalar{index:02d}", operand(dtype, [], pattern=[word]))
        zero_words = [0] if dtype in (1, 2) else [0, 1 << (8 * DTYPES[dtype][0] - 1)]
        true_words = [2, 128, 255] if dtype == 1 else [number(dtype, -1), number(dtype, 1)]
        for length in (1, 7, 8, 9, 15, 16, 17, 31, 32, 33, 65, 129):
            all_false = [zero_words[index % len(zero_words)] for index in range(length)]
            all_true = [true_words[index % len(true_words)] for index in range(length)]
            last_true, last_false = list(all_false), list(all_true)
            last_true[-1], last_false[-1] = true_words[0], zero_words[0]
            for label, pattern in (("all-false", all_false), ("all-true", all_true),
                                    ("last-true", last_true), ("last-false", last_false)):
                add(prefix + f"{label}{length}", operand(dtype, [length], pattern=pattern))
        for rank in (4, 5, 64):
            add(prefix + f"retained-rank{rank}", operand(dtype, base_shape(rank), phase=rank), transpose=[0, rank - 1])
        bad_axes = [3, -4, -(1 << 63), (1 << 63) - 1]
        add(prefix + "invalid-axes", operand(dtype, [2, 3, 4]), queries(3, bad_axes)[4:])
        if dtype in (5, 6):
            words = list(range(65536))
        elif dtype == 1:
            words = list(range(256))
        elif dtype == 2:
            words = special(dtype)
        else:
            fraction, exponent = {0: (23, 8), 4: (52, 11)}[dtype]
            sign = 1 << (8 * DTYPES[dtype][0] - 1)
            words = [signed | (exp << fraction) | part for exp in range(1 << exponent)
                     for signed in (0, sign) for part in (0, 1, (1 << (fraction - 1)) - 1, (1 << fraction) - 1)]
        selected = [dict(action=action, mode=1, dim=1, keep=keep) for keep in (0, 1) for action in ACTIONS]
        add(prefix + "individual-raw-truth", operand(dtype, [len(words), 1], pattern=words), selected,
            exhaustive_16bit=dtype in (5, 6))
    for rank in (0, 5, 64):
        add(f"requires-grad-f32-rank{rank}", operand(0, base_shape(rank), phase=rank), requires_grad=True)
    assert len(rows) == len({row["id"] for row in rows})
    return rows
