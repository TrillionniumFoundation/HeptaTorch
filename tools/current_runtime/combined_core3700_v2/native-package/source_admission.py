#!/usr/bin/env python3
"""Admit the whole physical3700 source and both complete component chains."""
import hashlib,importlib.util,json,stat
from pathlib import Path
HERE=Path(__file__).resolve().parent
SOURCE={"bytes":11900763,"sha256":"e9f1ce5fedf32ec56eedc73687686afeffeee02e78b4f614f9e4d48665b8cb03"}
PARENT={"bytes":11877133,"sha256":"24e1539a478c9a4c5409392c2e0bd775bb5532cb352d20193488f7ff9d4d3de3"}
SAVED={"bytes":11610531,"sha256":"44ccd9f062f180a3e9a540f9e83b04396ddf0b554a5e88e555f1431676002b15"}
ADAM={"bytes":11881356,"sha256":"7049c2cea429ba39588158e8423b5e8bd133df9a0cec43a87874e6c7bc180fc2"}
ADAM_PROOF={"bytes":851465,"sha256":"5dc080c8f27e033c9f48a3d5fc29bc654b15f6645122dc591d8ce94be98e5000"}
MSE={"bytes":11896540,"sha256":"a213233bbec3aca864469ce882d654ed68585e9c2a813ed22bce8fbd85df861a"}
COMMON={"bytes":11825347,"sha256":"35f957734d1597250b3a448ad442916084d1e016c1b947364cd230138793ab06"}
OLD_READER={"bytes":8903,"sha256":"e52d0b0e2734d0b193b64af51625bfd9716063392a93ce187631c0777f90113c"}
CHANGED=["owned_adam_new_step","owned_adam_step_exponent","owned_adam_apply","mse3602_tensor"]
ADDED=["adam_default_previous_step_exponent","adam_default_f64_step_exponent","adam_default_increment_step",
 "mse_reduce_order_element","mse_reduce_order_cascade","mse_reduce_order_lane","mse_reduce_order_sum","mse_reduce_order_tensor"]
def need(ok,message):
    if not ok:raise ValueError(message)
def pin(raw):return {"bytes":len(raw),"sha256":hashlib.sha256(raw).hexdigest()}
def encode(value):return (json.dumps(value,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def module(path,name):
    spec=importlib.util.spec_from_file_location(name,path);value=importlib.util.module_from_spec(spec);spec.loader.exec_module(value);return value
def legacy(capture):
    capture(HERE/"basis-adam-source-admission.py",OLD_READER)
    return module(HERE/"basis-adam-source-admission.py","core3700_complete_Adam_admission")
def admit_basis(root,capture):
    return legacy(capture).admit_basis(root,capture)
def closed(root,capture,wanted,count):
    root=Path(root);raw=capture(root/"source-lock.json",wanted);lock=json.loads(raw)
    expected={**lock["files"],"source-lock.json":pin(raw)};paths=list(root.rglob("*"))
    need(len(expected)==count and all(not p.is_symlink() for p in paths) and
         {p.relative_to(root).as_posix() for p in paths if p.is_file()}==set(expected),"entire closed component population")
    for name,want in expected.items():
        p=Path(name);need(not p.is_absolute() and ".." not in p.parts and p.as_posix()==name,"canonical relative component input")
        capture(root/p,want);need(stat.S_IMODE((root/p).stat().st_mode)==0o644,"every complete component source mode0644")
    return expected
def capacity(d,source,functions):
    c=d["partition_capacity"]
    need(d["status"]=="SOURCE_CHECKED_NATIVE_NOT_RUN" and d["source_sha256"]==source["sha256"] and
         c["status"]=="PASS_SOURCE_ONLY" and c["source"]==source and c["functions"]==functions and
         0<c["units"]<=64 and c["global_patch_capacity"]==32768 and c["external_call_sites"]<=32768 and
         c["complete_original_partition_source_inverse"] and c["all_original_unit_limits_preserved"] and
         c["whole_aggregate_bytes_unchanged"] and c["all_complete_function_bodies_unchanged"] and
         c["original_topological_order_unchanged"] and c["unchanged_support_sources"] and
         c["partition_derivation"]["complete_original_file_inverse"] and
         c["partition_derivation"]["original_outer_source_manifest_body_ABI_DAG_and_unit_checks_preserved"] and
         c["partition_derivation"]["all_original_limits_preserved"] and not c["numerical_qualification_granted"],
         "whole original partition and all unmodified capacity predicates")
def validate(d,original_admission,adam_admission):
    need(d["schema"]=="heptatorch.combined-core3700.source.v1" and d["status"]=="PASS_COMPLETE_CORE3700_SOURCE_ONLY" and
         d["source"]==SOURCE and d["parent"]==PARENT and d["saved_parent"]==SAVED and d["functions"]==3700 and
         d["changed_functions"]==CHANGED and d["added_functions"]==ADDED and d["unchanged_parent_functions"]==3688,
         "whole exact new3700 source and full body census")
    need(d["component_sources"]=={"Adam3695":ADAM,"MSE3697":MSE} and
         d["whole_component_projections"]=={"whole_Adam3695_projection":ADAM,"whole_MSE3697_projection":MSE,
          "whole_common3692_projection":PARENT,"all_three_complete_byte_inverses":True},"both whole component projections")
    for name in ("whole_parent_byte_inverse","all17_original_parent_controls_reexecuted","complete_original353_source_population_preserved",
        "all_complete_component_producers_executed","all_original_source_controls_reexecuted","L1_whole_body_unchanged",
        "all_original_MSE_gradient_Version_Saved_bodies_unchanged","all_other_optimizer_and_cumsum_and_ND_bodies_unchanged",
        "all_inputs_unchanged","all_actual_source_modes_preserved","original_same_parent63_FAIL4_preserved","original_fixed_references_unchanged"):
        need(d[name] is True,"complete new source predicate: "+name)
    for name in ("native_compilation_executed","Torch_reference_executed","native_numeric_executed","numerical_qualification_transferred"):
        need(d[name] is False,"no inherited numerical qualification: "+name)
    need(d["full35_status"]=="OPEN" and d["highest_SSA_slot"]<=2047 and d["original_SSA_ceiling"]==2047 and
         d["original_max_block_arguments"]==16 and d["dense_envelope"]["functions"]==3700 and d["complete_call_ABI_and_DAG"],
         "unchanged original complete SSA/ABI/DAG and qualification boundary")
    controls=d["negative_controls"]
    need(len(controls)==6 and {r["name"] for r in controls}=={"removed_MSE_callee","removed_default_Adam_constructor",
      "removed_original_F32_fallback","removed_checked_MSE_reader","reordered_whole_helper_suffix","duplicate_MSE_helper"} and
      all(r["status"]=="REJECTED" and r["error"] for r in controls),"all six real join controls")
    need(len(d["source_inputs"])==5 and len(d["original_native_package_inputs"])==364 and
         len(d["Adam_source_inputs"])==12 and len(d["MSE_source_inputs"])==25,"all five complete input populations")
    ad=d["complete_Adam_source_proof"]
    need(pin(encode(ad))==ADAM_PROOF and d["Adam_source_proof_identity"]==ADAM_PROOF,"entire original851465-byte Adam proof")
    common=adam_admission.validate(ad,original_admission)
    parent=ad["complete_original_common3692_source_proof"]
    need(d["complete_original_parent_proof_identity"]==pin(encode(parent)),"entire original691935-byte common proof")
    expected={r["name"]:(r["source"],r["functions"]) for r in parent["all_seventeen_whole_source_inverses"]}
    direct=d["all_seventeen_direct_whole_source_inverses"]
    need(len(direct)==17 and {r["name"]:(r["source"],r["functions"]) for r in direct}==expected and
         all(r["complete_byte_inverse"] for r in direct),"all17 direct whole candidate-to-ancestor inverses")
    md=d["complete_MSE_source_proof"]
    need(md["status"]=="PASS_COMPLETE_MSE_SUM_ORDER_SOURCE_ONLY" and md["parent"]==PARENT and md["source"]==MSE and
         md["functions"]==3697 and md["changed_functions"]==["mse3602_tensor"] and md["added_functions"]==ADDED[3:] and
         md["unchanged_previous_functions"]==3691 and md["whole_previous_source_byte_inverse"] and
         md["L1_all_original_bytes_unchanged"] and md["all_Adam_Saved_gradient_Version_bodies_unchanged"] and
         md["all_inputs_unchanged"] and len(md["source_inputs"])==25 and md["previous_source_input_count"]==364 and
         md["highest_SSA_slot"]<=2047 and md["original_SSA_ceiling"]==2047 and md["original_max_block_arguments"]==16 and
         md["complete_original_call_ABI_and_DAG"] and not md["native_compilation_executed"] and
         not md["Torch_reference_executed"] and not md["numerical_qualification_transferred"],"whole unchanged MSE component predicates")
    need(md["source_inputs"]=={n:{"bytes":r["bytes"],"sha256":r["sha256"]} for n,r in d["MSE_source_inputs"].items()} and
         len(md["negative_controls"])==5 and all(r["status"]=="REJECTED" and r["error"] for r in md["negative_controls"]),
         "all25 MSE sources and all five original MSE source controls")
    capacity(md["complete_original_partition_report"],MSE,3697)
    capacity(d["complete_original_partition_report"],SOURCE,3700)
    return common
def admit(output,source_root,basis_native,adam_package,mse_package,capture,*,saved_parent,actual_parent):
    output,source_root,basis_native,adam_package,mse_package=map(Path,(output,source_root,basis_native,adam_package,mse_package))
    book={}
    def bound(path,wanted=None):
        path=Path(path);raw=capture(path,wanted)
        need(type(raw) is bytes,"immutable complete captured bytes")
        book[str(path.resolve())]={"bytes":len(raw),"sha256":hashlib.sha256(raw).hexdigest(),"mode":stat.S_IMODE(path.stat().st_mode)}
        return raw
    old=legacy(bound);basis_manifest=old.admit_basis(basis_native,bound)
    original_admission=module(basis_native/"source_admission.py","core3700_original3692_admission")
    raw=bound(output/"source-admission.json");document=json.loads(raw)
    need(encode(document)==raw,"canonical complete actual combined source proof")
    common=validate(document,original_admission,old)
    source_inputs=closed(source_root,bound,None,5)
    need(json.loads(bound(source_root/"source-lock.json"))["schema"]=="heptatorch.combined-core3700.source-lock.v2" and
         source_inputs==document["source_inputs"],"new closed/mode-gated five-source producer actually executed")
    locks=json.loads(bound(source_root/"component-lock.json"))
    ain=closed(adam_package,bound,locks["Adam_source_lock"],12)
    minp=closed(mse_package,bound,locks["MSE_source_lock"],25)
    base_expected={**basis_manifest["files"],"native-source-manifest.json":locks["basis_native_manifest"]}
    need(document["original_native_package_inputs"]=={n:dict(p,mode=0o644) for n,p in base_expected.items()} and
         document["Adam_source_inputs"]=={n:dict(p,mode=0o644) for n,p in ain.items()} and
         document["MSE_source_inputs"]=={n:dict(p,mode=0o644) for n,p in minp.items()},
         "entire5/364/12/25 actual source populations and original0644 permissions")
    original_common,original_report=old.admit(output/"adam3695",adam_package,basis_native,bound)
    need(original_common==common,"entire unmodified Adam and3692 physical source admission")
    whole_adam=bound(output/"adam3695/source-admission.json",ADAM_PROOF)
    need(whole_adam==encode(document["complete_Adam_source_proof"]),"whole physical and embedded Adam proof equal")
    whole_mse=bound(output/"mse3697/source-admission.json",document["MSE_source_proof_identity"])
    need(whole_mse==encode(document["complete_MSE_source_proof"]),"whole physical and embedded MSE proof equal")
    saved=bound(saved_parent,SAVED);original=bound(actual_parent,PARENT)
    reproduced=bound(output/"adam3695/common3692/aggregate.hepta",PARENT)
    need(original==reproduced,"whole current physical parent equals full reproduced source")
    adam=bound(output/"adam3695/aggregate.hepta",ADAM);mse=bound(output/"mse3697/aggregate.hepta",MSE)
    candidate=bound(output/"aggregate.hepta",SOURCE)
    checks=basis_native/"source-package/basis-mse3619-v5/basis-v4/basis-core3617"
    C=module(checks/"basis-call-checker.py","core3700_physical_calls")
    G=module(source_root/"compose.py","core3700_physical_source_projection")
    before=C.functions(original.decode());a=C.functions(adam.decode());m=C.functions(mse.decode());current=C.functions(candidate.decode())
    a_suffix=b"".join(a[n].encode() for n in G.A_ADDED);m_suffix=b"".join(m[n].encode() for n in G.M_ADDED)
    projections=G.projections(candidate,original,adam,mse,before,current,a_suffix,m_suffix,C)
    need(projections==document["whole_component_projections"],"both whole physical component projections independently replayed")
    previous=module(basis_native/"source-package/basis-core3692/compose.py","core3700_physical_ancestors")
    previous_root=output/"adam3695/common3692/previous-core3692"
    ancestors=previous.common_ancestors(previous.source_inputs(),saved,bound(previous_root/"common3675/aggregate.hepta",COMMON),C)
    for name,relative in (("mse3608","basis3608/aggregate.hepta"),("mse_core3617","core3617/aggregate.hepta"),
                         ("mse_hooked3619","hooked3619/aggregate.hepta"),("mse3619","aggregate.hepta")):
        ancestors[name]=bound(previous_root/"mse3619"/relative)
    ancestors["previous_core3692"]=bound(previous_root/"aggregate.hepta")
    ancestors["mse3619_v5"]=bound(output/"adam3695/common3692/mse3619-v5/aggregate.hepta")
    W=module(basis_native/"source-package/basis-mse3619-v5/compose.py","core3700_physical_whole_inverse")
    direct=[W.whole_inverse(candidate,current,raw,C,name) for name,raw in ancestors.items()]
    need(direct==document["all_seventeen_direct_whole_source_inverses"],"all17 complete physical/current ancestor inverses independently replayed")
    del ancestors
    physical_partitions=[]
    for root,d,source,functions in ((output,document,SOURCE,3700),(output/"mse3697",document["complete_MSE_source_proof"],MSE,3697)):
        folder=root/"partition";part_raw=bound(folder/"partition.json",d["partition_report_identity"]);part=json.loads(part_raw)
        need(part==d["complete_original_partition_report"],"whole actual partition proof equals embedded report")
        capacity(part,source,functions)
        mr=bound(folder/"manifest.json");manifest=json.loads(mr)
        need(pin(mr)["sha256"]==part["manifest_sha256"] and manifest["runtime"]["sha256"]==source["sha256"] and
             manifest["runtime"]["functions"]==functions and len(manifest["units"])==part["units_planned"],"whole actual partition manifest")
        rows={r["name"]:r for r in part["partition_capacity"]["source_units"]}
        need(len(rows)==len(manifest["units"]) and set(rows)=={r["name"] for r in manifest["units"]},"all actual source units")
        wanted_files={"manifest.json","partition.json"}
        for row,want in [(manifest["runtime"],source)]+[(r,{"bytes":rows[r["name"]]["bytes"],"sha256":rows[r["name"]]["sha256"]}) for r in manifest["units"]]:
            rel=Path(row["path"]);need(not rel.is_absolute() and ".." not in rel.parts and rel.as_posix()==row["path"],"ordinary partition member")
            need(row["sha256"]==want["sha256"],"actual unit full SHA")
            bound(folder/rel,want);wanted_files.add(row["path"])
        actual=list(folder.rglob("*"))
        need(all(not p.is_symlink() for p in actual) and {p.relative_to(folder).as_posix() for p in actual if p.is_file()}==wanted_files,"entire source partition output population")
        for path,sha in part["inputs"].items():need(pin(bound(Path(path)))["sha256"]==sha,"whole actual original partition input")
        physical_partitions.append({"root":str(folder.resolve()),"proof":pin(part_raw),"manifest":pin(mr),"complete_files":len(wanted_files)})
    for path,want in list(book.items()):
        fresh=capture(Path(path),{"bytes":want["bytes"],"sha256":want["sha256"]})
        need(stat.S_IMODE(Path(path).stat().st_mode)==want["mode"] and pin(fresh)=={"bytes":want["bytes"],"sha256":want["sha256"]},"complete ledger reread and actual mode preserved")
    report={"schema":"heptatorch.core3700.complete-build-source-admission.v1","status":"PASS_COMPLETE_PHYSICAL3700_AND_UNCHANGED_PARENT_ADMISSION",
      "source":SOURCE,"source_proof":pin(raw),"original_source":PARENT,"complete_original_Adam_and_parent_admission":original_report,
      "whole_component_projections":projections,"all_seventeen_physical_source_inverses":direct,
      "physical_partitions":physical_partitions,"source_population_counts":{"focused":5,"basis_native":364,"Adam":12,"MSE":25},
      "all_package_directories_closed":True,"all_frozen_source_modes_0644":True,"all_full_inputs_reread":True,
      "physical_inputs":book,"original3675_builder_gate_still_required":True,"new_native_built":False,
      "numerical_qualification_transferred":False,"full35_status":"OPEN"}
    return common,report
