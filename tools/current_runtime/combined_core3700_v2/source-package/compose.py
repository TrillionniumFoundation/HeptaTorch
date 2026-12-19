#!/usr/bin/env python3
"""Reproduce both full common3692 descendants, then join their disjoint MSE/Adam bodies."""
import argparse,contextlib,hashlib,importlib.util,io,json,runpy,stat,sys
from pathlib import Path
HERE=Path(__file__).resolve().parent
PARENT={"bytes":11877133,"sha256":"24e1539a478c9a4c5409392c2e0bd775bb5532cb352d20193488f7ff9d4d3de3"}
SAVED={"bytes":11610531,"sha256":"44ccd9f062f180a3e9a540f9e83b04396ddf0b554a5e88e555f1431676002b15"}
ADAM={"bytes":11881356,"sha256":"7049c2cea429ba39588158e8423b5e8bd133df9a0cec43a87874e6c7bc180fc2"}
ADAM_PROOF={"bytes":851465,"sha256":"5dc080c8f27e033c9f48a3d5fc29bc654b15f6645122dc591d8ce94be98e5000"}
MSE={"bytes":11896540,"sha256":"a213233bbec3aca864469ce882d654ed68585e9c2a813ed22bce8fbd85df861a"}
CORE_PROOF={"bytes":691935,"sha256":"4e1273fadb2758b5023cec62378ab0fa5caa5b75563dca0c1211787df14c8870"}
A_CHANGED=("owned_adam_new_step","owned_adam_step_exponent","owned_adam_apply")
A_ADDED=("adam_default_previous_step_exponent","adam_default_f64_step_exponent","adam_default_increment_step")
M_CHANGED=("mse3602_tensor",)
M_ADDED=("mse_reduce_order_element","mse_reduce_order_cascade","mse_reduce_order_lane","mse_reduce_order_sum","mse_reduce_order_tensor")
PARTITION="source-package/basis-core3692/basis-core3675/basis-core3670/partition.py"
SUPPORT="source-package/basis-core3692/basis-core3675/basis-core3670/frozen-builder/tools/current_runtime/integrated_is_set_to1317_v1"
IDENTITY=("st_dev","st_ino","st_size","st_mode","st_nlink","st_mtime_ns","st_ctime_ns")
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
    path.chmod(0o644);need(read(path)==raw,"whole output readback")
    return pin(raw)
def module(path,label):
    spec=importlib.util.spec_from_file_location(label,path);value=importlib.util.module_from_spec(spec);spec.loader.exec_module(value);return value
def package(root,lock_name,wanted=None,closed=True):
    root=Path(root).resolve(strict=True);lock_raw=read(root/lock_name)
    if wanted is not None:need(pin(lock_raw)==wanted,"whole package lock")
    locked=json.loads(lock_raw)
    inputs={lock_name:lock_raw};modes={lock_name:stat.S_IMODE((root/lock_name).stat().st_mode)}
    for name,want in locked["files"].items():
        rel=Path(name);need(not rel.is_absolute() and ".." not in rel.parts and rel.as_posix()==name,"canonical package relative path")
        inputs[name]=read(root/rel);modes[name]=stat.S_IMODE((root/rel).stat().st_mode)
        need(pin(inputs[name])==want,"whole package source: "+str(root/rel))
    if closed:
        paths=list(root.rglob("*"));need(all(not p.is_symlink() for p in paths),"no source symlinks")
        need({p.relative_to(root).as_posix() for p in paths if p.is_file()}==set(inputs),"complete closed source population")
    need(all(value==0o644 for value in modes.values()),"every frozen source file, including its lock, has original0644 mode")
    return root,inputs,modes
def projections(candidate,original,adam,mse,before,current,a_suffix,m_suffix,C):
    need(candidate.endswith(a_suffix+m_suffix),"exact two complete helper suffixes")
    a_projection=candidate[:-len(m_suffix)]
    need(a_projection.count(current["mse3602_tensor"].encode())==1,"one entire MSE body in Adam projection")
    a_projection=a_projection.replace(current["mse3602_tensor"].encode(),before["mse3602_tensor"].encode(),1)
    need(a_projection==adam,"whole candidate projection exactly equals executed Adam3695")
    m_projection=candidate[:-len(a_suffix+m_suffix)]
    for name in reversed(A_CHANGED):
        need(m_projection.count(current[name].encode())==1,"one entire Adam body in MSE projection")
        m_projection=m_projection.replace(current[name].encode(),before[name].encode(),1)
    m_projection+=m_suffix
    need(m_projection==mse,"whole candidate projection exactly equals executed MSE3697")
    recovered=m_projection[:-len(m_suffix)]
    recovered=recovered.replace(current["mse3602_tensor"].encode(),before["mse3602_tensor"].encode(),1)
    need(recovered==original,"whole original common3692 source inverse")
    need(len(current)==3700 and set(current)==set(before)|set(A_ADDED)|set(M_ADDED) and
         {n for n in before if current[n]!=before[n]}==set(A_CHANGED)|set(M_CHANGED),
         "exact four replacements, eight additions and all3688 other current bodies unchanged")
    return {"whole_Adam3695_projection":pin(a_projection),"whole_MSE3697_projection":pin(m_projection),
            "whole_common3692_projection":pin(recovered),"all_three_complete_byte_inverses":True}
def compose(parent,actual_parent,basis_package,adam_package,mse_package,output):
    _,inputs,modes=package(HERE,"source-lock.json")
    need(len(inputs)==5,"exact focused five-file producer")
    locks=json.loads(inputs["component-lock.json"])
    base,base_inputs,base_modes=package(basis_package,"native-source-manifest.json",locks["basis_native_manifest"],True)
    aroot,ainputs,amodes=package(adam_package,"source-lock.json",locks["Adam_source_lock"])
    mroot,minputs,mmodes=package(mse_package,"source-lock.json",locks["MSE_source_lock"])
    need(len(base_inputs)==364 and len(ainputs)==12 and len(minputs)==25,"complete original/component source populations")
    saved=read(parent);original=read(actual_parent)
    need(pin(saved)==SAVED and pin(original)==PARENT,"both full immutable parent sources")
    output=Path(output).resolve()
    for root in (HERE.resolve(),base,aroot,mroot):
        need(output!=root and root not in output.parents,"fresh output outside every input package")
    output.mkdir(parents=True,exist_ok=False)
    A=module(aroot/"compose.py","core3700_original_Adam3695")
    adam,aproof=A.compose(parent,output/"adam3695",base/"source-package",actual_parent)
    apin=write(output/"adam3695/source-admission.json",encode(aproof))
    need(pin(adam)==ADAM and apin==ADAM_PROOF and aproof["status"]=="PASS_COMPLETE_ADAM_DEFAULT_STEP3695_SOURCE_ONLY" and
         aproof["functions"]==3695 and aproof["complete_original_common3692_composer_executed"] and
         aproof["actual_original_source_reproduced"] and aproof["all_original_source_controls_reexecuted"] and
         aproof["whole_common3692_source_inverse"] and aproof["exact_original_F32_exponent_alias_inverse"] and
         aproof["all_inputs_unchanged"] and aproof["all_source_modes_preserved"] and
         len(aproof["negative_controls"])==4 and all(r["status"]=="REJECTED" for r in aproof["negative_controls"]),
         "whole executed Adam3695 producer and every original source predicate")
    core=aproof["complete_original_common3692_source_proof"]
    need(pin(encode(core))==CORE_PROOF and core["functions"]==3692 and core["source"]==PARENT and
         core["whole_parent_byte_inverse"] and core["all_original_source_controls_reexecuted"] and
         core["all_inputs_unchanged"] and len(core["source_inputs"])==353 and
         len(core["all_seventeen_whole_source_inverses"])==17 and
         all(r["complete_byte_inverse"] for r in core["all_seventeen_whole_source_inverses"]),
         "complete original691935-byte parent proof, all17 inverses and all353 sources reexecuted")
    reproduced=read(output/"adam3695/common3692/aggregate.hepta")
    need(reproduced==original,"full actual common source reproduced")
    M=module(mroot/"compose.py","core3700_original_MSE3697")
    mse,mproof=M.compose(output/"adam3695/common3692/aggregate.hepta",base,output/"mse3697")
    mpin=pin(read(output/"mse3697/source-admission.json"))
    need(pin(mse)==MSE and mproof["status"]=="PASS_COMPLETE_MSE_SUM_ORDER_SOURCE_ONLY" and mproof["functions"]==3697 and
         mproof["whole_previous_source_byte_inverse"] and mproof["L1_all_original_bytes_unchanged"] and
         mproof["all_Adam_Saved_gradient_Version_bodies_unchanged"] and mproof["all_inputs_unchanged"] and
         len(mproof["source_inputs"])==25 and mproof["previous_source_input_count"]==364 and
         len(mproof["negative_controls"])==5 and all(r["status"]=="REJECTED" for r in mproof["negative_controls"]),
         "whole executed MSE3697 producer including original capacity gate and five controls")
    checks=base/"source-package/basis-mse3619-v5/basis-v4/basis-core3617"
    C=module(checks/"basis-call-checker.py","core3700_calls");S=module(checks/"basis-source-checker.py","core3700_source")
    SSA=module(checks/"basis-ssa-slot-checker.py","core3700_ssa");B=module(checks/"basis-dense-builder.py","core3700_dense")
    W=module(base/"source-package/basis-mse3619-v5/compose.py","core3700_whole_inverse")
    before=C.functions(original.decode());a=C.functions(adam.decode());m=C.functions(mse.decode())
    need(len(before)==3692 and len(a)==3695 and len(m)==3697 and
         {n for n in before if a[n]!=before[n]}==set(A_CHANGED) and
         {n for n in before if m[n]!=before[n]}==set(M_CHANGED) and not set(A_CHANGED)&set(M_CHANGED) and
         not set(A_ADDED)&set(M_ADDED),"disjoint actual complete component changes")
    a_suffix=b"".join(a[n].encode() for n in A_ADDED);m_suffix=b"".join(m[n].encode() for n in M_ADDED)
    need(adam.endswith(a_suffix) and mse.endswith(m_suffix),"entire original helper suffixes")
    candidate=adam.replace(before["mse3602_tensor"].encode(),m["mse3602_tensor"].encode(),1)+m_suffix
    current=C.functions(candidate.decode())
    projection=projections(candidate,original,adam,mse,before,current,a_suffix,m_suffix,C)
    need(len(candidate)==11900763,"exact additive combined source extent")
    for n in A_CHANGED+A_ADDED:need(current[n]==a[n],"every complete Adam body equals actual donor")
    for n in M_CHANGED+M_ADDED:need(current[n]==m[n],"every complete MSE body equals actual donor")
    for n in ("l1loss3595_reduce","gradient_direct","incoming_describe","record_body"):
        need(current[n]==before[n],"L1 and all MSE gradient/Saved lifecycle bodies unchanged: "+n)
    previous=module(base/"source-package/basis-core3692/compose.py","core3700_frozen_ancestor_reader")
    prior_inputs=previous.source_inputs()
    previous_root=output/"adam3695/common3692/previous-core3692"
    ancestors=previous.common_ancestors(prior_inputs,saved,read(previous_root/"common3675/aggregate.hepta"),C)
    for name,relative in (("mse3608","basis3608/aggregate.hepta"),("mse_core3617","core3617/aggregate.hepta"),
                          ("mse_hooked3619","hooked3619/aggregate.hepta"),("mse3619","aggregate.hepta")):
        ancestors[name]=read(previous_root/"mse3619"/relative)
    ancestors["previous_core3692"]=read(previous_root/"aggregate.hepta")
    ancestors["mse3619_v5"]=read(output/"adam3695/common3692/mse3619-v5/aggregate.hepta")
    expected={r["name"]:r for r in core["all_seventeen_whole_source_inverses"]}
    need(set(ancestors)==set(expected) and len(ancestors)==17 and
         all(pin(raw)==expected[name]["source"] and len(C.functions(raw.decode()))==expected[name]["functions"]
             for name,raw in ancestors.items()),"all17 complete ancestor sources reproduced under their original pins")
    direct_inverses=[W.whole_inverse(candidate,current,raw,C,name) for name,raw in ancestors.items()]
    need(len(direct_inverses)==17 and all(r["complete_byte_inverse"] for r in direct_inverses),
         "new combined source directly recovers all17 complete ancestors")
    del ancestors
    dense=B.parse_source(candidate)
    need(dense["functions"]==3700 and {n:b.decode() for n,b in dense["definitions"].items()}==current,"whole original dense parser")
    highest=0
    for name,body in current.items():
        S.check_function(name,body.encode());slot=SSA.highest_slot(body.encode())
        need(slot<=2047,"unchanged SSA ceiling");highest=max(highest,slot)
    calls=C.check_calls(before,current)
    controls=[]
    def reject(name,callback):
        try:callback()
        except (ValueError,AssertionError) as error:controls.append({"name":name,"status":"REJECTED","error":str(error)})
        else:raise ValueError("corrupted combined source admitted: "+name)
    def test_projection(raw):
        projections(raw,original,adam,mse,before,C.functions(raw.decode()),a_suffix,m_suffix,C)
    reject("removed_MSE_callee",lambda:test_projection(candidate.replace(current["mse3602_tensor"].encode(),before["mse3602_tensor"].encode(),1)))
    reject("removed_default_Adam_constructor",lambda:test_projection(candidate.replace(current["owned_adam_new_step"].encode(),before["owned_adam_new_step"].encode(),1)))
    missing=dict(current);del missing["adam_default_previous_step_exponent"]
    reject("removed_original_F32_fallback",lambda:C.check_calls(before,missing))
    missing_mse=dict(current);del missing_mse["mse_reduce_order_element"]
    reject("removed_checked_MSE_reader",lambda:C.check_calls(before,missing_mse))
    reject("reordered_whole_helper_suffix",lambda:test_projection(candidate[:-len(a_suffix+m_suffix)]+m_suffix+a_suffix))
    reject("duplicate_MSE_helper",lambda:B.parse_source(candidate+current["mse_reduce_order_sum"].encode()))
    need(len(controls)==6,"six complete join rejection controls")
    write(output/"aggregate.hepta",candidate)
    stream=io.StringIO();oldargv=sys.argv
    sys.argv=[str(base/PARTITION),"--runtime",str(output/"aggregate.hepta"),"--rng",str(base/SUPPORT/"rng03.hepta"),
              "--owners",str(base/SUPPORT/"owners.hepta"),"--name","combined-core3700","--prefix","core3700","--output",str(output/"partition")]
    try:
        with contextlib.redirect_stdout(stream):
            try:runpy.run_path(str(base/PARTITION),run_name="__main__")
            except SystemExit as end:need(end.code in (None,0),"whole original partition exit0")
    finally:sys.argv=oldargv
    partition_raw=read(output/"partition/partition.json");partition=json.loads(partition_raw);cap=partition["partition_capacity"]
    need(partition["status"]=="SOURCE_CHECKED_NATIVE_NOT_RUN" and partition["source_sha256"]==pin(candidate)["sha256"] and
         cap["status"]=="PASS_SOURCE_ONLY" and cap["source"]==pin(candidate) and cap["functions"]==3700 and
         cap["global_patch_capacity"]==32768 and cap["external_call_sites"]<=32768 and cap["units"]<=64 and
         cap["complete_original_partition_source_inverse"] and cap["all_original_unit_limits_preserved"] and
         cap["whole_aggregate_bytes_unchanged"] and cap["all_complete_function_bodies_unchanged"] and
         cap["original_topological_order_unchanged"] and cap["unchanged_support_sources"] and
         cap["partition_derivation"]["complete_original_file_inverse"] and
         cap["partition_derivation"]["original_outer_source_manifest_body_ABI_DAG_and_unit_checks_preserved"] and
         cap["partition_derivation"]["all_original_limits_preserved"] and not cap["numerical_qualification_granted"],
         "complete original source partition with every existing capacity and unit predicate")
    for root,captured,permissions in ((HERE,inputs,modes),(base,base_inputs,base_modes),(aroot,ainputs,amodes),(mroot,minputs,mmodes)):
        for name,raw in captured.items():
            need(read(root/name)==raw and stat.S_IMODE((root/name).stat().st_mode)==permissions[name],
                 "complete input bytes and actual mode unchanged: "+str(root/name))
    need(read(parent)==saved and read(actual_parent)==original and read(output/"aggregate.hepta")==candidate,
         "all complete parent and combined source bytes unchanged")
    report={"schema":"heptatorch.combined-core3700.source.v1","status":"PASS_COMPLETE_CORE3700_SOURCE_ONLY",
      "parent":PARENT,"saved_parent":SAVED,"source":pin(candidate),"functions":3700,
      "changed_functions":list(A_CHANGED+M_CHANGED),"added_functions":list(A_ADDED+M_ADDED),"unchanged_parent_functions":3688,
      "component_sources":{"Adam3695":pin(adam),"MSE3697":pin(mse)},
      "whole_component_projections":projection,"whole_parent_byte_inverse":True,
      "all_seventeen_direct_whole_source_inverses":direct_inverses,"all17_original_parent_controls_reexecuted":True,
      "complete_Adam_source_proof":aproof,"Adam_source_proof_identity":apin,
      "complete_MSE_source_proof":mproof,"MSE_source_proof_identity":mpin,
      "complete_original_parent_proof_identity":CORE_PROOF,"complete_original353_source_population_preserved":True,
      "all_complete_component_producers_executed":True,"all_original_source_controls_reexecuted":True,
      "L1_whole_body_unchanged":True,"all_original_MSE_gradient_Version_Saved_bodies_unchanged":True,
      "all_other_optimizer_and_cumsum_and_ND_bodies_unchanged":True,"negative_controls":controls,
      "complete_call_ABI_and_DAG":calls,"dense_envelope":{k:dense[k] for k in ("functions","blocks","instructions")},
      "highest_SSA_slot":highest,"original_SSA_ceiling":2047,"original_max_block_arguments":16,
      "complete_original_partition_report":partition,"partition_report_identity":pin(partition_raw),"partition_stdout":stream.getvalue(),
      "source_inputs":{n:pin(v) for n,v in sorted(inputs.items())},
      "original_native_package_inputs":{n:dict(pin(v),mode=base_modes[n]) for n,v in sorted(base_inputs.items())},
      "Adam_source_inputs":{n:dict(pin(v),mode=amodes[n]) for n,v in sorted(ainputs.items())},
      "MSE_source_inputs":{n:dict(pin(v),mode=mmodes[n]) for n,v in sorted(minputs.items())},
      "all_inputs_unchanged":True,"all_actual_source_modes_preserved":True,
      "original_same_parent63_FAIL4_preserved":True,"original_fixed_references_unchanged":True,
      "native_compilation_executed":False,"Torch_reference_executed":False,"native_numeric_executed":False,
      "numerical_qualification_transferred":False,"full35_status":"OPEN"}
    write(output/"source-admission.json",encode(report))
    return candidate,report
def main():
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,"invoke Python -I -S -B")
    ap=argparse.ArgumentParser(allow_abbrev=False)
    for name in ("parent","actual-parent","basis-package","adam-package","mse-package","output"):
        ap.add_argument("--"+name,type=Path,required=True)
    args=ap.parse_args()
    raw,proof=compose(args.parent,args.actual_parent,args.basis_package,args.adam_package,args.mse_package,args.output)
    cap=proof["complete_original_partition_report"]["partition_capacity"]
    print(json.dumps({"status":proof["status"],"source":pin(raw),"functions":3700,
      "whole_component_projections":proof["whole_component_projections"],"direct_ancestor_inverses":17,
      "units":cap["units"],"external_call_sites":cap["external_call_sites"],"limit":32768,
      "source_proof":pin(read(args.output/"source-admission.json")),"negative_controls":len(proof["negative_controls"])}),flush=True)
if __name__=="__main__":main()
