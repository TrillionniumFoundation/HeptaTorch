#!/usr/bin/env python3
"""Admit the explicitly versioned public inspection source and every original source gate."""
import hashlib,importlib.util,json,stat
from pathlib import Path
HERE=Path(__file__).resolve().parent
SOURCE={"bytes":11958990,"sha256":"8176bb94e8549f69d37a7c8a82718ef63d834575f57d7c56c40f57899cd944f2"}
PARENT_SOURCE={"bytes":11900931,"sha256":"3148c7516dbb3e3253f522e232b117a132fd3f8d9c1b61f073eca9b421897fdc"}
PARENT_MANIFEST={"bytes":2442,"sha256":"d83a060b928cae9179c8576061d77e4b603ec1d9c805f5e6b30e6bba14835a2c"}
PARENT={"bytes":11877133,"sha256":"24e1539a478c9a4c5409392c2e0bd775bb5532cb352d20193488f7ff9d4d3de3"}
ACTUAL_COMMON={"bytes":11900763,"sha256":"e9f1ce5fedf32ec56eedc73687686afeffeee02e78b4f614f9e4d48665b8cb03"}
SAVED={"bytes":11610531,"sha256":"44ccd9f062f180a3e9a540f9e83b04396ddf0b554a5e88e555f1431676002b15"}
COMMON={"bytes":11825347,"sha256":"35f957734d1597250b3a448ad442916084d1e016c1b947364cd230138793ab06"}
NAMES=["entry","frame_valid"]
ADDED=["publicinspect_entry_v1","publicinspect_frame_v1","publicinspect_legacy_entry","publicinspect_legacy_frame_valid","publicinspect_lookup_v1","publicinspect_scalar_dispatch_v1","publicinspect_typed_body_v1","publicinspect_typed_dispatch_v1","publicinspect_ua_entry_v1","publicinspect_view_v1"]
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
def legacy(parent_native,capture):
    parent_native=Path(parent_native);closed(parent_native,capture,"native-source-manifest.json",PARENT_MANIFEST,15)
    return module(parent_native/"source_admission.py","metadata3700_entire_parent_admission")
def admit_basis(basis_native,capture,common_native,parent_native):
    return legacy(parent_native,capture).admit_basis(basis_native,capture,common_native)
def check_arguments(parent_output,parent_native,capture,supplied=None):
    C=module(HERE/"source-package/compose.py","metadata3700_argument_contract")
    args,request=C.parent_arguments(Path(parent_output).resolve(strict=True),Path(parent_native).resolve(strict=True),capture)
    if supplied is not None:
        need(set(supplied)==set(args)-{"--output"} and all(Path(v).resolve(strict=True)==args[k] for k,v in supplied.items()),
            "all supplied original arguments equal the complete actual parent invocation")
    return args,request
def validate(d,old,common,base,Adam):
    need(SOURCE is not None,"actual complete inspection source identity is required")
    need(d["schema"]=="heptatorch.public-tensor-inspection.source.v1" and
         d["status"]=="PASS_COMPLETE_VERSIONED_PUBLIC_TENSOR_INSPECTION_SOURCE_ONLY" and d["source"]==SOURCE and
         d["parent"]==PARENT_SOURCE and d["functions"]==3710 and d["changed_functions"]==NAMES and
         d["unchanged_functions"]==3698 and d["added_functions"]==ADDED,
         "complete actual inspection source and exact two-selector/ten-private-function scope")
    p=d["whole_parent_projection"]
    need(p["parent"]==PARENT_SOURCE and p["source"]==SOURCE and p["functions"]==3710 and
         p["changed_functions"]==NAMES and p["unchanged_parent_functions"]==3698 and p["added_functions"]==ADDED and
         p["whole_parent_inverse"] and p["whole_forward_reproduction"] and p["call_site_delta"]==143 and
         p["candidate_call_sites"]==p["original_call_sites"]+143 and
         len(p["whole_function_inverses"])==10 and {r["name"] for r in p["whole_function_inverses"]}==set(ADDED) and
         all(r["complete_forward"] and r["complete_inverse"] for r in p["whole_function_inverses"]) and
         p["legacy_HTORCH03_dispatch_preserved"] and p["legacy_opcode96_full_bodies_unchanged"] and
         p["new_request_magic"]=="HTINSP01" and p["new_request_only_single_metadata_command"] and
         not p["Owner_capture_executed"],
         "all ten complete private-body inverses and whole legacy entry/frame/typed-body preservation")
    for name in ("old_HTORCH03_complete_entry_and_frame_bodies_preserved","old_opcode96_all_modes_and_refusals_preserved",
        "new_protocol_single_read_only_metadata_command","is_view_direct_descriptor_field408","original_response_header32_preserved",
        "all_package_directories_closed","all_original_source_modes_preserved","all_complete_inputs_reread"):
        need(d[name] is True,"complete versioned inspection predicate: "+name)
    need(d["new_protocol_magic"]=="HTINSP01" and d["new_protocol_version"]==1,
         "inspection requires its distinct explicit version selection")
    for name in ("native_compilation_executed","native_numeric_executed","Torch_executed","Owner_capture_executed","numerical_qualification_transferred"):
        need(d[name] is False,"no numerical, capture or source qualification transfer: "+name)
    need(d["storage_hex_status"]=="OPEN_NOT_RETURNED" and d["full35_status"]=="OPEN" and
         d["highest_SSA_slot"]<=2047 and d["original_SSA_ceiling"]==2047 and d["original_max_block_arguments"]==16 and
         d["dense_envelope"]["functions"]==3710 and d["complete_original_call_ABI_and_DAG"],
         "complete original ABI/DAG/SSA and independent qualification boundaries")
    names={"restored_original_"+name for name in NAMES}|{"missing_private_lookup","new_protocol_selects_legacy_magic",
        "unversioned_header_accepted","new_protocol_allows_mutating_opcode","leaf_field_substituted_for_view","duplicate_complete_function"}
    need(len(d["negative_controls"])==8 and {r["name"] for r in d["negative_controls"]}==names and
         all(r["status"]=="REJECTED" and r["error"] for r in d["negative_controls"]),
         "all eight complete actual source corruption controls")
    parent=d["complete_parent_source_proof"]
    need(pin(encode(parent))==d["parent_source_proof_identity"],"entire canonical parent source proof")
    inherited=old.validate(parent,common,base,Adam)
    expected={r["name"]:(r["source"],r["functions"]) for r in parent["all_seventeen_direct_whole_source_inverses"]}
    direct=d["all_seventeen_direct_whole_source_inverses"]
    need(len(direct)==17 and {r["name"]:(r["source"],r["functions"]) for r in direct}==expected and
         all(r["complete_byte_inverse"] for r in direct),"all17 direct complete source inverses")
    physical=d["complete_parent_physical_admission"]
    need(pin(encode(physical))==d["parent_physical_admission_identity"] and
         physical["status"]=="PASS_COMPLETE_PHYSICAL3700_ADAM_ORDER_AND_ORIGINAL_COMMON_CHAIN" and
         physical["source"]==PARENT_SOURCE and physical["source_proof"]==d["parent_source_proof_identity"] and
         physical["all_package_directories_closed"] and physical["all_frozen_source_modes_0644"] and
         physical["all_full_inputs_reread"] and physical["original3675_builder_gate_still_required"] and
         not physical["numerical_qualification_transferred"],"entire physical parent chain")
    need(len(d["source_inputs"])==10,"all ten complete inspection component sources")
    common.capacity(d["complete_original_partition_report"],SOURCE,3710)
    need(d["complete_original_partition_report"]["units_planned"]==32,"actual full32-unit source partition")
    return inherited
def admit(output,source_root,parent_output,parent_native,capture):
    output,source_root,parent_output,parent_native=map(lambda p:Path(p).resolve(strict=True),(output,source_root,parent_output,parent_native))
    book={};composition_book={}
    def bound(path,wanted=None):
        path=Path(path);raw=capture(path,wanted);need(type(raw) is bytes,"complete immutable captured bytes")
        item={**pin(raw),"mode":stat.S_IMODE(path.stat().st_mode)};key=str(path.resolve())
        if key in book:need(book[key]==item,"complete repeated source bytes and mode unchanged")
        book[key]=item;return raw
    def composition_bound(path,wanted=None):
        raw=bound(path,wanted);key=str(Path(path).resolve());composition_book[key]=book[key];return raw
    own=closed(source_root,bound,"source-lock.json",None,10)
    Cnew=module(source_root/"compose.py","metadata3700_physical_composer")
    G=module(source_root/"graft.py","metadata3700_physical_graft")
    old=legacy(parent_native,composition_bound)
    args,request_raw=Cnew.parent_arguments(parent_output,parent_native,composition_bound)
    basis=args["--basis-package"];common_root=args["--common-package"];saved=args["--parent"]
    inherited,parent_physical=old.admit(parent_output,parent_native/"source-package",basis,common_root,
        args["--adam-package"],args["--mse-package"],args["--patch-package"],composition_bound,
        saved_parent=saved,actual_parent=args["--actual-parent"],actual_common=args["--actual-common"])
    parent_proof_raw=composition_bound(parent_output/"source-admission.json",parent_physical["source_proof"])
    parent=composition_bound(parent_output/"aggregate.hepta",PARENT_SOURCE)
    proof_raw=bound(output/"source-admission.json");d=json.loads(proof_raw)
    need(encode(d)==proof_raw,"canonical complete actual metadata proof")
    common=old.legacy(common_root,composition_bound)
    base=module(basis/"source_admission.py","metadata3700_complete_original3692")
    Adam=common.legacy(composition_bound)
    checked=validate(d,old,common,base,Adam)
    need(checked==inherited and encode(d["complete_parent_source_proof"])==parent_proof_raw and
         d["complete_parent_physical_admission"]==parent_physical and
         d["parent_source_invocation_identity"]==pin(request_raw) and
         d["complete_parent_source_invocation"]==json.loads(request_raw),"all actual original reports and invocation equal complete embedded records")
    need(own==d["source_inputs"] and json.loads(bound(source_root/"source-lock.json"))["schema"]==
         "heptatorch.public-tensor-inspection.source-lock.v1","all ten complete source inputs actually executed")
    raw_inputs={name:bound(source_root/name,wanted) for name,wanted in own.items()}
    focused=module(source_root/"check_source.py","metadata3700_complete_focused_check").verify(source_root)
    candidate=bound(output/"aggregate.hepta",SOURCE)
    projection=G.project(candidate,parent,raw_inputs)
    need(projection==d["whole_parent_projection"],"actual whole3710 forward/inverse independently reexecuted")
    previous=module(parent_native/"source-package/compose.py","metadata3700_original_ancestor_composer")
    calls=module(basis/previous.CHECKS/"basis-call-checker.py","metadata3700_physical_original_calls")
    sourcecheck=module(basis/previous.CHECKS/"basis-source-checker.py","metadata3700_physical_original_source")
    slots=module(basis/previous.CHECKS/"basis-ssa-slot-checker.py","metadata3700_physical_original_slots")
    dense=module(basis/previous.CHECKS/"basis-dense-builder.py","metadata3700_physical_original_dense")
    before=calls.functions(parent.decode());current=calls.functions(candidate.decode());parsed=dense.parse_source(candidate)
    need(len(before)==3700 and len(current)==parsed["functions"]==3710 and
         {n:b.decode() for n,b in parsed["definitions"].items()}==current,"actual full dense parser and3710 complete definitions")
    highest=0
    for name,body in current.items():
        sourcecheck.check_function(name,body.encode());slot=slots.highest_slot(body.encode())
        need(slot<=2047,"original2047 SSA ceiling");highest=max(highest,slot)
    actual_calls=calls.check_calls(before,current)
    need(highest==d["highest_SSA_slot"] and actual_calls==d["complete_original_call_ABI_and_DAG"] and
         {k:parsed[k] for k in ("functions","blocks","instructions")}==d["dense_envelope"],
         "entire original source/ABI/DAG/SSA gate independently reexecuted")
    origins=previous.ancestors(basis,parent_output/"previous3700",composition_bound(saved),calls)
    whole=module(basis/"source-package/basis-mse3619-v5/compose.py","metadata3700_physical_whole_inverse")
    direct=[whole.whole_inverse(candidate,current,raw,calls,name) for name,raw in origins.items()]
    need(direct==d["all_seventeen_direct_whole_source_inverses"],"all17 physical whole-source inverses independently reexecuted")
    del origins
    folder=output/"partition";part_raw=bound(folder/"partition.json",d["partition_report_identity"]);part=json.loads(part_raw)
    need(part==d["complete_original_partition_report"],"whole actual partition equals embedded source proof");common.capacity(part,SOURCE,3710)
    manifest_raw=composition_bound(folder/"manifest.json");manifest=json.loads(manifest_raw)
    need(pin(manifest_raw)["sha256"]==part["manifest_sha256"] and manifest["runtime"]["sha256"]==SOURCE["sha256"] and
         manifest["runtime"]["functions"]==3710 and len(manifest["units"])==part["units_planned"]==32,"entire new32-unit partition")
    units={r["name"]:r for r in part["partition_capacity"]["source_units"]}
    need(len(units)==32 and set(units)=={r["name"] for r in manifest["units"]},"all32 complete source units")
    wanted={"manifest.json","partition.json"}
    for row,identity in [(manifest["runtime"],SOURCE)]+[(r,{"bytes":units[r["name"]]["bytes"],"sha256":units[r["name"]]["sha256"]}) for r in manifest["units"]]:
        rel=Path(row["path"]);need(not rel.is_absolute() and ".." not in rel.parts and rel.as_posix()==row["path"],"canonical partition member")
        need(row["sha256"]==identity["sha256"],"whole partition member identity")
        composition_bound(folder/rel,identity);wanted.add(row["path"])
    paths=list(folder.rglob("*"))
    need(all(not p.is_symlink() for p in paths) and
         {p.relative_to(folder).as_posix() for p in paths if p.is_file()}==wanted,"entire closed new source partition")
    for name in wanted:need(stat.S_IMODE((folder/name).stat().st_mode)==0o644,"every partition product preserves mode0644")
    for path,sha in part["inputs"].items():need(pin(bound(Path(path)))["sha256"]==sha,"all actual partition input files")
    need(composition_book==d["physical_inputs"],"exact complete original composer physical ledger and all modes independently reproduced")
    for path,want in list(book.items()):
        raw=capture(Path(path),{"bytes":want["bytes"],"sha256":want["sha256"]})
        need(type(raw) is bytes and pin(raw)=={"bytes":want["bytes"],"sha256":want["sha256"]} and
             stat.S_IMODE(Path(path).stat().st_mode)==want["mode"],"entire physical ledger and modes reread")
    report={"schema":"heptatorch.public-tensor-inspection.physical-source-admission.v1",
        "status":"PASS_COMPLETE_PHYSICAL_VERSIONED_INSPECTION_AND_ORIGINAL3700_CHAIN","source":SOURCE,"source_proof":pin(proof_raw),
        "parent":PARENT_SOURCE,"complete_parent_admission":parent_physical,"complete_focused_source_check":focused,
        "whole_parent_projection":projection,"all_seventeen_physical_source_inverses":direct,
        "complete_original_call_ABI_and_DAG":actual_calls,"highest_SSA_slot":highest,
        "physical_partition":{"root":str(folder),"proof":pin(part_raw),"manifest":pin(manifest_raw),"complete_files":len(wanted)},
        "source_population_counts":{"inspection":10,"parent_native":15,"common_native":16,"basis_native":364,"Adam":12,"MSE":25,"patch":9},
        "all_package_directories_closed":True,"all_frozen_source_modes_0644":True,"all_full_inputs_reread":True,
        "complete_composer_physical_ledger_reproduced":True,"physical_inputs":book,"original3675_builder_gate_still_required":True,
        "new_native_built":False,"numerical_qualification_transferred":False,"Owner_capture_executed":False,
        "storage_hex_status":"OPEN_NOT_RETURNED","full35_status":"OPEN"}
    return inherited,report
