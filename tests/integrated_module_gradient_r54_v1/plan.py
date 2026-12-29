"""Finite Module gradient lifecycle population, frozen before native execution."""
REAL = ("float32", "float64", "float16", "bfloat16")
RANKS = (0, 1, 5, 64)
TRUTH = ("zero", "one", "none", "empty_list", "list", "empty_string", "string",
         "zero_float", "one_float", "native_zero", "native_one", "raising",
         "raising_missing", "native_ambiguous")


def plan():
    rows = []
    for dtype in REAL:
        for rank in RANKS:
            for shared in (False, True):
                for retained in (False, True):
                    for none in (False, True):
                        rows.append(dict(kind="bound", dtype=dtype, rank=rank,
                                         shared=shared, retained=retained, set_to_none=none))
    for dtype in REAL:
        for rank in (0, 5):
            for none in (False, True):
                rows.append(dict(kind="missing", dtype=dtype, rank=rank, set_to_none=none))
    for dtype in ("float32", "float64"):
        for rank in (1, 5):
            for none in (False, True):
                rows.append(dict(kind="tracked_leaf", dtype=dtype, rank=rank,
                                 set_to_none=none))
        for none in (False, True):
            rows.append(dict(kind="tracked_nonleaf", dtype=dtype, rank=1, set_to_none=none))
    for optimizer, dtype in (("SGD", "float32"), ("SGD", "float64"), ("Adam", "float32")):
        for none in (False, True):
            for retained in (False, True):
                rows.append(dict(kind="pipeline", dtype=dtype, rank=1,
                                 optimizer=optimizer, set_to_none=none, retained=retained))
    for value in TRUTH:
        rows.append(dict(kind="truthiness", dtype="float32", rank=1, value=value))
    for replica in (False, True):
        for bound in (False, True):
            rows.append(dict(kind="replica", dtype="float32", rank=1,
                             replica=replica, bound=bound, warning_error=False))
    rows.append(dict(kind="replica", dtype="float32", rank=1,
                     replica=True, bound=True, warning_error=True))
    assert len(rows) == 187
    for number, row in enumerate(rows, 1):
        row["name"] = f"{number:03d}-{row['kind']}-{row['dtype']}-r{row['rank']}"
    return rows
