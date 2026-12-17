"""Fixed physical mixed-dtype join inputs; values are observed from actual Torch."""
import importlib.util
import itertools
from pathlib import Path

HERE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("join_promotion_input_geometry", HERE.parent / "rankn_join/cases.py")
base = importlib.util.module_from_spec(spec)
spec.loader.exec_module(base)
DTYPES, WIDTHS = base.DTYPES, base.WIDTHS
source, channels_source = base.source, base.channels_source
snapshot, geometry, digest = base.snapshot, base.geometry, base.digest


def cases():
    rows = []

    def add(name, tensors, action, dim, group):
        rows.append(dict(id=name, tensors=tensors, action=action, dim=dim, group=group))

    pairs = list(itertools.product(DTYPES, repeat=2))
    for left, right in pairs:
        tag = f"d{left}-d{right}"
        for layout, shape, action, dim in (
                ("dense", [2, 9], 1, 0), ("gapped", [3, 3], 1, 1),
                ("permuted", [2, 3], 2, 1), ("zero", [2, 3], 2, 2),
                ("overlap", [2, 3], 1, -1)):
            add(f"pair-{tag}-{layout}", [source(left, shape, layout, 1), source(right, shape, layout, 5)],
                action, dim, "ordered-pairs-and-layout")
        add(f"scalar-{tag}", [source(left, [], phase=8), source(right, [], phase=8)],
            2, -1, "scalar-stack")
        if left != right:
            add(f"skip-empty-{tag}", [source(left, [0]), source(right, [2, 3], "gapped")],
                1, 1, "empty-dtype-promotion")
            add(f"all-empty-{tag}", [source(left, [0]), source(right, [0])],
                1, -1, "empty-dtype-promotion")
            add(f"stack-empty-{tag}", [source(left, [2, 0, 3]), source(right, [2, 0, 3])],
                2, 1, "empty-dtype-promotion")
            for action in (1, 2):
                add(f"shape-refusal-{tag}-a{action}", [source(left, [2, 3]), source(right, [2, 4])],
                    action, 0, "mixed-shape-refusal")

    mixed = ((5, 6), (2, 4), (1, 5), (6, 0), (0, 4), (1, 2))
    for rank in range(1, 65):
        left, right = mixed[(rank - 1) % len(mixed)]
        shape = [1] * rank
        shape[-1] = 3
        if rank > 1:
            shape[0] = 2
        for action in (1, 2):
            if action == 2 and rank == 64:
                continue
            add(f"rank{rank:02d}-a{action}",
                [source(left, shape, "gapped", 2), source(right, shape, "permuted", 8)],
                action, rank // 2, "every-admitted-rank")

    for types in itertools.permutations((2, 5, 6)):
        for action in (1, 2):
            add("triple-" + "-".join(map(str, types)) + f"-a{action}",
                [source(dtype, [3, 9], phase=index + 3) for index, dtype in enumerate(types)],
                action, 1, "multi-input-promotion-order")
    for action in (1, 2):
        add(f"all-six-a{action}", [source(dtype, [2, 9], phase=index) for index, dtype in enumerate(DTYPES)],
            action, 0, "multi-input-promotion-order")

    for left, right in mixed:
        for shape in ([2, 3, 2, 3], [2, 3, 2, 2, 3]):
            for axis in range(len(shape)):
                add(f"channels-d{left}-d{right}-r{len(shape)}-axis{axis}",
                    [channels_source(left, shape, phase=2), channels_source(right, shape, phase=6)],
                    1, axis, "channels-last")

    for length in (1, 7, 8, 9, 15, 16, 17, 31, 32, 33):
        for layout in ("dense", "gapped", "zero"):
            half = source(5, [length], layout)
            half["physical_hex"] = "21fe" * half["storage_elements"]
            for action, axis in ((1, 0), (2, 0), (2, 1)):
                add(f"half-nan-n{length}-{layout}-a{action}-axis{axis}",
                    [half, source(0, [length], "dense", 2)], action, axis, "avx2-half-nan-boundary")

    for action in (1, 2):
        add(f"empty-list-a{action}", [], action, 0, "domain-refusal")
        add(f"dimension-min-a{action}", [source(2, [2, 3]), source(4, [2, 3])],
            action, -(1 << 63), "domain-refusal")
        add(f"dimension-max-a{action}", [source(5, [2, 3]), source(6, [2, 3])],
            action, (1 << 63) - 1, "domain-refusal")
    add("scalar-cat-mixed", [source(1, []), source(2, [])], 1, 0, "domain-refusal")
    assert len({row["id"] for row in rows}) == len(rows)
    return rows
