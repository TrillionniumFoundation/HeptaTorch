#!/usr/bin/env python3
"""Fixed retained nonleaf AsStrided recipes; no Tensor result or gradient model."""
import copy
import hashlib
import importlib.util
import json
from pathlib import Path

HERE=Path(__file__).resolve().parent
ORIGINAL=HERE.parent/"rankn_strided_chained_layout_v1/cases.py"
ORIGINAL_SHA="452969397b819f0831ddd9c0077e1c2a631f58353506facd99ad3f9b4ffa32b6"
raw=ORIGINAL.read_bytes()
if hashlib.sha256(raw).hexdigest()!=ORIGINAL_SHA:raise ValueError("whole frozen1692 literal geometry population")
spec=importlib.util.spec_from_file_location("retained1908_fixed_original_geometries",ORIGINAL)
base=importlib.util.module_from_spec(spec);spec.loader.exec_module(base)
if ORIGINAL.read_bytes()!=raw:raise ValueError("entire original geometry producer unchanged")
canonical,digest=base.canonical,base.digest
SCHEMA="heptatorch.rankn-strided-retain-grad.population.v1"

def decorate(original,mode):
    row=copy.deepcopy(original)
    depth=row["chain_depth"]
    selected=list(range(depth)) if mode=="all" else (
        [0] if mode=="first" else ([depth-1] if mode=="final" else list(range(0,depth,2))))
    row.update(id="retain-"+mode+"-"+original["id"],schema=SCHEMA,
        original_geometry_id=original["id"],retention_mode=mode,retained_view_indices=selected,
        retain_leaf_before_views=True,repeat_retain_calls=2,
        clear_view_gradients_after_backward=1,retain_view_gradients=True)
    return row

def cases():
    original=base.cases()
    if len(original)!=1692 or base.digest(original)!="967ed0f5c71cee4e9610d30fac977fcf0cda8357316652a867db28baec6f73e9":
        raise ValueError("entire original1692 fixed population")
    rows=[decorate(row,"all") for row in original]
    selected=[row for row in original if row["family"]=="all-60-ranks" and len(row["leaf"]["shape"]) in (5,6,64)]
    if len(selected)!=72:raise ValueError("all fixed representative selective-retention geometries")
    rows.extend(decorate(row,mode) for row in selected for mode in ("first","final","alternating"))
    if len(rows)!=1908 or len({row["id"] for row in rows})!=1908:raise ValueError("entire fixed retained1908 population")
    return rows

def coverage(rows):
    return dict(cases=len(rows),backward_calls=sum(len(r["seeds"]) for r in rows),
        view_constructions=sum(len(r["views"]) for r in rows),
        retention_calls=sum(r["repeat_retain_calls"]*(int(r["retain_leaf_before_views"])+len(r["retained_view_indices"])) for r in rows),
        retained_view_targets=sum(len(r["retained_view_indices"]) for r in rows),
        retained_gradient_clear_assignments=sum(len(r["retained_view_indices"]) for r in rows),
        leaf_clear_assignments=len(rows),chain_depths=sorted({r["chain_depth"] for r in rows}),
        leaf_ranks=sorted({len(r["leaf"]["shape"]) for r in rows}),
        view_ranks=sorted({len(g["shape"]) for r in rows for g in r["views"]}),
        families={f:sum(r["family"]==f for r in rows) for f in sorted({r["family"] for r in rows})},
        retention_modes={f:sum(r["retention_mode"]==f for r in rows) for f in ("all","first","final","alternating")},
        detached_shared_version_mutations=sum(r["mutation"] is not None for r in rows),
        contiguous_intermediate_inputs=False,intermediate_grad_retention=True,
        numerical_expected_values_computed=False,actual_torch_executed=False,native_executed=False)

if __name__=="__main__":
    rows=cases();print(json.dumps(dict(schema=SCHEMA,population_sha256=digest(rows),**coverage(rows)),sort_keys=True))
