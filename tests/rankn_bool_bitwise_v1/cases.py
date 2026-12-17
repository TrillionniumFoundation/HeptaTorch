"""Fixed Bool/I64 physical inputs; only actual Torch supplies result tensors."""
import importlib.util
import itertools
from pathlib import Path

HERE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("bool_bitwise_frozen_geometry", HERE.parent / "rankn_minmax_v1/cases.py")
base = importlib.util.module_from_spec(spec)
spec.loader.exec_module(base)
DTYPES, WIDTHS = base.DTYPES, base.WIDTHS
source, channels_source, snapshot, custom = base.source, base.channels_source, base.snapshot, base.custom
digest, logical_words = base.digest, base.logical_words
ACTIONS = {1: "bitwise_and", 2: "bitwise_or", 3: "bitwise_xor"}
PAIRS = tuple(itertools.product((1, 2), repeat=2))


def cases():
    rows = []
    def add(name, left, right, group, **options):
        rows.append(dict(id=name, tensors=[left, right], actions=[1, 2, 3], group=group, **options))
    for ld, rd in PAIRS:
        tag = f"d{ld}-d{rd}"
        for rank in range(65):
            shape = [1] * rank
            if rank: shape[-1] = 3
            if rank > 1: shape[0] = 2
            add(f"rank-{tag}-r{rank:02d}", source(ld, shape, "permuted", 2),
                source(rd, shape, "gapped", 5), "every-pair-every-rank")
        for ls, rs in itertools.product((False, True), repeat=2):
            add(f"promotion-{tag}-scalar{int(ls)}{int(rs)}", source(ld, [] if ls else [33], phase=6),
                source(rd, [] if rs else [33], phase=1), "all-rank0-categories")
        for index, (ls, lt, rs, rt) in enumerate([
            ([66], [2], [66], [1]), ([66], [1], [66], [2]),
            ([2, 33], [38, 1], [2, 33], [33, 1]), ([2, 33], [33, 1], [2, 33], [38, 1]),
            ([33, 2], [1, 38], [33, 2], [2, 1]), ([2, 33], [38, 1], [2, 33], [1, 2]),
            ([], [], [2, 33], [70, 2]), ([2, 33], [70, 2], [], []),
            ([2, 33], [0, 0], [2, 33], [0, 0]), ([2, 33], [33, 1], [2, 1], [1, 1]),
            ([2, 33], [1, 0], [1, 33], [0, 1]), ([3, 4], [1, 1], [3, 4], [4, 1]),
        ]):
            add(f"geometry-{tag}-{index}", custom(ld, ls, lt, phase=1), custom(rd, rs, rt, phase=4),
                "broadcast-zero-overlap-and-gapped")
        for index, (ls, rs) in enumerate([([0], [1]), ([2, 0, 3], [1, 0, 1]),
                                           ([0] * 64, [1] * 64), ([2, 0, 3], [])]):
            add(f"empty-{tag}-{index}", source(ld, ls, "gapped"), source(rd, rs, "permuted", 2), "empty")
        for rank in (1, 5, 32, 64):
            add(f"singleton-{tag}-r{rank}", source(ld, [1] * rank, "singleton-max-stride"),
                source(rd, [1] * rank, "singleton-max-stride", 1), "singleton-extreme-strides")
        for rank in (2, 5, 32, 64):
            shape = [1] * rank; shape[0], shape[-1] = 2, 3
            add(f"retained-{tag}-r{rank}", source(ld, shape, "gapped", 1), source(rd, shape, "permuted", 3),
                "retained-transposed-input-roots", views=[[0, rank - 1], [0, rank - 1]])
        for shape in ([2, 3, 2, 3], [2, 3, 2, 2, 3]):
            for gap in (1, 3):
                add(f"channels-{tag}-r{len(shape)}-g{gap}", channels_source(ld, shape, gap=gap, phase=1),
                    channels_source(rd, shape, gap=gap, phase=4), "channels-last")
        for count in (1, 7, 8, 9, 15, 16, 17, 31, 32, 33, 65):
            add(f"tail-{tag}-n{count}", source(ld, [count], phase=1), source(rd, [count], phase=4),
                "signed-extrema-and-vector-tails")
        for index, (ls, rs) in enumerate([([2, 3], [4, 3]), ([0, 3], [2, 3]),
                                           ([2, 1, 3], [4, 2]), ([1] * 63 + [2], [1] * 63 + [3])]):
            add(f"incompatible-{tag}-{index}", source(ld, ls), source(rd, rs), "broadcast-refusals")
    for dtype in (1, 2):
        for rank in (1, 5, 32, 64):
            shape = [1] * rank; shape[-1] = 33
            recipe = source(dtype, shape, "gapped", 2)
            add(f"same-input-d{dtype}-r{rank}", recipe, recipe, "same-public-input-twice", same_input=True)
    left_words = [a for a in range(256) for unused in range(256)]
    right_words = [b for unused in range(256) for b in range(256)]
    for layout, strides in (("dense", [256, 1]), ("permuted", [1, 256]), ("gapped", [513, 2])):
        left = logical_words(custom(1, [256, 256], strides, words=[17], offset=0), left_words)
        right = logical_words(custom(1, [256, 256], strides, words=[19], offset=0), right_words)
        add("all-Bool-byte-pairs-" + layout, left, right, "every-65536-Bool-byte-pair")
    for layout, strides in (("dense", [1]), ("stride2", [2]), ("zero", [0])):
        boolean = logical_words(custom(1, [256], strides, words=[255], offset=0), range(256))
        integer = source(2, [256], phase=1)
        for reverse in (False, True):
            pair = (integer, boolean) if reverse else (boolean, integer)
            add(f"all-Bool-bytes-mixed-{layout}-reverse{int(reverse)}", *pair, "Bool-byte-normalization-before-I64")
    assert len(rows) == len({row["id"] for row in rows}) == 465
    assert all(a in (1, 2, 3) for row in rows for a in row["actions"])
    return rows
