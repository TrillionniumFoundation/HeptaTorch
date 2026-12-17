"""Two literal non-overlapping layouts at every rank5..64, each as view and clone."""
import importlib.util
import itertools
import math
from pathlib import Path

HERE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("layout240_complete_derivation", HERE / "derive.py")
derivation = importlib.util.module_from_spec(spec)
spec.loader.exec_module(derivation)
old = derivation.load(derivation.OLD + "cases.py", "layout240_original_literal_factory")
canonical, digest, recipe, contiguous, snapshot = (getattr(old, n) for n in
                                                ("canonical", "digest", "recipe", "contiguous", "snapshot"))


def cases():
    rows = []
    words = [0, 0x80000000, 0x3F800000, 0xC0000000, 0x7FC12345, 0x7F800000, 0xFF800000, 0x40400000]
    seed_words = ([0x3F800000, 0x40000000, 0x40400000, 0x40800000, 0x40A00000, 0x40C00000],
                  [0, 0xBF800000, 0x40000000, 0xC0400000, 0x40800000, 0xC0A00000])
    for rank in range(5, 65):
        left = rank // 3
        right = (left + rank // 2) % rank
        shape = [1] * rank
        shape[left], shape[right] = 3, 2
        for name, active in (("dense", (1, 3)), ("holes", (2, 9))):
            strides = [0 if (rank + axis) % 3 == 0 else 7 + 3*axis for axis in range(rank)]
            strides[left], strides[right] = active
            offset = rank % 3 + 1
            addresses = [offset + sum(i*s for i, s in zip(index, strides))
                         for index in itertools.product(*(range(size) for size in shape))]
            derivation.need(len(addresses) == len(set(addresses)) == math.prod(shape) == 6,
                            "six distinct literal factory storage addresses")
            extent = max(addresses) + 3
            physical = [words[i % len(words)] for i in range(extent)]
            leaf = recipe(shape, strides, physical, offset)
            seeds = [recipe(shape, contiguous(shape), values) for values in seed_words]
            for kind in ("view", "clone"):
                rows.append(dict(id=f"rank{rank:02d}-{name}-{kind}", kind=kind, leaf=leaf,
                    view=dict(dtype=0, shape=shape, strides=strides, offset=offset, storage_elements=extent),
                    seeds=seeds, clone_mode=0, retain_graph=[True, False],
                    actions=["before-retain", "retained", "after-backward0", "after-backward1", "after-clear"]))
    derivation.need(len(rows) == len({row["id"] for row in rows}) == 240, "complete240 unique cases")
    derivation.need({len(row["leaf"]["shape"]) for row in rows} == set(range(5, 65)), "every rank5 through64")
    return rows
