#!/usr/bin/env python3
"""Reproduce the complete3700 order parent, then graft eight F64 parameter helpers."""
import argparse,contextlib,hashlib,importlib.util,io,json,runpy,stat,sys
from pathlib import Path
HERE=Path(__file__).resolve().parent
SOURCE={"bytes":11914640,"sha256":"756947746ecafa7a5f07683e954d894c5a85fb4e498487f4e26807ae316f33bc"}
PARENT={"bytes":11900931,"sha256":"3148c7516dbb3e3253f522e232b117a132fd3f8d9c1b61f073eca9b421897fdc"}
BASE={"bytes":11877133,"sha256":"24e1539a478c9a4c5409392c2e0bd775bb5532cb352d20193488f7ff9d4d3de3"}
SAVED={"bytes":11610531,"sha256":"44ccd9f062f180a3e9a540f9e83b04396ddf0b554a5e88e555f1431676002b15"}
ACTUAL_COMMON={"bytes":11900763,"sha256":"e9f1ce5fedf32ec56eedc73687686afeffeee02e78b4f614f9e4d48665b8cb03"}
FOCUSED_PROOF={"bytes":51718,"sha256":"fe5e6a2f1038b83dd86d40f8c8ab1217c9a96df90c6f515e6d134644c42c05ad"}
CHANGED=("owned_adam_audit_entry","owned_adam_fill_group","owned_adam_initialize","owned_adam_zero","owned_amsgrad_audit_state3","owned_amsgrad_audit_state4","owned_amsgrad_element","owned_amsgrad_initialize4")
ADDED=("adam_f64_element","adam_f64_gradient","adam_f64_lerp_layout","adam_f64_less","adam_f64_maximum","adam_f64_parameter","adam_f64_previous_amsgrad_element","adam_f64_amsgrad_element4")
IDENTITY=("st_dev","st_ino","st_size","st_mode","st_nlink","st_mtime_ns","st_ctime_ns")
PARTITION="source-package/basis-core3692/basis-core3675/basis-core3670/partition.py"
SUPPORT="source-package/basis-core3692/basis-core3675/basis-core3670/frozen-builder/tools/current_runtime/integrated_is_set_to1317_v1"
CHECKS="source-package/basis-mse3619-v5/basis-v4/basis-core3617"
def need(ok,message):
    if not ok:raise ValueError(message)
def pin(raw):return {"bytes":len(raw),"sha256":hashlib.sha256(raw).hexdigest()}
def encode(value):return (json.dumps(value,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def read(path):
    path=Path(path);before=path.lstat()
    need(stat.S_ISREG(before.st_mode) and before.st_nlink==1 and not path.is_symlink(),"ordinary complete input: "+str(path))
    raw=path.read_bytes();after=path.lstat()
    need(len(raw)==before.st_size and all(getattr(before,k)==getattr(after,k) for k in IDENTITY),"stable complete input: "+str(path))
    return raw
def write(path,raw):
    path=Path(path);path.parent.mkdir(parents=True,exist_ok=True)
    with path.open("xb") as f:f.write(raw)
    path.chmod(0o644);need(read(path)==raw,"whole output readback");return pin(raw)
def module(path,label):
    spec=importlib.util.spec_from_file_location(label,path);m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m);return m
def package(root,lock_name,wanted=None,count=None):
    root=Path(root).resolve(strict=True);lockraw=read(root/lock_name)
    if wanted is not None:need(pin(lockraw)==wanted,"whole immutable package lock")
    lock=json.loads(lockraw);items={lock_name:lockraw};modes={}
    for name,want in lock["files"].items():
        rel=Path(name);need(not rel.is_absolute() and ".." not in rel.parts and rel.as_posix()==name,"canonical package member")
        items[name]=read(root/rel);need(pin(items[name])==want,"whole package member "+str(root/rel))
    paths=list(root.rglob("*"))
    need(all(not p.is_symlink() for p in paths) and {p.relative_to(root).as_posix() for p in paths if p.is_file()}==set(items),"complete closed source population")
    if count is not None:need(len(items)==count,"whole frozen source population count")
    for name in items:
        modes[name]=stat.S_IMODE((root/name).stat().st_mode);need(modes[name]==0o644,"all frozen source modes0644")
    return root,items,modes
def focused(f64_package):
    F=module(Path(f64_package)/"check_source.py","f64_3708_original_focused_gate")
    proof=F.verify(Path(f64_package));need(pin(F.encode(proof))==FOCUSED_PROOF,"complete unchanged focused68 gate and five controls")
    components=json.loads(read(Path(f64_package)/"component-lock.json"))
    snapshot_raw,snapshot=F.decode_snapshot(read(Path(f64_package)/"parent-snapshot.json.gz.b64"),components["parent_snapshot_gzip"])
    need(snapshot["source"]==PARENT and snapshot["function_count"]==3700,"complete original parent function census")
    D=module(Path(f64_package)/"derive.py","f64_3708_original_focused_deriver")
    helpers,changes,derivations,originals=D.generate(Path(f64_package)/"original",snapshot["whole_function_index"])
    need(set(helpers)==set(ADDED) and set(changes)==set(CHANGED) and len(derivations)==13,"exact eight helpers/eight integration bodies and thirteen complete inverses")
    return proof,snapshot,helpers,changes,derivations,originals
def project(candidate,parent,before,current,helpers,changes,originals,snapshot,C):
    need(pin(parent)==PARENT and len(before)==3700 and set(before)==set(snapshot["whole_function_index"]),"complete actual parent census")
    need(all(pin(body.encode())==snapshot["whole_function_index"][name] for name,body in before.items()),"all3700 complete original parent function pins")
    need(len(current)==3708 and set(current)==set(before)|set(helpers) and not set(helpers)&set(before),"complete3708 function population")
    need({n for n in before if current[n]!=before[n]}==set(CHANGED),"only eight complete existing integration bodies change")
    need(all(current[n]==b for n,b in {**helpers,**changes}.items()),"all sixteen complete frozen new/changed bodies")
    suffix="".join(helpers.values()).encode();need(candidate.endswith(suffix),"all eight whole helpers form the exact appended suffix")
    recovered=candidate[:-len(suffix)]
    for name,body in reversed(list(changes.items())):
        old=before[name].encode();new=body.encode()
        need(old==originals[name].encode() and recovered.count(new)==1,"one entire changed body in complete inverse")
        recovered=recovered.replace(new,old,1)
    need(recovered==parent and C.functions(recovered.decode())==before,"whole11900931 parent byte inverse")
    regenerated=parent
    for name,body in changes.items():
        old=before[name].encode();need(regenerated.count(old)==1,"unique whole original body");regenerated=regenerated.replace(old,body.encode(),1)
    regenerated+=suffix
    need(regenerated==candidate and pin(candidate)==SOURCE,"whole candidate forward reproduction and fixed actual source")
    for name in ("owned_adam_config","owned_adam_word","owned_adam_create","owned_adam_group_payload","owned_adam_element","owned_amsgrad_element4"):
        need(current[name]==before[name],"original config/wire and both F32 tails unchanged")
    old_calls=sum(body.count('{"function":"') for body in before.values());new_calls=sum(body.count('{"function":"') for body in current.values())
    need(new_calls==old_calls+123,"exact123 additional direct source calls; global external capacity separately required")
    return {"parent":PARENT,"candidate":SOURCE,"complete_byte_inverse":True,"complete_forward_reproduction":True,
        "functions":3708,"changed_functions":sorted(changes),"added_functions":sorted(helpers),"unchanged_parent_functions":3692,
        "all3700_parent_function_pins_checked":True,"original_call_sites":old_calls,"candidate_call_sites":new_calls,"source_call_delta":123,
        "original_F32_carrier_and_math_unchanged":True,"full_precision_hyperparameters_qualified":False}
def compose(parent,actual_parent,basis_package,common_package,adam_package,mse_package,patch_package,actual_common,
            prior_native,f64_package,actual_current,output):
    _,inputs,modes=package(HERE,"source-lock.json",count=5);locks=json.loads(inputs["component-lock.json"])
    prior,prior_inputs,prior_modes=package(prior_native,"native-source-manifest.json",locks["prior_native_manifest"],15)
    f64,f64_inputs,f64_modes=package(f64_package,"source-lock.json",locks["f64_source_lock"],68)
    saved=read(parent);base=read(actual_parent);common=read(actual_common);original=read(actual_current)
    need(pin(saved)==SAVED and pin(base)==BASE and pin(common)==ACTUAL_COMMON and pin(original)==PARENT,"all four complete frozen source parents")
    basis=Path(basis_package).resolve(strict=True);common_native=Path(common_package).resolve(strict=True)
    output=Path(output).resolve()
    for root in (HERE.resolve(),prior,f64,basis,common_native,Path(adam_package).resolve(),Path(mse_package).resolve(),Path(patch_package).resolve()):
        need(output!=root and root not in output.parents,"fresh output outside every closed source package")
    output.mkdir(parents=True,exist_ok=False)
    old=module(prior/"source-package/compose.py","f64_3708_complete_original_order_composer")
    reproduced,oldproof=old.compose(parent,actual_parent,basis,common_native,adam_package,mse_package,patch_package,actual_common,output/"previous3700order")
    need(reproduced==original and oldproof["source"]==PARENT,"entire actual original3700 reproduced byte for byte")
    old_reader=module(prior/"source_admission.py","f64_3708_complete_original_order_admission")
    physical={}
    def bound(path,wanted=None):
        path=Path(path);raw=read(path);p=pin(raw)
        if wanted is not None:need(p==wanted,"whole physical original input")
        key=str(path.resolve());row={**p,"mode":stat.S_IMODE(path.stat().st_mode)}
        if key in physical:need(physical[key]==row,"whole repeated original physical input")
        physical[key]=row;return raw
    original3675,old_physical=old_reader.admit(output/"previous3700order",prior/"source-package",basis,common_native,adam_package,mse_package,patch_package,bound,
        saved_parent=parent,actual_parent=actual_parent,actual_common=actual_common)
    need(original3675["status"]=="PASS_COMPLETE_CORE3675_SOURCE_ONLY" and old_physical["status"]=="PASS_COMPLETE_PHYSICAL3700_ADAM_ORDER_AND_ORIGINAL_COMMON_CHAIN",
         "all original physical admission and full original3675 gates")
    old_physical_pin=write(output/"previous3700order-complete-admission.json",encode(old_physical))
    focused_proof,snapshot,helpers,changes,derivations,originals=focused(f64)
    write(output/"focused-f64-admission.json",encode(focused_proof))
    C=module(basis/CHECKS/"basis-call-checker.py","f64_3708_original_calls")
    S=module(basis/CHECKS/"basis-source-checker.py","f64_3708_original_source")
    SSA=module(basis/CHECKS/"basis-ssa-slot-checker.py","f64_3708_original_ssa")
    B=module(basis/CHECKS/"basis-dense-builder.py","f64_3708_original_dense")
    W=module(basis/"source-package/basis-mse3619-v5/compose.py","f64_3708_original_whole_inverse")
    before=C.functions(original.decode());candidate=original
    for name,body in changes.items():
        oldbody=before[name].encode();need(candidate.count(oldbody)==1,"one original entire integration body");candidate=candidate.replace(oldbody,body.encode(),1)
    candidate+="".join(helpers.values()).encode()
    current=C.functions(candidate.decode());projection=project(candidate,original,before,current,helpers,changes,originals,snapshot,C)
    dense=B.parse_source(candidate);need(dense["functions"]==3708 and {n:b.decode() for n,b in dense["definitions"].items()}==current,"entire original dense parser")
    highest=0
    for name,body in current.items():
        S.check_function(name,body.encode());slot=SSA.highest_slot(body.encode());need(slot<=2047,"original SSA ceiling");highest=max(highest,slot)
    calls=C.check_calls(before,current)
    origins=old.ancestors(basis,output/"previous3700order/previous3700",saved,C)
    expected={r["name"]:(r["source"],r["functions"]) for r in oldproof["all_seventeen_direct_whole_source_inverses"]}
    need(len(origins)==17 and {n:(pin(b),len(C.functions(b.decode()))) for n,b in origins.items()}==expected,"all seventeen complete original ancestor sources")
    direct=[W.whole_inverse(candidate,current,b,C,n) for n,b in origins.items()]
    need(all(r["complete_byte_inverse"] for r in direct),"all17 direct complete successor-to-ancestor byte inverses")
    del origins
    controls=[]
    def reject(name,callback):
        try:callback()
        except (ValueError,AssertionError,KeyError) as error:controls.append({"name":name,"status":"REJECTED","error":str(error)})
        else:raise ValueError("corrupt complete successor accepted: "+name)
    def test(raw):return project(raw,original,before,C.functions(raw.decode()),helpers,changes,originals,snapshot,C)
    reject("restored_F32_only_group_admission",lambda:test(candidate.replace(changes["owned_adam_fill_group"].encode(),before["owned_adam_fill_group"].encode(),1)))
    reject("removed_F64_initializer",lambda:test(candidate.replace(changes["owned_adam_initialize"].encode(),b"",1)))
    reject("removed_new_F64_element",lambda:test(candidate.replace(helpers["adam_f64_element"].encode(),b"",1)))
    reject("changed_unrelated_MSE",lambda:test(candidate.replace(current["mse_reduce_order_sum"].encode(),current["mse_reduce_order_sum"].encode().replace(b"fn mse_reduce_order_sum(",b"fn mse_reduce_order_sum_unexpected(",1),1)))
    reject("duplicate_complete_helper",lambda:test(candidate+helpers["adam_f64_less"].encode()))
    need(len(controls)==5,"five actual whole-source corruption controls")
    write(output/"aggregate.hepta",candidate)
    stream=io.StringIO();oldargv=sys.argv
    sys.argv=[str(basis/PARTITION),"--runtime",str(output/"aggregate.hepta"),"--rng",str(basis/SUPPORT/"rng03.hepta"),
        "--owners",str(basis/SUPPORT/"owners.hepta"),"--name","combined-core3708-adam-f64","--prefix","core3708adamf64","--output",str(output/"partition")]
    try:
        with contextlib.redirect_stdout(stream):
            try:runpy.run_path(str(basis/PARTITION),run_name="__main__")
            except SystemExit as end:need(end.code in (None,0),"entire original partition exit0")
    finally:sys.argv=oldargv
    part_raw=read(output/"partition/partition.json");partition=json.loads(part_raw)
    capacity_reader=module(common_native/"source_admission.py","f64_3708_original_partition_capacity")
    capacity_reader.capacity(partition,SOURCE,3708)
    for root,captured,permissions in ((HERE,inputs,modes),(prior,prior_inputs,prior_modes),(f64,f64_inputs,f64_modes)):
        for name,raw in captured.items():
            need(read(root/name)==raw and stat.S_IMODE((root/name).stat().st_mode)==permissions[name],"all complete own/prior/focused inputs and0644 modes unchanged")
    for path,want in physical.items():
        need(pin(read(Path(path)))=={"bytes":want["bytes"],"sha256":want["sha256"]} and stat.S_IMODE(Path(path).stat().st_mode)==want["mode"],"all original physical input bytes and modes reread")
    need(read(parent)==saved and read(actual_parent)==base and read(actual_common)==common and read(actual_current)==original and read(output/"aggregate.hepta")==candidate,"all four whole parents and candidate unchanged")
    report={"schema":"heptatorch.combined-core3708-adam-f64.source.v1","status":"PASS_COMPLETE_CORE3708_ADAM_F64_SOURCE_ONLY",
        "source":SOURCE,"parent":PARENT,"base":BASE,"saved_parent":SAVED,"actual_common":ACTUAL_COMMON,"functions":3708,
        "changed_functions":sorted(CHANGED),"added_functions":sorted(ADDED),"unchanged_parent_functions":3692,
        "whole_parent_projection":projection,"all_seventeen_direct_whole_source_inverses":direct,
        "complete_original_order3700_source_proof":oldproof,"original_order3700_source_proof_identity":pin(read(output/"previous3700order/source-admission.json")),
        "complete_original_order3700_physical_admission":old_physical,"original_order3700_physical_identity":old_physical_pin,
        "complete_focused_f64_proof":focused_proof,"focused_f64_proof_identity":FOCUSED_PROOF,"complete_focused_derivations":derivations,
        "all_original_order3700_producers_and_controls_executed":True,"all17_original_ancestor_gates_reexecuted":True,
        "only_eight_original_integration_bodies_changed":True,"all_L1_MSE_ND_cumsum_bodies_unchanged":True,
        "original_F32_config_wire_and_both_tails_unchanged":True,"negative_controls":controls,
        "dense_envelope":{k:dense[k] for k in ("functions","blocks","instructions")},"complete_call_ABI_and_DAG":calls,
        "highest_SSA_slot":highest,"original_SSA_ceiling":2047,"original_max_block_arguments":16,
        "complete_original_partition_report":partition,"partition_report_identity":pin(part_raw),"partition_stdout":stream.getvalue(),
        "source_inputs":{n:pin(v) for n,v in sorted(inputs.items())},
        "prior_native_inputs":{n:dict(pin(v),mode=prior_modes[n]) for n,v in sorted(prior_inputs.items())},
        "f64_source_inputs":{n:dict(pin(v),mode=f64_modes[n]) for n,v in sorted(f64_inputs.items())},
        "all_inputs_unchanged":True,"all_package_directories_closed":True,"all_frozen_source_modes_0644":True,
        "initial_hyperparameter_scope":"exact dyadic F32 option carriers widened to F64; original powuf bias domain retained",
        "nonexact_bias_domains_qualified":False,"full_precision_hyperparameters_qualified":False,
        "original_reference16_and_all_failures_preserved":True,"new_reference16_unchanged":True,
        "native_compilation_executed":False,"Torch_reference_executed":False,"native_numeric_executed":False,
        "numerical_qualification_transferred":False,"full35_status":"OPEN"}
    write(output/"source-admission.json",encode(report));return candidate,report
def main():
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,"invoke Python -I -S -B")
    p=argparse.ArgumentParser(allow_abbrev=False)
    for n in ("parent","actual-parent","basis-package","common-package","adam-package","mse-package","patch-package","actual-common","prior-native","f64-package","actual-current","output"):
        p.add_argument("--"+n,type=Path,required=True)
    a=p.parse_args();raw,d=compose(a.parent,a.actual_parent,a.basis_package,a.common_package,a.adam_package,a.mse_package,a.patch_package,a.actual_common,a.prior_native,a.f64_package,a.actual_current,a.output)
    c=d["complete_original_partition_report"]["partition_capacity"]
    print(json.dumps({"status":d["status"],"source":pin(raw),"functions":3708,"changed_functions":sorted(CHANGED),"added_functions":sorted(ADDED),"direct_ancestor_inverses":17,
        "units":c["units"],"external_call_sites":c["external_call_sites"],"global_patch_capacity":32768,"source_proof":pin(read(a.output/"source-admission.json")),"negative_controls":len(d["negative_controls"])}),flush=True)
if __name__=="__main__":main()
