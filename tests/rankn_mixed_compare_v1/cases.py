"""Fixed physical comparison inputs; only actual Torch supplies expected outputs."""
import copy
import importlib.util
from pathlib import Path

HERE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("mixed_compare_inherited_inputs", HERE.parent / "rankn_minmax_v1/cases.py")
base = importlib.util.module_from_spec(spec)
spec.loader.exec_module(base)
DTYPES, WIDTHS = base.DTYPES, base.WIDTHS
source, custom, snapshot, digest = base.source, base.custom, base.snapshot, base.digest
ACTIONS = {1: "eq", 2: "ne", 3: "lt", 4: "le", 5: "gt", 6: "ge"}


def cases():
    rows = copy.deepcopy(base.cases())
    for row in rows:
        row["actions"] = list(ACTIONS)
    for label, strides in [("dense", [256, 1]), ("stride2", [512, 2]), ("gapped", [259, 1])]:
        left = base.logical_words(custom(1, [256, 256], strides, words=[17], offset=0),
                                  [word for word in range(256) for _ in range(256)])
        right = base.logical_words(custom(1, [256, 256], strides, words=[29], offset=0),
                                   list(range(256)) * 256)
        rows.append(dict(id="bool-all65536-pairs-" + label, tensors=[left, right],
                         actions=list(ACTIONS), group="all-65536-raw-bool-pairs"))
    for rank in (0, 1, 4, 5, 32, 64):
        shape = [1] * rank
        if rank:
            shape[-1] = 33
        if rank > 1:
            shape[0] = 2
        for dtype in DTYPES:
            for position in (0, 1):
                leaf = source(0, shape, phase=2)
                other = source(dtype, shape if rank else [33], "gapped", 5)
                pair = [leaf, other] if position == 0 else [other, leaf]
                rows.append(dict(id=f"gradient-leaf-r{rank}-d{dtype}-p{position}", tensors=pair,
                    actions=list(ACTIONS), group="gradient-leaves-all-targets", gradient=dict(position=position, mode="leaf")))
    for rank in (5, 32, 64):
        shape = [2] + [1] * (rank - 2) + [3]
        leaf = source(0, shape, phase=3)
        view = dict(shape=list(reversed(leaf["shape"])), strides=list(reversed(leaf["strides"])), offset=leaf["offset"])
        for mode in ("view", "clone", "clone-view"):
            final_shape = view["shape"] if "view" in mode else shape
            for position in (0, 1):
                other = source(4 if position == 0 else 5, final_shape, "gapped", 5)
                pair = [leaf, other] if position == 0 else [other, leaf]
                rows.append(dict(id=f"gradient-{mode}-r{rank}-p{position}", tensors=pair,
                    actions=list(ACTIONS), group="retained-gradient-view-and-clone-inputs",
                    gradient=dict(position=position, mode=mode, view=view)))
        rows.append(dict(id=f"gradient-same-clone-r{rank}", tensors=[leaf, leaf], actions=list(ACTIONS),
                         group="same-gradient-clone-input-twice", same_input=True,
                         gradient=dict(position=0, mode="clone")))
    assert len(rows) == 1125 and len({row["id"] for row in rows}) == len(rows)
    assert sum(len(row["actions"]) for row in rows) == 6750
    return rows
