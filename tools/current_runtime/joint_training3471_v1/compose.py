#!/usr/bin/env python3
"""Integrate corrected class-index losses into the complete rank-n training source."""
import argparse,hashlib,importlib.util,json,stat,sys
from pathlib import Path
HERE=Path(__file__).resolve().parent
REPOSITORY=HERE.parents[2]
PARENT={"bytes":11188689,"sha256":"e3727544e7035d1ef4966da56a7b646eb84a2a1edf90f6508436c2ceea2ec6cf"}
TRIPLE={"bytes":11156613,"sha256":"b1374c5f5a8f46588e9cbcc7e49e26a5e9f7ac24cb927cf776574b2024758b60"}
AMSGRAD={"bytes":11182522,"sha256":"2346dc3e40eb6950d04635d062d047082b1754cf11ff9a6b8619bbf4273486b2"}
PREVIOUS={"bytes":11308738,"sha256":"18786466fbc46d2ae1a52cc9578bbfa8a5216a46c7104a113927cea7b4c0bab3"}
CE2={"bytes":11218121,"sha256":"db0637b1c4e8611beb73dc95db65d9a15b706f2981307508b170ed97d1c13b5e"}
CE3={"bytes":11225915,"sha256":"1377ada407c286f3d6057166dd2ec35c89e61dfdde56a180715821ba6ded1e3c"}
BASIS_COUNT=52
AMS_PATH="tools/current_runtime/owned_amsgrad3410_v1"
ADAM_PATH="tools/current_runtime/owned_adam_lerp3424_v1"
OLD_PATH="tools/current_runtime/joint_training3466_v1"
CE2_PATH="tools/current_runtime/class_index_cross_entropy_v2"
CE3_PATH="tools/current_runtime/class_index_cross_entropy_v3"
def need(v,m):
    if not v:raise ValueError(m)
def pin(raw):
    if isinstance(raw,str):raw=raw.encode()
    return {"bytes":len(raw),"sha256":hashlib.sha256(raw).hexdigest()}
def read(path):
    p=Path(path);a=p.lstat()
    need(stat.S_ISREG(a.st_mode) and a.st_nlink==1 and not p.is_symlink(),"ordinary complete input "+str(p))
    raw=p.read_bytes();b=p.lstat()
    need(len(raw)==a.st_size and all(getattr(a,k)==getattr(b,k) for k in ("st_dev","st_ino","st_mode","st_nlink","st_size","st_mtime_ns","st_ctime_ns")),"stable complete input "+str(p))
    return raw
def module(path,name):
    spec=importlib.util.spec_from_file_location(name,path);m=importlib.util.module_from_spec(spec)
    sys.modules[name]=m;spec.loader.exec_module(m);return m
def source_input_paths(repository=REPOSITORY):
    lock=json.loads(read(HERE/"basis-lock.json"))
    need(lock["schema"]=="heptatorch.joint-training3471.complete-basis.v1" and len(lock["files"])==BASIS_COUNT,"complete original source closure")
    return [HERE/"compose.py",HERE/"basis-lock.json"]+[Path(repository)/name for name in sorted(lock["files"])]
def source_inputs(repository):
    lock=json.loads(read(HERE/"basis-lock.json"));inputs={}
    for path in source_input_paths(repository):inputs[str(path.resolve())]=pin(read(path))
    for name,want in lock["files"].items():
        rel=Path(name);need(not rel.is_absolute() and ".." not in rel.parts,"contained original source")
        need(inputs[str((Path(repository)/rel).resolve())]==want,"whole fixed basis "+name)
    return inputs
def recover_triple(raw,repository,A):
    adam_text = raw.decode()
    adam = A.functions(adam_text)
    need(len(adam) == 3427, "complete Adam parent census")
    lerp_helpers = A.functions(read(repository / ADAM_PATH / "helpers.hepta").decode())
    need(len(lerp_helpers) == 3, "three complete original lerp additions")
    for name, body in lerp_helpers.items():
        need(adam.get(name) == body, "unchanged complete lerp helper: " + name)
    before = '  v34:u64 = call(v31,v16,v33) {"function":"lerpf"}'
    after = '  v34:u64 = call(v0,v1,v2,v4,v31,v16,v33) {"function":"owned_adam_lerpf_layout"}'
    restored = dict(adam)
    for name in ("owned_adam_element", "owned_amsgrad_element4"):
        restored[name] = A.once(restored[name], after, before)
    ams_text = A.FUNCTION.sub(lambda m: "" if m[2] in lerp_helpers else restored[m[2]], adam_text)
    ams_raw = ams_text.encode()
    need(pin(ams_raw) == AMSGRAD, "whole Adam-to-AMSGrad source inverse")
    ams = A.functions(ams_text)
    ams_proof = json.loads(read(repository / AMS_PATH / "evidence/source-admission.json"))
    need(ams_proof["source"] == AMSGRAD and ams_proof["parent"] == TRIPLE
         and ams_proof["functions"] == 3424 and ams_proof["whole_parent_byte_inverse"],
         "original full AMSGrad source derivation")
    ams_added = set(ams_proof["added_functions"])
    need(len(ams_added) == 14 and ams_added <= set(ams), "fourteen original AMSGrad additions")
    restored = dict(ams)
    restored["owned_adam_audit_state"] = A.rename(
        ams["owned_amsgrad_audit_state3"], "owned_amsgrad_audit_state3", "owned_adam_audit_state")
    for row in reversed(json.loads(read(repository / AMS_PATH / "patches.json"))):
        restored[row["name"]] = A.once(restored[row["name"]], row["after"], row["before"])
    triple_text = A.FUNCTION.sub(lambda m: "" if m[2] in ams_added else restored[m[2]], ams_text)
    triple_raw = triple_text.encode()
    need(pin(triple_raw) == TRIPLE, "whole recovered qualified triple3410 source")
    triple = A.functions(triple_text)
    need(len(triple) == 3410, "all original triple functions recovered")
    return triple_raw
def compose(parent,repository=REPOSITORY):
    repository=Path(repository).resolve();parent=Path(parent);inputs=source_inputs(repository)
    raw=read(parent);need(pin(raw)==PARENT,"whole qualified3427 parent")
    inputs[str(parent.resolve())]=PARENT
    J=module(repository/OLD_PATH/"compose.py","joint3471_previous_training3466")
    previous,_,old_proof=J.compose(parent,repository)
    need(pin(previous)==PREVIOUS and old_proof["functions"]==3466,"whole original3466 source producer")
    A=module(repository/AMS_PATH/"compose.py","joint3471_original_amsgrad")
    triple_raw=recover_triple(raw,repository,A);triple=A.functions(triple_raw.decode())
    E2=module(repository/CE2_PATH/"compose.py","joint3471_original_ce_v2")
    E3=module(repository/CE3_PATH/"compose.py","joint3471_corrected_ce_v3")
    E2.source_inputs();E3.source_inputs()
    old_ce_raw,old_ce_proof,old_ce=E2.generate(triple_raw)
    ce_raw,ce_proof,ce=E3.generate(triple_raw)
    need(pin(old_ce_raw)==CE2 and pin(ce_raw)==CE3,"both whole class-index source identities")
    need(len(old_ce)==3427 and len(ce)==3432,"complete original and corrected loss populations")
    ce_controls=E3.negative_controls(triple_raw,ce_raw,ce)
    need(len(ce_controls)==14 and all(row["status"]=="REJECTED" for row in ce_controls),"all nine original and five new loss source controls")
    old=A.functions(previous);old_added=set(old_ce)-set(triple);new_added=set(ce)-set(triple);wrappers=set(E3.WRAPPED)
    need(len(old_added)==17 and len(new_added)==22 and len(wrappers)==7,"complete loss replacement domain")
    need(old_added<=new_added and not (new_added-old_added)&set(old),"fresh five complete helper definitions")
    need(all(old[name]==old_ce[name] for name in wrappers|old_added),"whole original loss predecessors in combined source")
    old_suffix="".join(old_ce[name] for name in sorted(old_added));new_suffix="".join(ce[name] for name in sorted(new_added))
    need(old_ce_raw.endswith(old_suffix.encode()) and ce_raw.endswith(new_suffix.encode()),"entire sorted loss suffixes")
    need(previous.count(old_suffix)==1,"one complete old loss suffix")
    candidate=previous.replace(old_suffix,new_suffix,1)
    for name in sorted(wrappers):
        need(candidate.count(old[name])==1,"one whole original public wrapper "+name)
        candidate=candidate.replace(old[name],ce[name],1)
    current=A.functions(candidate)
    need(len(current)==3471 and set(current)==set(old)|(new_added-old_added),"entire3471 function census")
    for name in set(old)-(wrappers|old_added):need(current[name]==old[name],"whole unrelated function retained "+name)
    for name in wrappers|new_added:need(current[name]==ce[name],"whole corrected loss implementation "+name)
    recovered=candidate.replace(new_suffix,old_suffix,1)
    for name in sorted(wrappers,reverse=True):
        need(recovered.count(ce[name])==1,"one inverse public wrapper "+name)
        recovered=recovered.replace(ce[name],old[name],1)
    need(recovered==previous,"every original3466 byte recovered")
    unrelated_added=set(old)-set(old_ce);unrelated_changed={name for name in old_ce if old[name]!=old_ce[name]}
    need(len(unrelated_added)==39 and not unrelated_changed&wrappers,"optimizer and I64 changes independent of new loss wrappers")
    inverse_ce=A.FUNCTION.sub(lambda m:"" if m[2] in unrelated_added else (ce[m[2]] if m[2] in unrelated_changed else m[1]),candidate)
    need(inverse_ce.encode()==ce_raw,"every corrected3432 class-index source byte recovered")
    for name in old_proof["rankn_changed_functions"]+old_proof["rankn_added_functions"]:
        need(current[name]==old[name],"whole qualified rank-n implementation retained "+name)
    i64=old_proof["I64_argument"];need(pin(current[i64["target"]])==i64["after"],"whole I64 argument successor retained")
    B=E3.load(repository/CE3_PATH/"basis-dense-builder.py","joint3471_original_dense")
    C=E3.load(repository/CE3_PATH/"basis-call-checker.py","joint3471_original_calls")
    S=E3.load(repository/CE3_PATH/"basis-source-checker.py","joint3471_original_ssa")
    V=E3.load(repository/CE3_PATH/"basis-ssa-slot-checker.py","joint3471_original_slots")
    dense=B.parse_source(candidate.encode())
    need(dense["functions"]==3471 and not dense["imports"] and not dense["exports"] and {name:body.decode() for name,body in dense["definitions"].items()}==current,"original dense parser consumes every candidate byte")
    highest=0
    for name,body in current.items():
        S.check_function(name,body.encode());highest=max(highest,V.highest_slot(body.encode()))
    need(highest<=2047,"unchanged original2047 SSA ceiling")
    calls=C.check_calls(old,current);A.verify_hia(current,wrappers|new_added)
    controls=[];at=candidate.index(current["owned_rankn_adam_counts"])
    try:B.parse_source((candidate[:at]+"\n"+candidate[at:]).encode())
    except ValueError as exc:
        need("unparsed HIA top-level bytes" in str(exc),"complete dense envelope rejection")
        controls.append({"name":"extra_top_level_separator","status":"REJECTED","error":str(exc)})
    else:raise ValueError("extra separator accepted")
    incoming=[name for name in new_added-old_added if "incoming_describe" in name]
    need(len(incoming)==1,"one whole new incoming-describe alias")
    for missing in ("owned_rankn_adam_counts",incoming[0]):
        damaged=dict(current);del damaged[missing]
        try:C.check_calls(old,damaged)
        except (ValueError,KeyError,AssertionError) as exc:controls.append({"name":"missing_"+missing,"status":"REJECTED","error":str(exc)})
        else:raise ValueError("missing whole function accepted "+missing)
    need(len(controls)==3,"all joint corruption controls")
    for path,want in inputs.items():need(pin(read(path))==want,"whole source input reread "+path)
    need(not any(name=="torch" or name.startswith("torch.") for name in sys.modules),"no Torch import")
    report={"schema":"heptatorch.joint-training3471.source.v1","status":"PASS_COMPLETE_JOINT_TRAINING_SOURCE_ONLY",
        "source":pin(candidate),"functions":3471,"parent":PARENT,"previous_joint":PREVIOUS,"class_index_parent":CE3,
        "whole_candidate_to_joint3466_inverse":True,"whole_candidate_to_class_index3432_inverse":True,
        "whole_previous_joint_producer_reexecuted":True,"both_original_and_corrected_loss_producers_reexecuted":True,
        "complete_rankn_and_I64_implementations_retained":True,"loss_wrappers":sorted(wrappers),"old_loss_added":sorted(old_added),
        "new_loss_added":sorted(new_added),"unrelated_function_changes":sorted(unrelated_changed),"unrelated_additions":sorted(unrelated_added),
        "complete_call_ABI_and_DAG":calls,"all3471_original_SSA_checks":True,"highest_SSA_slot":highest,"original_SSA_ceiling":2047,
        "dense_envelope":{key:dense[key] for key in ("functions","blocks","instructions")},
        "original_joint_source_proof":old_proof,"original_class_index_source_proof":old_ce_proof,"corrected_class_index_source_proof":ce_proof,
        "corrected_loss_corruption_controls":ce_controls,"joint_corruption_controls":controls,"input_files":inputs,"all_inputs_unchanged":True,
        "native_application_executed":False,"native_compilation_executed":False,"fixed_torch_executed":False,
        "numerical_qualification_transferred":False,"full_pytorch_rewrite_complete":False}
    overlay="hia-asm.v1 hepta.hia.program.v8 joint_training3471_overlay\n"+"".join(current[name] for name in current if name in wrappers|new_added)
    return candidate,overlay,report
def main():
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,"invoke Python -I -S -B")
    p=argparse.ArgumentParser(allow_abbrev=False);p.add_argument("--parent",type=Path,required=True);p.add_argument("--repository",type=Path,default=REPOSITORY);p.add_argument("--output",type=Path,required=True);a=p.parse_args()
    source,overlay,proof=compose(a.parent,a.repository);a.output.mkdir(parents=True,exist_ok=False)
    for name,raw in (("aggregate.hepta",source.encode()),("overlay.hepta",overlay.encode()),("source-admission.json",(json.dumps(proof,sort_keys=True,indent=2,allow_nan=False)+"\n").encode())):
        path=a.output/name
        with path.open("xb") as f:f.write(raw)
        need(read(path)==raw,"whole output readback")
    print(json.dumps({k:proof[k] for k in ("status","source","functions","highest_SSA_slot")}),flush=True)
if __name__=="__main__":main()
