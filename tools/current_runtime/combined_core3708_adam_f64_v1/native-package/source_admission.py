#!/usr/bin/env python3
"""Admit the entire original3700 chain and exact3708 F64 parameter source."""
import hashlib,importlib.util,json,stat
from pathlib import Path
HERE=Path(__file__).resolve().parent
SOURCE={"bytes":11914640,"sha256":"756947746ecafa7a5f07683e954d894c5a85fb4e498487f4e26807ae316f33bc"}
ACTUAL_CURRENT={"bytes":11900931,"sha256":"3148c7516dbb3e3253f522e232b117a132fd3f8d9c1b61f073eca9b421897fdc"}
ACTUAL_COMMON={"bytes":11900763,"sha256":"e9f1ce5fedf32ec56eedc73687686afeffeee02e78b4f614f9e4d48665b8cb03"}
PARENT={"bytes":11877133,"sha256":"24e1539a478c9a4c5409392c2e0bd775bb5532cb352d20193488f7ff9d4d3de3"}
SAVED={"bytes":11610531,"sha256":"44ccd9f062f180a3e9a540f9e83b04396ddf0b554a5e88e555f1431676002b15"}
COMMON={"bytes":11825347,"sha256":"35f957734d1597250b3a448ad442916084d1e016c1b947364cd230138793ab06"}
PRIOR_MANIFEST={"bytes":2442,"sha256":"d83a060b928cae9179c8576061d77e4b603ec1d9c805f5e6b30e6bba14835a2c"}
FOCUSED_LOCK={"bytes":10392,"sha256":"2928ce38e07e3786ae9f60459aaee2c0607f06262f74a3d93a03fc1792328df9"}
FOCUSED_PROOF={"bytes":51718,"sha256":"fe5e6a2f1038b83dd86d40f8c8ab1217c9a96df90c6f515e6d134644c42c05ad"}
CHANGED=sorted(("owned_adam_audit_entry","owned_adam_fill_group","owned_adam_initialize","owned_adam_zero","owned_amsgrad_audit_state3","owned_amsgrad_audit_state4","owned_amsgrad_element","owned_amsgrad_initialize4"))
ADDED=sorted(("adam_f64_element","adam_f64_gradient","adam_f64_lerp_layout","adam_f64_less","adam_f64_maximum","adam_f64_parameter","adam_f64_previous_amsgrad_element","adam_f64_amsgrad_element4"))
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
        rel=Path(name);need(not rel.is_absolute() and ".." not in rel.parts and rel.as_posix()==name,"canonical complete relative source")
        capture(root/rel,want);need(stat.S_IMODE((root/rel).stat().st_mode)==0o644,"all frozen source retains mode0644")
    return expected
def legacy(prior_native,capture):
    prior_native=Path(prior_native);closed(prior_native,capture,"native-source-manifest.json",PRIOR_MANIFEST,15)
    return module(prior_native/"source_admission.py","f64_3708_entire_original_order_admission")
def admit_basis(basis_native,capture,common_native,prior_native):
    return legacy(prior_native,capture).admit_basis(basis_native,capture,common_native)
def validate(d,prior_reader,common_reader,base_reader,Adam_reader):
    need(d["schema"]=="heptatorch.combined-core3708-adam-f64.source.v1" and d["status"]=="PASS_COMPLETE_CORE3708_ADAM_F64_SOURCE_ONLY" and
         d["source"]==SOURCE and d["parent"]==ACTUAL_CURRENT and d["base"]==PARENT and d["saved_parent"]==SAVED and d["actual_common"]==ACTUAL_COMMON and
         d["functions"]==3708 and d["changed_functions"]==CHANGED and d["added_functions"]==ADDED and d["unchanged_parent_functions"]==3692,
         "entire actual3708 source and exact8/8 function scope")
    p=d["whole_parent_projection"]
    need(p["parent"]==ACTUAL_CURRENT and p["candidate"]==SOURCE and p["functions"]==3708 and
         p["changed_functions"]==CHANGED and p["added_functions"]==ADDED and p["unchanged_parent_functions"]==3692 and
         p["complete_byte_inverse"] and p["complete_forward_reproduction"] and p["all3700_parent_function_pins_checked"] and
         p["source_call_delta"]==123 and p["candidate_call_sites"]==p["original_call_sites"]+123 and
         p["original_F32_carrier_and_math_unchanged"] and p["full_precision_hyperparameters_qualified"] is False,
         "entire original parent projection and exact source-call delta")
    for name in ("all_original_order3700_producers_and_controls_executed","all17_original_ancestor_gates_reexecuted",
        "only_eight_original_integration_bodies_changed","all_L1_MSE_ND_cumsum_bodies_unchanged","original_F32_config_wire_and_both_tails_unchanged",
        "all_inputs_unchanged","all_package_directories_closed","all_frozen_source_modes_0644","original_reference16_and_all_failures_preserved","new_reference16_unchanged"):
        need(d[name] is True,"complete successor source predicate "+name)
    for name in ("native_compilation_executed","Torch_reference_executed","native_numeric_executed","numerical_qualification_transferred",
        "nonexact_bias_domains_qualified","full_precision_hyperparameters_qualified"):
        need(d[name] is False,"no unsupported qualification transfer "+name)
    need(d["initial_hyperparameter_scope"]=="exact dyadic F32 option carriers widened to F64; original powuf bias domain retained" and
         d["full35_status"]=="OPEN" and d["highest_SSA_slot"]<=2047 and d["original_SSA_ceiling"]==2047 and
         d["original_max_block_arguments"]==16 and d["dense_envelope"]["functions"]==3708 and d["complete_call_ABI_and_DAG"],
         "complete original source limits and honest exact initial scope")
    names={"restored_F32_only_group_admission","removed_F64_initializer","removed_new_F64_element","changed_unrelated_MSE","duplicate_complete_helper"}
    need(len(d["negative_controls"])==5 and {r["name"] for r in d["negative_controls"]}==names and
         all(r["status"]=="REJECTED" and r["error"] for r in d["negative_controls"]),"all five complete-source corruption controls")
    old=d["complete_original_order3700_source_proof"]
    need(pin(encode(old))==d["original_order3700_source_proof_identity"],"whole original order3700 source proof")
    inherited=prior_reader.validate(old,common_reader,base_reader,Adam_reader)
    expected={r["name"]:(r["source"],r["functions"]) for r in old["all_seventeen_direct_whole_source_inverses"]}
    direct=d["all_seventeen_direct_whole_source_inverses"]
    need(len(direct)==17 and {r["name"]:(r["source"],r["functions"]) for r in direct}==expected and
         all(r["complete_byte_inverse"] for r in direct),"all17 complete direct successor ancestor inverses")
    old_physical=d["complete_original_order3700_physical_admission"]
    need(pin(encode(old_physical))==d["original_order3700_physical_identity"] and
         old_physical["status"]=="PASS_COMPLETE_PHYSICAL3700_ADAM_ORDER_AND_ORIGINAL_COMMON_CHAIN" and old_physical["source"]==ACTUAL_CURRENT and
         old_physical["all_package_directories_closed"] and old_physical["all_frozen_source_modes_0644"] and old_physical["all_full_inputs_reread"] and
         old_physical["original3675_builder_gate_still_required"] and not old_physical["numerical_qualification_transferred"],"whole original physical order chain")
    focused=d["complete_focused_f64_proof"]
    need(pin(encode(focused))==d["focused_f64_proof_identity"]==FOCUSED_PROOF and
         len(d["complete_focused_derivations"])==13,"whole exact original focused68 report and13 complete derivations")
    for key,count in (("source_inputs",5),("prior_native_inputs",15),("f64_source_inputs",68)):
        need(len(d[key])==count,"complete source population "+key)
    common_reader.capacity(d["complete_original_partition_report"],SOURCE,3708)
    return inherited
def admit(output,source_root,basis_native,common_native,adam_package,mse_package,patch_package,prior_native,f64_package,capture,*,
          saved_parent,actual_parent,actual_common,actual_current):
    output,source_root,basis_native,common_native,adam_package,mse_package,patch_package,prior_native,f64_package=map(Path,
        (output,source_root,basis_native,common_native,adam_package,mse_package,patch_package,prior_native,f64_package))
    book={}
    def bound(path,wanted=None):
        path=Path(path);raw=capture(path,wanted);need(type(raw) is bytes,"complete immutable captured bytes")
        row={**pin(raw),"mode":stat.S_IMODE(path.stat().st_mode)};key=str(path.resolve())
        if key in book:need(book[key]==row,"complete repeated source bytes and mode")
        book[key]=row;return raw
    prior=legacy(prior_native,bound);common=prior.legacy(common_native,bound)
    prior.admit_basis(basis_native,bound,common_native)
    base=module(basis_native/"source_admission.py","f64_3708_physical_original3692")
    Adam_reader=common.legacy(bound)
    proof_raw=bound(output/"source-admission.json");d=json.loads(proof_raw);need(encode(d)==proof_raw,"canonical complete actual3708 proof")
    inherited=validate(d,prior,common,base,Adam_reader)
    own=closed(source_root,bound,"source-lock.json",None,5)
    need(json.loads(bound(source_root/"source-lock.json"))["schema"]=="heptatorch.combined-core3708-adam-f64.source-lock.v1" and
         own==d["source_inputs"],"all five exact source files actually executed")
    locks=json.loads(bound(source_root/"component-lock.json"))
    need(locks["prior_native_manifest"]==PRIOR_MANIFEST and locks["f64_source_lock"]==FOCUSED_LOCK and locks["original_global_patch_capacity"]==32768,"all exact new component bindings")
    prior_inputs=closed(prior_native,bound,"native-source-manifest.json",PRIOR_MANIFEST,15)
    focused_inputs=closed(f64_package,bound,"source-lock.json",FOCUSED_LOCK,68)
    for key,expected in (("prior_native_inputs",prior_inputs),("f64_source_inputs",focused_inputs)):
        need(d[key]=={n:dict(p,mode=0o644) for n,p in expected.items()},"complete actual source census and modes "+key)
    old_source_raw=bound(output/"previous3700order/source-admission.json",d["original_order3700_source_proof_identity"])
    need(old_source_raw==encode(d["complete_original_order3700_source_proof"]),"whole actual original order source proof")
    original3675,old_physical=prior.admit(output/"previous3700order",prior_native/"source-package",basis_native,common_native,adam_package,mse_package,patch_package,bound,
        saved_parent=saved_parent,actual_parent=actual_parent,actual_common=actual_common)
    need(original3675==inherited and old_physical==d["complete_original_order3700_physical_admission"],"entire actual original physical gate and3675 result")
    need(bound(output/"previous3700order-complete-admission.json",d["original_order3700_physical_identity"])==encode(old_physical),"whole original physical report stored and embedded")
    G=module(source_root/"compose.py","f64_3708_physical_composer")
    focused_proof,snapshot,helpers,changes,derivations,originals=G.focused(f64_package)
    need(focused_proof==d["complete_focused_f64_proof"] and derivations==d["complete_focused_derivations"] and
         bound(output/"focused-f64-admission.json",FOCUSED_PROOF)==encode(focused_proof),"complete original focused68 gate independently reexecuted")
    saved=bound(saved_parent,SAVED);bound(actual_parent,PARENT);bound(actual_common,ACTUAL_COMMON)
    original=bound(actual_current,ACTUAL_CURRENT);need(bound(output/"previous3700order/aggregate.hepta",ACTUAL_CURRENT)==original,"whole actual current parent reproduced")
    candidate=bound(output/"aggregate.hepta",SOURCE)
    C=module(basis_native/G.CHECKS/"basis-call-checker.py","f64_3708_physical_original_calls")
    before=C.functions(original.decode());current=C.functions(candidate.decode())
    projection=G.project(candidate,original,before,current,helpers,changes,originals,snapshot,C)
    need(projection==d["whole_parent_projection"],"entire new3708 forward and inverse physically replayed")
    old_composer=module(prior_native/"source-package/compose.py","f64_3708_physical_original_ancestor_reader")
    origins=old_composer.ancestors(basis_native,output/"previous3700order/previous3700",saved,C)
    W=module(basis_native/"source-package/basis-mse3619-v5/compose.py","f64_3708_physical_original_whole_inverse")
    direct=[W.whole_inverse(candidate,current,b,C,n) for n,b in origins.items()]
    need(direct==d["all_seventeen_direct_whole_source_inverses"],"all seventeen physical whole source inverses independently replayed")
    del origins
    folder=output/"partition";part_raw=bound(folder/"partition.json",d["partition_report_identity"]);part=json.loads(part_raw)
    need(part==d["complete_original_partition_report"],"whole actual partition matches embedded original");common.capacity(part,SOURCE,3708)
    mr=bound(folder/"manifest.json");manifest=json.loads(mr)
    need(pin(mr)["sha256"]==part["manifest_sha256"] and manifest["runtime"]["sha256"]==SOURCE["sha256"] and
         manifest["runtime"]["functions"]==3708 and len(manifest["units"])==part["units_planned"],"complete actual3708 partition identity")
    units={r["name"]:r for r in part["partition_capacity"]["source_units"]}
    need(len(units)==len(manifest["units"]) and set(units)=={r["name"] for r in manifest["units"]},"every complete source unit")
    wanted={"manifest.json","partition.json"}
    for row,want in [(manifest["runtime"],SOURCE)]+[(r,{"bytes":units[r["name"]]["bytes"],"sha256":units[r["name"]]["sha256"]}) for r in manifest["units"]]:
        rel=Path(row["path"]);need(not rel.is_absolute() and ".." not in rel.parts and rel.as_posix()==row["path"],"canonical actual partition member")
        need(row["sha256"]==want["sha256"],"whole actual source unit pin");bound(folder/rel,want);wanted.add(row["path"])
    paths=list(folder.rglob("*"));need(all(not p.is_symlink() for p in paths) and
        {p.relative_to(folder).as_posix() for p in paths if p.is_file()}==wanted,"entire closed physical3708 source partition")
    for path,sha in part["inputs"].items():need(pin(bound(Path(path)))["sha256"]==sha,"all whole actual partition source inputs")
    for path,want in list(book.items()):
        raw=capture(Path(path),{"bytes":want["bytes"],"sha256":want["sha256"]})
        need(type(raw) is bytes and pin(raw)=={"bytes":want["bytes"],"sha256":want["sha256"]} and stat.S_IMODE(Path(path).stat().st_mode)==want["mode"],
             "entire physical input ledger and modes reread")
    report={"schema":"heptatorch.core3708-adam-f64.complete-build-source-admission.v1",
        "status":"PASS_COMPLETE_PHYSICAL3708_ADAM_F64_AND_ORIGINAL_ORDER_CHAIN","source":SOURCE,"source_proof":pin(proof_raw),
        "original_source":ACTUAL_CURRENT,"complete_original_order3700_admission":old_physical,"complete_focused_f64_admission":focused_proof,
        "whole_parent_projection":projection,"all_seventeen_physical_source_inverses":direct,
        "physical_partition":{"root":str(folder.resolve()),"proof":pin(part_raw),"manifest":pin(mr),"complete_files":len(wanted)},
        "source_population_counts":{"own":5,"prior_native":15,"focused_f64":68},
        "all_package_directories_closed":True,"all_frozen_source_modes_0644":True,"all_full_inputs_reread":True,
        "physical_inputs":book,"original3675_builder_gate_still_required":True,"new_native_built":False,
        "numerical_qualification_transferred":False,"full35_status":"OPEN"}
    return inherited,report
