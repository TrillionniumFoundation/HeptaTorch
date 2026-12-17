#!/usr/bin/env python3
"""Join exact elementary-chain and SGD quiet-NaN continuations on unified3112."""
import argparse,hashlib,importlib.util,json,stat,sys
from pathlib import Path
HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[2]
PARENT=dict(bytes=10173445,sha256="2ae27b3b1516be62b0a5383af6e26752917c11755bc51108cbc716b35fc08e17")
V1=dict(bytes=10209946,sha256="d88b921fda340370bc45ba425cedbdd2b77f37e9f0e776e412f9ab6d325cfa4a")
SGD_NAN=dict(bytes=10185161,sha256="8f46dc86faf40d79d34c43b263d5468b9c0870f9174ac147782a9987c6beb381")
def need(v,m):
    if not v:raise ValueError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def read(p):
    p=Path(p);a=p.lstat();need(stat.S_ISREG(a.st_mode) and not p.is_symlink() and a.st_nlink==1,"ordinary complete input")
    b=p.read_bytes();z=p.lstat();need(len(b)==a.st_size and all(getattr(a,k)==getattr(z,k) for k in ("st_dev","st_ino","st_mode","st_size","st_mtime_ns","st_ctime_ns")),"stable complete input");return b
def module(p,n):
    raw=read(p);s=importlib.util.spec_from_file_location(n,p);m=importlib.util.module_from_spec(s);s.loader.exec_module(m);need(read(p)==raw,"whole imported source unchanged");return m
def compose(parent_path):
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,"actual isolated source gate")
    parent=read(parent_path);need(pin(parent)==PARENT,"whole fixed3112 parent")
    lock_raw=read(HERE/"inputs-lock.json");lock=json.loads(lock_raw);need(lock["schema"]=="heptatorch.unified3124.nan-complete-inputs.v2","exact source lock")
    inputs={str(HERE/"inputs-lock.json"):pin(lock_raw)}
    for rel,want in lock["files"].items():
        need(not Path(rel).is_absolute() and ".." not in Path(rel).parts,"bounded complete input")
        p=ROOT/rel;need(pin(read(p))==want,"whole pinned source "+rel);inputs[str(p)]=want
    V=module(ROOT/"tools/current_runtime/unified3124_v1/compose.py","unified3124_complete_predecessor")
    predecessor,prior_report=V.compose(parent_path);need(pin(predecessor)==V1,"entire original joined3124 source regenerated")
    SG=module(ROOT/"tools/current_runtime/f64_sgd3118_nan_v2/source/graft.py","unified3124_original_SGD")
    source_index=SG.source_index();_,standalone,_,_=SG.compose(parent)
    N=module(ROOT/"tools/current_runtime/f64_sgd3118_nan_v2/apply-nan-continuation.py","unified3124_original_nan_fix")
    fixed_sgd,nan_report=N.apply(standalone);need(pin(fixed_sgd.encode())==SGD_NAN,"whole corrected standalone SGD3118 regenerated")
    patch_path=ROOT/"tools/current_runtime/f64_sgd3118_nan_v2/sgd-nan-continuation.json";patch_raw=read(patch_path);patch=json.loads(patch_raw)
    old=patch["old"].encode();new=patch["new"].encode();need(pin(old)=={k:patch["old_pin"][k] for k in ("bytes","sha256")} and pin(new)=={k:patch["new_pin"][k] for k in ("bytes","sha256")},"both complete value functions")
    need(predecessor.count(old)==1 and new not in predecessor,"one exact old SGD value body")
    source=predecessor.replace(old,new,1);need(source.replace(new,old,1)==predecessor,"whole predecessor3124 inverse")
    cg=module(ROOT/"tools/current_runtime/f64_elementary_chain3118_v1/graft.py","unified3124_nan_codec")
    before=cg.functions(predecessor);after=cg.functions(source);root=cg.functions(parent);fixed=cg.functions(fixed_sgd.encode())
    need(len(before)==len(after)==3124 and set(before)==set(after),"complete unchanged3124 population")
    need([n for n in before if before[n]!=after[n]]==["f64sgd2971_value"],"only entire SGD value function changes")
    need(after["f64sgd2971_value"]==fixed["f64sgd2971_value"],"identical whole standalone corrected implementation")
    need(prior_report["complete_parent_inverse"] and prior_report["all3124_function_SSA_checked"],"complete original join gate")
    c=module(ROOT/"tools/current_runtime/common2764_bool_bitwise_v1/compose.py","unified3124_nan_structure")
    structure=c.structural(parent,source)
    checker=module(ROOT/c.CHECKER,"unified3124_nan_SSA")
    for n,b in after.items():checker.check_function(n,b)
    parser=module(ROOT/"tools/current_runtime/integrated_is_set_to1317_v1/build_portable.py","unified3124_nan_parser")
    parsed=parser.parse_source(source)
    need(parsed["definitions"]==after and not parsed["imports"] and not parsed["exports"],"entire strict production envelopes")
    calls=module(ROOT/"tools/current_runtime/rankn_matmul_current3082_v1/basis-call-checker.py","unified3124_nan_calls")
    external=calls.check_calls({n:b.decode() for n,b in root.items()},{n:b.decode() for n,b in after.items()})
    changed=set(prior_report["changed_functions"]);added=set(prior_report["added_functions"])
    need(all(after[n]==root[n] for n in root if n not in changed),"all3106 original untouched functions")
    closure,closure_external=c.closure(after,sorted(changed|added),checker.external(root))
    forbidden=(b'"function":"putw"',b'"function":"terror"',b'"function":"typed_store"',b'"function":"so_put"',b"buffer.store(",b"buffer.store_bytes(",b"buffer.try_new(",b"owner.drop(")
    readonly={}
    for name,original_closure in prior_report["readonly_admission_closures"].items():
        reachable,ex=c.closure(after,[name],set());need(not ex and reachable==original_closure and all(after[n]==before[n] and not any(t in after[n] for t in forbidden) for n in reachable),"all complete original readonly closures "+name);readonly[name]=reachable
    need(len(readonly)==20,"all twenty original readonly roots")
    need(read(parent_path)==parent and SG.source_index()==source_index and read(patch_path)==patch_raw and read(HERE/"inputs-lock.json")==lock_raw and all(pin(read(p))==v for p,v in inputs.items()),"every original input unchanged")
    report=dict(schema="heptatorch.unified3124.nan-complete-source-join.v2",status="PASS_COMPLETE_SOURCE_INVERSE",parent=PARENT,source=pin(source),functions=3124,
        changed_functions=sorted(changed),added_functions=sorted(added),unchanged_parent_functions=3106,complete_parent_inverse=True,complete_predecessor3124_inverse=True,
        predecessor=V1,predecessor_admission=prior_report,corrected_standalone_sgd=SGD_NAN,sgd_nan_continuation=nan_report,complete_nan_patch=patch,
        inputs=inputs,all3124_function_SSA_checked=True,structure=structure,strict_source_parser={k:parsed[k] for k in ("functions","blocks","instructions")},
        exact_external_calls=external,complete_dependency_closure=closure,complete_external_dependency_closure=closure_external,readonly_admission_closures=readonly,
        all_complete_inputs_unchanged=True,native_executed=False,Torch_executed=False,runtime_qualified=False,previous_numerical_qualification_transferred=False,full_pytorch_rewrite_complete=False)
    return source,report
def main():
    p=argparse.ArgumentParser(allow_abbrev=False);p.add_argument("--parent",type=Path,required=True);p.add_argument("--output",type=Path,required=True);a=p.parse_args()
    source,report=compose(a.parent);a.output.mkdir(parents=True,exist_ok=False)
    (a.output/"aggregate.hepta").write_bytes(source);(a.output/"source-admission.json").write_text(json.dumps(report,sort_keys=True,indent=2)+"\n")
    print(json.dumps({k:report[k] for k in ("status","source","functions","complete_parent_inverse","complete_predecessor3124_inverse")},sort_keys=True),flush=True)
if __name__=="__main__":main()
