#!/usr/bin/env python3
"""Reproduce complete common3700, then apply two whole reversible Adam tails."""
import argparse,contextlib,hashlib,importlib.util,io,json,re,runpy,stat,sys
from pathlib import Path
HERE=Path(__file__).resolve().parent
PARENT={"bytes":11900763,"sha256":"e9f1ce5fedf32ec56eedc73687686afeffeee02e78b4f614f9e4d48665b8cb03"}
BASE={"bytes":11877133,"sha256":"24e1539a478c9a4c5409392c2e0bd775bb5532cb352d20193488f7ff9d4d3de3"}
SAVED={"bytes":11610531,"sha256":"44ccd9f062f180a3e9a540f9e83b04396ddf0b554a5e88e555f1431676002b15"}
NAMES=("owned_adam_element","owned_amsgrad_element4")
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
def project(candidate,parent,before,current,patch_inputs,C):
    need(len(before)==len(current)==3700 and set(current)==set(before),"same complete3700 function population")
    need({n for n in before if current[n]!=before[n]}==set(NAMES),"exact two changed bodies and all3698 other bodies unchanged")
    recovered=candidate
    for name in reversed(NAMES):
        old=patch_inputs["original/"+name+".hepta"];new=patch_inputs["changed/"+name+".hepta"]
        need(before[name].encode()==old and current[name].encode()==new,"entire original and changed patch bodies")
        need(recovered.count(new)==1,"unique entire changed body");recovered=recovered.replace(new,old,1)
    need(recovered==parent and C.functions(recovered.decode())==before,"whole common3700 byte inverse")
    regenerated=parent
    for name in NAMES:
        old=patch_inputs["original/"+name+".hepta"];new=patch_inputs["changed/"+name+".hepta"]
        need(regenerated.count(old)==1,"unique entire original body");regenerated=regenerated.replace(old,new,1)
    need(regenerated==candidate,"whole exact forward reproduction")
    old_calls=sum(len(re.findall(r'"function":"[A-Za-z0-9_]+"',b)) for b in before.values())
    new_calls=sum(len(re.findall(r'"function":"[A-Za-z0-9_]+"',b)) for b in current.values())
    need(new_calls==old_calls+2,"only two additional source call sites")
    return {"parent":pin(parent),"candidate":pin(candidate),"complete_byte_inverse":True,"complete_forward_reproduction":True,
        "functions":3700,"changed_functions":list(NAMES),"added_functions":[],"unchanged_functions":3698,
        "original_call_sites":old_calls,"candidate_call_sites":new_calls,"call_site_delta":2}
def ancestors(basis,old_output,saved,C):
    previous=module(basis/"source-package/basis-core3692/compose.py","order3700_original_ancestor_reader")
    previous_root=old_output/"adam3695/common3692/previous-core3692"
    result=previous.common_ancestors(previous.source_inputs(),saved,read(previous_root/"common3675/aggregate.hepta"),C)
    for name,relative in (("mse3608","basis3608/aggregate.hepta"),("mse_core3617","core3617/aggregate.hepta"),
                          ("mse_hooked3619","hooked3619/aggregate.hepta"),("mse3619","aggregate.hepta")):
        result[name]=read(previous_root/"mse3619"/relative)
    result["previous_core3692"]=read(previous_root/"aggregate.hepta")
    result["mse3619_v5"]=read(old_output/"adam3695/common3692/mse3619-v5/aggregate.hepta")
    return result
def compose(parent,actual_parent,basis_package,common_package,adam_package,mse_package,patch_package,actual_common,output):
    _,inputs,modes=package(HERE,"source-lock.json",count=5);locks=json.loads(inputs["component-lock.json"])
    common,common_inputs,common_modes=package(common_package,"native-source-manifest.json",locks["common_native_manifest"],16)
    basis,basis_inputs,basis_modes=package(basis_package,"native-source-manifest.json",locks["basis_native_manifest"],364)
    adam,adam_inputs,adam_modes=package(adam_package,"source-lock.json",locks["Adam_source_lock"],12)
    mse,mse_inputs,mse_modes=package(mse_package,"source-lock.json",locks["MSE_source_lock"],25)
    patch,patch_inputs,patch_modes=package(patch_package,"source-lock.json",locks["patch_source_lock"],9)
    saved=read(parent);base=read(actual_parent);original=read(actual_common)
    need(pin(saved)==SAVED and pin(base)==BASE and pin(original)==PARENT,"all three complete immutable source parents")
    output=Path(output).resolve()
    for root in (HERE.resolve(),common,basis,adam,mse,patch):
        need(output!=root and root not in output.parents,"fresh output outside every source package")
    output.mkdir(parents=True,exist_ok=False)
    old=module(common/"source-package/compose.py","order3700_complete_original_composer")
    reproduced,oldproof=old.compose(parent,actual_parent,basis,adam,mse,output/"previous3700")
    need(reproduced==original and oldproof["source"]==PARENT,"complete actual common3700 reproduced byte for byte")
    old_reader=module(common/"source_admission.py","order3700_complete_original_admission")
    physical={}
    def bound(path,wanted=None):
        path=Path(path);raw=read(path);p=pin(raw)
        if wanted is not None:need(p==wanted,"full physical original input")
        physical[str(path.resolve())]={**p,"mode":stat.S_IMODE(path.stat().st_mode)}
        return raw
    old_common,old_physical=old_reader.admit(output/"previous3700",common/"source-package",basis,adam,mse,bound,saved_parent=parent,actual_parent=actual_parent)
    need(old_common["status"]=="PASS_COMPLETE_CORE3675_SOURCE_ONLY" and old_physical["status"]=="PASS_COMPLETE_PHYSICAL3700_AND_UNCHANGED_PARENT_ADMISSION",
         "complete original physical reader and original3675 proof")
    old_physical_pin=write(output/"previous3700-complete-admission.json",encode(old_physical))
    K=module(patch/"check_source.py","order3700_exact_focused_patch");patchproof=K.verify(patch)
    need(patchproof["status"]=="PASS_FOCUSED_REVERSIBLE_PATCH_ONLY" and patchproof["parent"]==PARENT and
         patchproof["changed_functions"]==list(NAMES) and patchproof["added_functions"]==[] and
         len(patchproof["negative_controls"])==4 and all(r["status"]=="REJECTED" for r in patchproof["negative_controls"]),
         "entire focused patch and four original corruption controls")
    write(output/"focused-patch-admission.json",encode(patchproof))
    C=module(basis/CHECKS/"basis-call-checker.py","order3700_calls")
    S=module(basis/CHECKS/"basis-source-checker.py","order3700_source")
    SSA=module(basis/CHECKS/"basis-ssa-slot-checker.py","order3700_ssa")
    B=module(basis/CHECKS/"basis-dense-builder.py","order3700_dense")
    W=module(basis/"source-package/basis-mse3619-v5/compose.py","order3700_original_whole_inverse")
    before=C.functions(original.decode());candidate=original
    for name in NAMES:
        oldbody=patch_inputs["original/"+name+".hepta"];newbody=patch_inputs["changed/"+name+".hepta"]
        need(before[name].encode()==oldbody and candidate.count(oldbody)==1,"exact original target from actual parent")
        candidate=candidate.replace(oldbody,newbody,1)
    current=C.functions(candidate.decode());projection=project(candidate,original,before,current,patch_inputs,C)
    need(len(candidate)==11900931,"two exact84-byte tail extensions")
    dense=B.parse_source(candidate);need(dense["functions"]==3700 and {n:b.decode() for n,b in dense["definitions"].items()}==current,"entire original dense parser")
    highest=0
    for name,body in current.items():
        S.check_function(name,body.encode());slot=SSA.highest_slot(body.encode())
        need(slot<=2047,"original SSA ceiling");highest=max(highest,slot)
    calls=C.check_calls(before,current)
    originals=ancestors(basis,output/"previous3700",saved,C)
    expected={r["name"]:(r["source"],r["functions"]) for r in oldproof["all_seventeen_direct_whole_source_inverses"]}
    need(len(originals)==17 and {n:(pin(b),len(C.functions(b.decode()))) for n,b in originals.items()}==expected,"all17 actual complete ancestor sources")
    direct=[W.whole_inverse(candidate,current,b,C,n) for n,b in originals.items()]
    need(all(r["complete_byte_inverse"] for r in direct),"all17 direct complete byte inverses from new source")
    del originals
    controls=[]
    def reject(name,callback):
        try:callback()
        except (ValueError,AssertionError) as error:controls.append({"name":name,"status":"REJECTED","error":str(error)})
        else:raise ValueError("corrupted successor admitted: "+name)
    def test(raw):return project(raw,original,before,C.functions(raw.decode()),patch_inputs,C)
    for name in NAMES:
        reject("restored_old_"+name,lambda name=name:test(candidate.replace(current[name].encode(),before[name].encode(),1)))
    reject("altered_unrelated_MSE_body",lambda:test(candidate.replace(current["mse_reduce_order_sum"].encode(),current["mse_reduce_order_sum"].encode().replace(b"fn mse_reduce_order_sum(",b"fn mse_reduce_order_sum_unexpected(",1),1)))
    missing=dict(current);del missing["owned_adam_element"]
    reject("missing_Adam_body",lambda:C.check_calls(before,missing))
    reject("duplicate_complete_body",lambda:B.parse_source(candidate+current[NAMES[0]].encode()))
    need(len(controls)==5,"all five actual successor corruption controls")
    write(output/"aggregate.hepta",candidate)
    stream=io.StringIO();oldargv=sys.argv
    sys.argv=[str(basis/PARTITION),"--runtime",str(output/"aggregate.hepta"),"--rng",str(basis/SUPPORT/"rng03.hepta"),
        "--owners",str(basis/SUPPORT/"owners.hepta"),"--name","combined-core3700-adam-order","--prefix","core3700order","--output",str(output/"partition")]
    try:
        with contextlib.redirect_stdout(stream):
            try:runpy.run_path(str(basis/PARTITION),run_name="__main__")
            except SystemExit as end:need(end.code in (None,0),"entire original partition exit0")
    finally:sys.argv=oldargv
    part_raw=read(output/"partition/partition.json");partition=json.loads(part_raw)
    old_reader.capacity(partition,pin(candidate),3700)
    for root,captured,permissions in ((HERE,inputs,modes),(common,common_inputs,common_modes),(basis,basis_inputs,basis_modes),
        (adam,adam_inputs,adam_modes),(mse,mse_inputs,mse_modes),(patch,patch_inputs,patch_modes)):
        for name,raw in captured.items():
            need(read(root/name)==raw and stat.S_IMODE((root/name).stat().st_mode)==permissions[name],"whole source inputs and original0644 modes unchanged")
    for path,want in physical.items():
        need(pin(read(Path(path)))=={"bytes":want["bytes"],"sha256":want["sha256"]} and stat.S_IMODE(Path(path).stat().st_mode)==want["mode"],"all original physical inputs reread")
    need(read(parent)==saved and read(actual_parent)==base and read(actual_common)==original and read(output/"aggregate.hepta")==candidate,"all whole parents and output unchanged")
    report={"schema":"heptatorch.combined-core3700-adam-order.source.v1","status":"PASS_COMPLETE_CORE3700_ADAM_ORDER_SOURCE_ONLY",
        "source":pin(candidate),"parent":PARENT,"base":BASE,"saved_parent":SAVED,"functions":3700,
        "changed_functions":list(NAMES),"added_functions":[],"unchanged_parent_functions":3698,
        "whole_parent_projection":projection,"all_seventeen_direct_whole_source_inverses":direct,
        "complete_original_common3700_source_proof":oldproof,"original_common3700_source_proof_identity":pin(read(output/"previous3700/source-admission.json")),
        "complete_original_common3700_physical_admission":old_physical,"original_common3700_physical_identity":old_physical_pin,
        "complete_focused_patch_proof":patchproof,"focused_patch_proof_identity":pin(read(output/"focused-patch-admission.json")),
        "all_original_common3700_producers_and_controls_executed":True,"all17_original_ancestor_gates_reexecuted":True,
        "only_two_whole_Adam_tail_bodies_changed":True,"all_L1_MSE_ND_cumsum_bodies_unchanged":True,
        "original_powuf_moments_denominators_unchanged":True,"negative_controls":controls,
        "dense_envelope":{k:dense[k] for k in ("functions","blocks","instructions")},"complete_call_ABI_and_DAG":calls,
        "highest_SSA_slot":highest,"original_SSA_ceiling":2047,"original_max_block_arguments":16,
        "complete_original_partition_report":partition,"partition_report_identity":pin(part_raw),"partition_stdout":stream.getvalue(),
        "source_inputs":{n:pin(v) for n,v in sorted(inputs.items())},
        "common_native_inputs":{n:dict(pin(v),mode=common_modes[n]) for n,v in sorted(common_inputs.items())},
        "original_basis_native_inputs":{n:dict(pin(v),mode=basis_modes[n]) for n,v in sorted(basis_inputs.items())},
        "Adam_source_inputs":{n:dict(pin(v),mode=adam_modes[n]) for n,v in sorted(adam_inputs.items())},
        "MSE_source_inputs":{n:dict(pin(v),mode=mse_modes[n]) for n,v in sorted(mse_inputs.items())},
        "patch_source_inputs":{n:dict(pin(v),mode=patch_modes[n]) for n,v in sorted(patch_inputs.items())},
        "all_inputs_unchanged":True,"all_package_directories_closed":True,"all_frozen_source_modes_0644":True,
        "original_Adam72_difference_failure_preserved":True,"original_same_parent63_reference_and_failure_history_preserved":True,
        "native_compilation_executed":False,"Torch_reference_executed":False,"native_numeric_executed":False,
        "numerical_qualification_transferred":False,"full35_status":"OPEN"}
    write(output/"source-admission.json",encode(report));return candidate,report
def main():
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,"invoke Python -I -S -B")
    p=argparse.ArgumentParser(allow_abbrev=False)
    for n in ("parent","actual-parent","basis-package","common-package","adam-package","mse-package","patch-package","actual-common","output"):
        p.add_argument("--"+n,type=Path,required=True)
    a=p.parse_args();raw,d=compose(a.parent,a.actual_parent,a.basis_package,a.common_package,a.adam_package,a.mse_package,a.patch_package,a.actual_common,a.output)
    c=d["complete_original_partition_report"]["partition_capacity"]
    print(json.dumps({"status":d["status"],"source":pin(raw),"functions":3700,"changed_functions":list(NAMES),"direct_ancestor_inverses":17,
        "units":c["units"],"external_call_sites":c["external_call_sites"],"global_patch_capacity":32768,
        "source_proof":pin(read(a.output/"source-admission.json")),"negative_controls":len(d["negative_controls"])}),flush=True)
if __name__=="__main__":main()
