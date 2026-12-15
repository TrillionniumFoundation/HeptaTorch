#!/usr/bin/env python3
"""Rebuild and combine the disjoint owned-momentum-view and maximize branches."""
import argparse
import hashlib
import importlib.util
import json
from pathlib import Path

HERE=Path(__file__).resolve().parent
PARENT_SHA="f2e8090e6bc1ca5fe3ef21f9bae708970acc9ea2a08a919f539f0742458394ae"
VIEW_SHA="7f39914d484b0e27b6a30785af3016f0961477cf53fa1207532fcc6ed52cb524"
MAXIMIZE_SHA="52894fa1048c5e544893c8b436f67ea235b7c68e696da315376d69814f6d41da"
SUPPORT_SHA="2b50371656b50df83e5010e1368ed1470f38b18f41ec590fe8b3aea84f942fb4"
VIEW_CHANGED={"tosgd_momentum_layout","tosgd_momentum_valid","rankn_views_base_private","rankn_views_admit"}
MAXIMIZE_CHANGED={"tosgd_word_valid","tosgd_config","tosgd_defaults","tosgd_occurrence"}

def load(path,label):
    spec=importlib.util.spec_from_file_location(label,path)
    module=importlib.util.module_from_spec(spec);spec.loader.exec_module(module);return module

def compose(parent):
    support=HERE.parent/"typed_owned_sgd_v1"/"compose.py"
    if hashlib.sha256(support.read_bytes()).hexdigest()!=SUPPORT_SHA:
        raise ValueError("fixed complete source validation support")
    check=load(support,"owned_combined_source_validator")
    need,read,identity,functions=check.need,check.read,check.identity,check.functions
    parent=Path(parent).absolute();raw=read(parent,PARENT_SHA);base=functions(raw,True)
    need(len(base)==2260,"exact whole common parent")
    view_path=HERE.parent/"typed_owned_momentum_view_v1"/"compose.py"
    maximum_path=HERE.parent/"typed_owned_sgd_maximize_v1"/"compose.py"
    inputs={str(p):identity(read(p)) for p in (parent,Path(__file__).resolve(),support,view_path,maximum_path)}
    view,view_report=load(view_path,"owned_combined_view_stage").compose(parent)
    maximum,maximum_report=load(maximum_path,"owned_combined_maximize_stage").compose(parent)
    need(identity(view)["sha256"]==VIEW_SHA and identity(maximum)["sha256"]==MAXIMIZE_SHA,
         "complete separately admitted branch identities")
    views,maxima=functions(view,True),functions(maximum,True)
    need(len(views)==2262 and len(maxima)==2267,"complete branch function censuses")
    need(set(base)<=set(views) and set(base)<=set(maxima),"every common parent function retained")
    view_changed={n for n in base if views[n]!=base[n]}
    maximum_changed={n for n in base if maxima[n]!=base[n]}
    need(view_changed==VIEW_CHANGED and maximum_changed==MAXIMIZE_CHANGED,
         "exact separately reviewed function deltas")
    need(not(view_changed&maximum_changed),"disjoint changed parent functions")
    view_added={n:body for n,body in views.items() if n not in base}
    maximum_added={n:body for n,body in maxima.items() if n not in base}
    need(len(view_added)==2 and len(maximum_added)==7 and not(set(view_added)&set(maximum_added)),
         "nine disjoint added functions")
    combined={}
    for name,body in base.items():
        combined[name]=views[name] if name in view_changed else maxima[name] if name in maximum_changed else body
    combined.update(view_added);combined.update(maximum_added)
    candidate=check.HEADER+b"".join(combined.values())
    after=functions(candidate,True)
    need(len(after)==2269 and list(after)==list(combined),"complete integrated function order")
    changes=view_changed|maximum_changed;additions=set(view_added)|set(maximum_added)
    need({n for n in base if after[n]!=base[n]}==changes,"exact eight changed parent bodies")
    for name in changes|additions:check.check_ssa(name,after[name])
    need(check.external(after)==check.external(base),"no new external runtime imports")
    # Project only complete bodies in each original branch's exact order.
    inverse_view=check.HEADER+b"".join(base[n] if n in maximum_changed else after[n] for n in views)
    inverse_maximum=check.HEADER+b"".join(base[n] if n in view_changed else after[n] for n in maxima)
    inverse_base=check.HEADER+b"".join(base[n] if n in changes else after[n] for n in base)
    need(inverse_view==view,"entire byte-for-byte view2262 branch inverse")
    need(inverse_maximum==maximum,"entire byte-for-byte maximize2267 branch inverse")
    need(inverse_base==raw,"entire byte-for-byte common2260 parent inverse")
    for branch_report in (view_report,maximum_report):
        need(branch_report["complete_parent_inverse"] is True,"original independent parent inverse retained")
        for path,row in branch_report["input_files"].items():
            need(path not in inputs or inputs[path]==row,"identical shared complete input "+path)
            inputs[path]=row
    for path,row in inputs.items():need(identity(read(path))==row,"complete producer input unchanged "+path)
    report=dict(schema="heptatorch.typed-owned-sgd.combined-source.v1",
        status="PASS_BOTH_COMPLETE_BRANCH_INVERSES",parent=identity(raw),source=identity(candidate),
        source_sha256=identity(candidate)["sha256"],parent_functions=2260,functions=2269,
        changed_parent_functions=sorted(changes),unchanged_parent_functions=2252,
        added_functions=list(view_added)+list(maximum_added),complete_parent_inverse=True,
        complete_view2262_inverse=True,complete_maximize2267_inverse=True,
        branches_regenerated_from_declared_inputs=True,input_files=inputs,
        branch_sources=dict(view2262=identity(view),maximize2267=identity(maximum)),
        branch_source_admissions=dict(view2262=view_report,maximize2267=maximum_report),
        new_opcodes=[],optimizer_algorithm_kind=3,existing_optimizer_opcodes=list(range(71,80)),
        genuine_view_opcode=159,storage_alias_147_contract_unchanged=True,
        ua_family_removed=False,old_optimizer_kinds_0_1_2_preserved=True,
        native_executed=False,actual_torch_executed=False,runtime_qualified=False,
        global_default_changed=False,full_pytorch_rewrite_complete=False)
    return candidate,report

def main():
    p=argparse.ArgumentParser();p.add_argument("--parent",required=True,type=Path)
    p.add_argument("--output",required=True,type=Path);a=p.parse_args()
    if a.output.exists():raise ValueError("fresh output directory required")
    source,report=compose(a.parent);a.output.mkdir(parents=True)
    (a.output/"aggregate.hepta").write_bytes(source)
    (a.output/"source-admission.json").write_text(json.dumps(report,sort_keys=True,indent=2)+"\n")
    print(json.dumps({k:report[k] for k in ("status","source_sha256","functions",
        "complete_parent_inverse","complete_view2262_inverse","complete_maximize2267_inverse")}))
if __name__=="__main__":main()

