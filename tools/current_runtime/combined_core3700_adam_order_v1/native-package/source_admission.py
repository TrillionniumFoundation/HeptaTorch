#!/usr/bin/env python3
"""Admit both whole common3700 chains and the physical two-tail successor."""
import hashlib,importlib.util,json,stat
from pathlib import Path
HERE=Path(__file__).resolve().parent
SOURCE={"bytes":11900931,"sha256":"3148c7516dbb3e3253f522e232b117a132fd3f8d9c1b61f073eca9b421897fdc"}
ACTUAL_COMMON={"bytes":11900763,"sha256":"e9f1ce5fedf32ec56eedc73687686afeffeee02e78b4f614f9e4d48665b8cb03"}
PARENT={"bytes":11877133,"sha256":"24e1539a478c9a4c5409392c2e0bd775bb5532cb352d20193488f7ff9d4d3de3"}
SAVED={"bytes":11610531,"sha256":"44ccd9f062f180a3e9a540f9e83b04396ddf0b554a5e88e555f1431676002b15"}
COMMON={"bytes":11825347,"sha256":"35f957734d1597250b3a448ad442916084d1e016c1b947364cd230138793ab06"}
COMMON_MANIFEST={"bytes":2580,"sha256":"8eaacf34b84e081edfb1dde43e460a38c2fd91fa19597ca8f4bb7152415030d2"}
PATCH_LOCK={"bytes":1242,"sha256":"420db66be943f4bc4b2bf7b0fbb2c57440e318e2d64f9db9360125ab7948ac44"}
NAMES=["owned_adam_element","owned_amsgrad_element4"]
def need(ok,message):
    if not ok:raise ValueError(message)
def pin(raw):return {"bytes":len(raw),"sha256":hashlib.sha256(raw).hexdigest()}
def encode(value):return (json.dumps(value,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def module(path,label):
    sp=importlib.util.spec_from_file_location(label,path);m=importlib.util.module_from_spec(sp);sp.loader.exec_module(m);return m
def closed(root,capture,lock_name,wanted,count):
    root=Path(root);raw=capture(root/lock_name,wanted);lock=json.loads(raw)
    expected={**lock["files"],lock_name:pin(raw)};paths=list(root.rglob("*"))
    need(len(expected)==count and all(not p.is_symlink() for p in paths) and
         {p.relative_to(root).as_posix() for p in paths if p.is_file()}==set(expected),"entire closed source package")
    for name,want in expected.items():
        rel=Path(name);need(not rel.is_absolute() and ".." not in rel.parts and rel.as_posix()==name,"canonical relative source")
        capture(root/rel,want);need(stat.S_IMODE((root/rel).stat().st_mode)==0o644,"every frozen source retains mode0644")
    return expected
def legacy(common_native,capture):
    common_native=Path(common_native)
    closed(common_native,capture,"native-source-manifest.json",COMMON_MANIFEST,16)
    return module(common_native/"source_admission.py","order3700_whole_original_admission")
def admit_basis(basis_native,capture,common_native):
    return legacy(common_native,capture).admit_basis(basis_native,capture)
def validate(d,original_reader,original_base_admission,original_Adam_reader):
    need(SOURCE is not None,"new actual source pin is required")
    need(d["schema"]=="heptatorch.combined-core3700-adam-order.source.v1" and
         d["status"]=="PASS_COMPLETE_CORE3700_ADAM_ORDER_SOURCE_ONLY" and d["source"]==SOURCE and
         d["parent"]==ACTUAL_COMMON and d["base"]==PARENT and d["saved_parent"]==SAVED and d["functions"]==3700 and
         d["changed_functions"]==NAMES and d["added_functions"]==[] and d["unchanged_parent_functions"]==3698,
         "entire actual new3700 source and exact two-body scope")
    p=d["whole_parent_projection"]
    need(p["parent"]==ACTUAL_COMMON and p["candidate"]==SOURCE and p["functions"]==3700 and
         p["changed_functions"]==NAMES and p["added_functions"]==[] and p["unchanged_functions"]==3698 and
         p["complete_byte_inverse"] and p["complete_forward_reproduction"] and p["call_site_delta"]==2 and
         p["candidate_call_sites"]==p["original_call_sites"]+2,"full parent forward/inverse and only two extra calls")
    for name in ("all_original_common3700_producers_and_controls_executed","all17_original_ancestor_gates_reexecuted",
        "only_two_whole_Adam_tail_bodies_changed","all_L1_MSE_ND_cumsum_bodies_unchanged","original_powuf_moments_denominators_unchanged",
        "all_inputs_unchanged","all_package_directories_closed","all_frozen_source_modes_0644",
        "original_Adam72_difference_failure_preserved","original_same_parent63_reference_and_failure_history_preserved"):
        need(d[name] is True,"complete successor source predicate: "+name)
    for name in ("native_compilation_executed","Torch_reference_executed","native_numeric_executed","numerical_qualification_transferred"):
        need(d[name] is False,"no source or numerical scope transfer: "+name)
    need(d["full35_status"]=="OPEN" and d["highest_SSA_slot"]<=2047 and d["original_SSA_ceiling"]==2047 and
         d["original_max_block_arguments"]==16 and d["dense_envelope"]["functions"]==3700 and d["complete_call_ABI_and_DAG"],
         "complete original full source, ABI, DAG, SSA and scope predicates")
    names={"restored_old_owned_adam_element","restored_old_owned_amsgrad_element4","altered_unrelated_MSE_body","missing_Adam_body","duplicate_complete_body"}
    need(len(d["negative_controls"])==5 and {r["name"] for r in d["negative_controls"]}==names and
         all(r["status"]=="REJECTED" and r["error"] for r in d["negative_controls"]),"all five actual full-source corruption controls")
    old=d["complete_original_common3700_source_proof"]
    need(pin(encode(old))==d["original_common3700_source_proof_identity"],"entire original common3700 source proof")
    inherited=original_reader.validate(old,original_base_admission,original_Adam_reader)
    expected={r["name"]:(r["source"],r["functions"]) for r in old["all_seventeen_direct_whole_source_inverses"]}
    direct=d["all_seventeen_direct_whole_source_inverses"]
    need(len(direct)==17 and {r["name"]:(r["source"],r["functions"]) for r in direct}==expected and
         all(r["complete_byte_inverse"] for r in direct),"all17 direct complete successor-to-ancestor inverses")
    old_physical=d["complete_original_common3700_physical_admission"]
    need(pin(encode(old_physical))==d["original_common3700_physical_identity"] and
         old_physical["status"]=="PASS_COMPLETE_PHYSICAL3700_AND_UNCHANGED_PARENT_ADMISSION" and old_physical["source"]==ACTUAL_COMMON and
         old_physical["all_package_directories_closed"] and old_physical["all_frozen_source_modes_0644"] and
         old_physical["all_full_inputs_reread"] and old_physical["original3675_builder_gate_still_required"] and
         not old_physical["numerical_qualification_transferred"],"entire original physical common chain")
    patch=d["complete_focused_patch_proof"]
    need(pin(encode(patch))==d["focused_patch_proof_identity"] and patch["status"]=="PASS_FOCUSED_REVERSIBLE_PATCH_ONLY" and
         patch["parent"]==ACTUAL_COMMON and patch["functions"]==3700 and patch["changed_functions"]==NAMES and patch["added_functions"]==[] and
         len(patch["whole_function_inverses"])==2 and all(r["complete_original_file_inverse"] and r["added_call_sites"]==1 for r in patch["whole_function_inverses"]) and
         len(patch["negative_controls"])==4 and all(r["status"]=="REJECTED" and r["error"] for r in patch["negative_controls"]) and
         patch["all_inputs_unchanged"] and patch["original_all17_ancestor_gates_required"] and patch["original_global_patch_capacity"]==32768 and
         patch["expected_external_call_delta"]==2 and not patch["native_compilation_executed"] and not patch["numerical_qualification_granted"],
         "whole original patch proof and all four original controls")
    for key,count in (("source_inputs",5),("common_native_inputs",16),("original_basis_native_inputs",364),
        ("Adam_source_inputs",12),("MSE_source_inputs",25),("patch_source_inputs",9)):
        need(len(d[key])==count,"complete actual source population: "+key)
    original_reader.capacity(d["complete_original_partition_report"],SOURCE,3700)
    return inherited
def admit(output,source_root,basis_native,common_native,adam_package,mse_package,patch_package,capture,*,saved_parent,actual_parent,actual_common):
    output,source_root,basis_native,common_native,adam_package,mse_package,patch_package=map(Path,
        (output,source_root,basis_native,common_native,adam_package,mse_package,patch_package))
    book={}
    def bound(path,wanted=None):
        path=Path(path);raw=capture(path,wanted);need(type(raw) is bytes,"complete immutable captured bytes")
        item={**pin(raw),"mode":stat.S_IMODE(path.stat().st_mode)};key=str(path.resolve())
        if key in book:need(book[key]==item,"complete repeated source bytes/mode unchanged")
        book[key]=item;return raw
    old=legacy(common_native,bound);basis_manifest=old.admit_basis(basis_native,bound)
    original_base=module(basis_native/"source_admission.py","order3700_physical_original3692")
    original_Adam=old.legacy(bound)
    proof_raw=bound(output/"source-admission.json");d=json.loads(proof_raw);need(encode(d)==proof_raw,"canonical complete actual successor proof")
    inherited=validate(d,old,original_base,original_Adam)
    own=closed(source_root,bound,"source-lock.json",None,5)
    need(json.loads(bound(source_root/"source-lock.json"))["schema"]=="heptatorch.combined-core3700-adam-order.source-lock.v1" and own==d["source_inputs"],
         "five complete current sources actually executed")
    locks=json.loads(bound(source_root/"component-lock.json"))
    common_inputs=closed(common_native,bound,"native-source-manifest.json",locks["common_native_manifest"],16)
    patch_inputs=closed(patch_package,bound,"source-lock.json",PATCH_LOCK,9)
    adam_inputs=closed(adam_package,bound,"source-lock.json",locks["Adam_source_lock"],12)
    mse_inputs=closed(mse_package,bound,"source-lock.json",locks["MSE_source_lock"],25)
    basis_inputs={**basis_manifest["files"],"native-source-manifest.json":locks["basis_native_manifest"]}
    for key,expected in (("common_native_inputs",common_inputs),("original_basis_native_inputs",basis_inputs),
        ("Adam_source_inputs",adam_inputs),("MSE_source_inputs",mse_inputs),("patch_source_inputs",patch_inputs)):
        need(d[key]=={n:dict(p,mode=0o644) for n,p in expected.items()},"complete physical source census and modes: "+key)
    old_common,old_physical=old.admit(output/"previous3700",common_native/"source-package",basis_native,adam_package,mse_package,
        bound,saved_parent=saved_parent,actual_parent=actual_parent)
    need(old_common==inherited and old_physical==d["complete_original_common3700_physical_admission"],"whole original physical admission and inherited3675 gate result equal")
    need(bound(output/"previous3700/source-admission.json",d["original_common3700_source_proof_identity"])==
        encode(d["complete_original_common3700_source_proof"]),"whole physical previous source proof equals embedded original")
    need(bound(output/"previous3700-complete-admission.json",d["original_common3700_physical_identity"])==encode(old_physical),
         "whole physical previous admission report")
    K=module(patch_package/"check_source.py","order3700_physical_patch")
    patchproof=K.verify(patch_package)
    need(patchproof==d["complete_focused_patch_proof"] and bound(output/"focused-patch-admission.json",d["focused_patch_proof_identity"])==encode(patchproof),
         "complete actual original patch gate independently reexecuted")
    saved=bound(saved_parent,SAVED);bound(actual_parent,PARENT)
    original=bound(actual_common,ACTUAL_COMMON);reproduced=bound(output/"previous3700/aggregate.hepta",ACTUAL_COMMON)
    need(original==reproduced,"whole actual common source reproduced")
    candidate=bound(output/"aggregate.hepta",SOURCE)
    G=module(source_root/"compose.py","order3700_physical_projection")
    C=module(basis_native/G.CHECKS/"basis-call-checker.py","order3700_physical_calls")
    before=C.functions(original.decode());current=C.functions(candidate.decode())
    raw_patch={n:bound(patch_package/n,w) for n,w in patch_inputs.items()}
    projection=G.project(candidate,original,before,current,raw_patch,C)
    need(projection==d["whole_parent_projection"],"whole physical forward and inverse independently replayed")
    origins=G.ancestors(basis_native,output/"previous3700",saved,C)
    W=module(basis_native/"source-package/basis-mse3619-v5/compose.py","order3700_physical_whole_inverse")
    direct=[W.whole_inverse(candidate,current,b,C,n) for n,b in origins.items()]
    need(direct==d["all_seventeen_direct_whole_source_inverses"],"all17 physical direct whole inverses independently replayed")
    del origins
    folder=output/"partition";part_raw=bound(folder/"partition.json",d["partition_report_identity"]);part=json.loads(part_raw)
    need(part==d["complete_original_partition_report"],"entire actual partition equals embedded proof");old.capacity(part,SOURCE,3700)
    mr=bound(folder/"manifest.json");manifest=json.loads(mr)
    need(pin(mr)["sha256"]==part["manifest_sha256"] and manifest["runtime"]["sha256"]==SOURCE["sha256"] and
         manifest["runtime"]["functions"]==3700 and len(manifest["units"])==part["units_planned"],"complete actual new source partition")
    units={r["name"]:r for r in part["partition_capacity"]["source_units"]}
    need(len(units)==len(manifest["units"]) and set(units)=={r["name"] for r in manifest["units"]},"every complete new source unit")
    wanted={"manifest.json","partition.json"}
    for row,want in [(manifest["runtime"],SOURCE)]+[(r,{"bytes":units[r["name"]]["bytes"],"sha256":units[r["name"]]["sha256"]}) for r in manifest["units"]]:
        rel=Path(row["path"]);need(not rel.is_absolute() and ".." not in rel.parts and rel.as_posix()==row["path"],"canonical actual partition member")
        need(row["sha256"]==want["sha256"],"whole actual source unit identity");bound(folder/rel,want);wanted.add(row["path"])
    paths=list(folder.rglob("*"));need(all(not p.is_symlink() for p in paths) and
        {p.relative_to(folder).as_posix() for p in paths if p.is_file()}==wanted,"whole closed new source partition output")
    for path,sha in part["inputs"].items():need(pin(bound(Path(path)))["sha256"]==sha,"all actual partition source inputs")
    for path,want in list(book.items()):
        raw=capture(Path(path),{"bytes":want["bytes"],"sha256":want["sha256"]})
        need(type(raw) is bytes and pin(raw)=={"bytes":want["bytes"],"sha256":want["sha256"]} and stat.S_IMODE(Path(path).stat().st_mode)==want["mode"],
             "complete physical input ledger and modes reread")
    report={"schema":"heptatorch.core3700-adam-order.complete-build-source-admission.v1",
        "status":"PASS_COMPLETE_PHYSICAL3700_ADAM_ORDER_AND_ORIGINAL_COMMON_CHAIN","source":SOURCE,"source_proof":pin(proof_raw),
        "original_source":ACTUAL_COMMON,"complete_original_common3700_admission":old_physical,"complete_focused_patch_admission":patchproof,
        "whole_parent_projection":projection,"all_seventeen_physical_source_inverses":direct,
        "physical_partition":{"root":str(folder.resolve()),"proof":pin(part_raw),"manifest":pin(mr),"complete_files":len(wanted)},
        "source_population_counts":{"focused":5,"common_native":16,"basis_native":364,"Adam":12,"MSE":25,"patch":9},
        "all_package_directories_closed":True,"all_frozen_source_modes_0644":True,"all_full_inputs_reread":True,
        "physical_inputs":book,"original3675_builder_gate_still_required":True,"new_native_built":False,
        "numerical_qualification_transferred":False,"full35_status":"OPEN"}
    return inherited,report
