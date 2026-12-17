"""Independent physical inputs and dimension lists; no expected numeric outputs."""
import hashlib
import importlib.util
import itertools
from pathlib import Path

BASE = Path(__file__).with_name("base_cases.py")
BASE_SHA = "e2c028eaac10e07cd5fe874e8a64aebdf84f8c5d75a277702e8c823983423512"
if hashlib.sha256(BASE.read_bytes()).hexdigest() != BASE_SHA:
    raise RuntimeError("unchanged original physical recipe source required")
spec = importlib.util.spec_from_file_location("fixed_i64_multi_physical_inputs", BASE)
base = importlib.util.module_from_spec(spec)
spec.loader.exec_module(base)
MASK, MIN, MAX = base.GEOMETRY_MASK, base.GEOMETRY_MIN, base.GEOMETRY_MAX
ACTIONS = {1:"sum", 3:"amin", 4:"amax"}
geometry, data, digest = base.geometry, base.data, base.digest


def cases():
    patterns = list(base.PATTERNS)
    rows = [base.recipe(rank, layout, patterns[(rank + index) % len(patterns)])
            for rank in range(65) for index,layout in enumerate(base.LAYOUTS)]
    rows.extend(row for row in base.cases()
                if row["layout"] in ("empty", "edge-vector", "edge-scalar"))
    for index,shape in enumerate(([0,0], [0,3], [3,0], [0,2,0],
                                  [1,0,2,1,0], [0]+[1]*63)):
        rows.append(dict(id=f"multiple-empty-{index:02d}",dtype=7,width=4,
                         shape=list(shape),strides=base.c_strides(shape),offset=2,
                         storage_elements=2,physical_hex=data([base.MIN,base.MAX]).hex(),
                         layout="multiple-empty",pattern="extrema"))
    assert len(rows) == 489 and len({r["id"] for r in rows}) == len(rows)
    return rows


def dimension_lists(row):
    rank = len(row["shape"])
    candidates = [[],[0],[-1]] if rank == 0 else [
        [], list(range(rank)), list(reversed(range(rank))), list(range(-rank,0)),
        list(range(0,rank,2)), list(range(1,rank,2)),
        [0], [rank-1], [-rank], [-1], [rank//2], [rank//2-rank],
    ]
    if rank > 1:
        candidates += [[0,rank-1],[rank-1,0],[-1,-rank]]
        selected=sorted({0,rank//2,rank-1})
        candidates.append([axis-rank if i%2 else axis for i,axis in enumerate(selected)])
    if 1 <= rank <= 4:
        candidates.extend(list(subset) for length in range(1,rank+1)
                          for subset in itertools.combinations(range(rank),length))
    if rank >= 33:
        candidates.extend(([31,32],[32,31],[-rank,31,-1]))
    unique=[]
    for dims in candidates:
        if dims not in unique:
            unique.append(dims)
    return unique


def requests(row):
    return [dict(action=action,name=name,dims=dims,keepdim=keep)
            for dims in dimension_lists(row) for keep in (False,True)
            for action,name in ACTIONS.items()]


def invalid_requests(row):
    rank=len(row["shape"])
    if not (rank in (0,1,4,5,31,32,63,64)
            and row["layout"] in ("dense","multiple-empty","edge-scalar")):
        return []
    width=max(1,rank)
    lists=[[0,0],[0,-width],[width-1,-1],[width],[-width-1],[MAX],[MIN]]
    unique=[]
    for dims in lists:
        if dims not in unique:
            unique.append(dims)
    return [dict(action=action,name=name,dims=dims,keepdim=keep)
            for dims in unique for keep in (False,True)
            for action,name in ACTIONS.items()]


if __name__ == "__main__":
    import json
    rows=cases()
    print(json.dumps(dict(cases=len(rows),reduction_calls=sum(len(requests(r)) for r in rows),
                          invalid_calls=sum(len(invalid_requests(r)) for r in rows),
                          cases_sha256=digest(rows)),sort_keys=True))
