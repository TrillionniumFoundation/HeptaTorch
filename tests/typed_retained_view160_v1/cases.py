"""Normal typed retained-view recipes from the complete unchanged direct96 inputs."""
import copy
import hashlib
import importlib.util
import json
from pathlib import Path

HERE=Path(__file__).resolve().parent
DIRECT_SHA="e771c12c8f1ed7f84f707dc06c779b5eac0256e4d85519f15de293a530123210"
def canonical(value):
    return json.dumps(value,sort_keys=True,separators=(",",":"),allow_nan=False).encode()
def digest(value):
    return hashlib.sha256(canonical(value)).hexdigest()
def cases(original):
    path=HERE/"basis-direct96-cases.py"
    raw=path.read_bytes()
    if hashlib.sha256(raw).hexdigest()!=DIRECT_SHA:
        raise ValueError("complete fixed direct96 input source")
    spec=importlib.util.spec_from_file_location("retained160_complete_direct96_basis",path)
    direct=importlib.util.module_from_spec(spec);spec.loader.exec_module(direct)
    inherited=direct.cases(original)
    if len(inherited)!=96:raise ValueError("all complete direct96 input recipes")
    bases=[row for row in inherited if not row["release_view_before_backward"]]
    if len(bases)!=48:raise ValueError("all48 original dtype/rank/view/depth/clear combinations")
    rows=[]
    def make(parent,phase,standalone):
        row=copy.deepcopy(parent)
        if standalone:
            row["clone_depth"]=0
            row["retain_indices"]=[]
        depth=row["clone_depth"]
        row.update(id="typed-retained-view-d%d-r%d-%s-c%d-m%d-%s"%
            (row["dtype"],row["rank"],row["view_kind"],depth,1 in row["clear_after"],phase),
            source_direct96_recipe_id=parent["id"],
            source_direct96_population_sha256=direct.digest(inherited),
            view_retained=True,view_retain_repeats=2,view_retain_before_cloning=True,
            release_view_phase=phase,release_view_before_backward=phase=="before-first",
            backward_root="view" if standalone else "last-clone",
            native_backward_family=217 if standalone else 60025,
            release_order="held-gradients-then-reverse-clones-then-public-view-then-leaf-seeds",
            tensor_impl_weak_lifetime_observation=True,numerical_expectations_computed=False)
        return row
    for parent in bases:
        for phase in ("keep","before-first","after-first"):
            rows.append(make(parent,phase,False))
    for parent in bases:
        if parent["clone_depth"]==1:
            rows.append(make(parent,"keep",True))
    if len(rows)!=160 or len({row["id"] for row in rows})!=160:
        raise ValueError("complete160 distinct normal retained-view recipes")
    if sum(row["clone_depth"]==0 for row in rows)!=16:
        raise ValueError("exact16 standalone normal view backward cases")
    if direct.cases(original)!=inherited or path.read_bytes()!=raw:
        raise ValueError("complete direct96 source and recipes unchanged")
    return rows
def coverage(rows):
    return dict(cases=len(rows),dtypes=[5,6],ranks=[5,64],
        leaf_shape_tail=[2,3],view_kinds=["transpose","overlap-offset"],
        clone_depths=[0,1,2,3],release_view_phases=["keep","before-first","after-first"],
        clear_middle=[False,True],direct_view_calls=len(rows),
        clone_calls=sum(row["clone_depth"] for row in rows),
        clone_retain_calls=2*sum(row["clone_depth"] for row in rows),
        view_retain_calls=2*len(rows),backward_calls=4*len(rows),
        standalone_view_backwards=4*sum(row["clone_depth"]==0 for row in rows),
        clone_chain_backwards=4*sum(row["clone_depth"]>0 for row in rows),
        held_view_gradients=sum(4 if row["release_view_phase"]=="keep" else
            1 if row["release_view_phase"]=="after-first" else 0 for row in rows),
        nested_or_nonleaf_view_base=False,all_expected_values_require_actual_Torch=True)
