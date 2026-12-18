"""Verify the entire two-function double-matmul increment before native compilation."""
import importlib.util,json,sys
from pathlib import Path

def admit(config,parent,inputs,read,pin,need):
    root=Path(config["double_source_root"]);source_dir=root/"source"
    def capture(path):
        path=Path(path);raw=read(path);wanted=pin(raw)
        need(inputs.setdefault(str(path),wanted)==wanted,"unchanged entire double input")
        return raw
    def module(name,path):
        spec=importlib.util.spec_from_file_location(name,path);value=importlib.util.module_from_spec(spec)
        sys.modules[name]=value;spec.loader.exec_module(value);return value
    index_raw=capture(source_dir/"source-index.json")
    need(pin(index_raw)==dict(bytes=2767,sha256="4542c92c4d91a533fcc7916a6d9f0ce81c7065f6633de0a174a62f0754df4abf"),"entire frozen double20 source index")
    index=json.loads(index_raw)
    need(len(index["files"])==19 and {p.name for p in source_dir.iterdir()}==set(index["files"])|{"source-index.json"},"complete double20 census")
    for name,wanted in index["files"].items():
        need(Path(name).name==name and pin(capture(source_dir/name))==wanted,"whole double source file "+name)
    inverse=json.loads(capture(source_dir/"retarget3395-inverse.json"))
    recovered=capture(source_dir/"compose.py").decode()
    need(pin(recovered.encode())==inverse["current"] and len(inverse["edits"])==3,"entire current double producer")
    for edit in reversed(inverse["edits"]):
        need(recovered.count(edit["after"])==edit["count"],"whole producer inverse count")
        recovered=recovered.replace(edit["after"],edit["before"])
    need(recovered.encode()==capture(source_dir/"basis3353-compose.py") and pin(recovered.encode())==inverse["original"],"entire original3353 producer restored")
    source=capture(root/"composed/aggregate.hepta")
    need(pin(source)==dict(bytes=11117974,sha256="efe1f0747ae8223b0b98a2b7accd47dbc3d7654c1535300d4c64bbbca0087890"),"exact complete double3395 source")
    proof_raw=capture(root/"composed/source-admission.json");proof=json.loads(proof_raw)
    need(pin(proof_raw)==dict(bytes=5187,sha256="f3e12254d5655cf3947a1d00c757c49bfe478e4697c7c315aa5c8b5ec551c178"),"whole actual double source admission")
    need(proof["status"]=="PASS_COMPLETE_SOURCE_INVERSE" and proof["functions"]==3395 and proof["source"]==pin(source) and proof["parent"]==pin(parent),"actual complete double parent and source")
    C=module("double_cold_call_reader",source_dir/"basis-call-checker.py")
    S=module("double_cold_ssa_reader",source_dir/"basis-source-checker.py")
    K=module("double_cold_slot_reader",source_dir/"basis-ssa-slot-checker.py")
    old=C.functions(parent.decode());new=C.functions(source.decode())
    need(len(old)==len(new)==3395 and set(old)==set(new),"entire3395 function census")
    changes=json.loads(capture(source_dir/"whole-changes.json"))
    need(list(changes)==["ranknf64double_inner","ranknf64double_inner_node"],"exact two dtype admissions")
    recovered=source.decode()
    for name in reversed(list(changes)):
        change=changes[name];edit=change["edit"]
        need(old[name]==change["original"] and new[name]==change["replacement"],"complete original and replacement body")
        need(pin(old[name].encode())==change["original_identity"] and pin(new[name].encode())==change["replacement_identity"],"whole body identities")
        need(old[name].count(edit["before"])==edit["count"]==1 and old[name].replace(edit["before"],edit["after"],1)==new[name],"only the original dtype predicate changes")
        need(recovered.count(new[name])==1,"one whole emitted inverse body")
        recovered=recovered.replace(new[name],old[name],1)
    need(recovered.encode()==parent and all(new[n]==old[n] for n in set(old)-set(changes)),"entire parent inverse and all3393 other bodies")
    closure=json.loads(capture(source_dir/"unchanged-math-path.json"))
    need(len(closure)==21 and all(old[n]==new[n]==body for n,body in closure.items()),"all21 typed math allocator layout bodies")
    need(old["ranknf32nonleafmath_vjp_word"]==new["ranknf32nonleafmath_vjp_word"] and pin(new["ranknf32nonleafmath_vjp_word"].encode())==dict(bytes=1189,sha256="ff8469a57769514e4bcc1d62af3060d6769320e32cb73fac3dea6477a103fb77"),"entire actual fused tanh VJP preserved")
    for name,body in new.items():
        S.check_function(name,body.encode());need(K.highest_slot(body.encode())<=2047,"original SSA slot limit")
    C.check_calls(old,new)
    for name in ("complete_parent_inverse","all3395_function_SSA_checked","whole_call_arities_and_DAG_checked","original_dtype4_admission_preserved","dtype0_now_admitted","all_other_dtype_geometry_Saved_lifetime_incoming_census_conditions_preserved","all3393_other_function_bodies_unchanged","all_inputs_unchanged"):
        need(proof[name] is True,"complete source predicate "+name)
    logs=root/"source-process";request=json.loads(capture(logs/"request.json"));terminal_raw=capture(logs/"terminal.json");terminal=json.loads(terminal_raw)
    need(pin(terminal_raw)==dict(bytes=1106,sha256="8bc27f72932f0b90754157c42f319b38fc08b52ecd37175a8bfec0a9963d2080"),"entire actual original source terminal")
    need(request==dict(argv=[sys.executable,"-I","-S","-B",str(source_dir/"compose.py"),"--parent",config["source"],"--output",str(root/"composed")],cwd=str(root),timeout_seconds=600),"exact original source request")
    need(terminal["started"] and terminal["exit_code"]==0 and terminal["stdout_EOF"] and terminal["stderr_EOF"] and terminal["stderr_bytes"]==0 and not any(terminal.get(k) for k in ("timed_out","execution_error","forced_cleanup","cleanup_errors","terminated_process_groups","running_descendants_after_cleanup")),"actual source completion and cleanup")
    for channel in ("stdout","stderr"):
        need(pin(capture(logs/("runner."+channel)))==dict(bytes=terminal[channel+"_bytes"],sha256=terminal[channel+"_sha256"]),"complete source stream")
    completion_raw=capture(config["double_completion_report"]);completion=json.loads(completion_raw)
    need(completion["status"]=="PASS_COMPLETE_SOURCE_GATE_ONLY" and completion["source"]==pin(source) and completion["source_admission"]==pin(proof_raw) and completion["original_outer_failure_preserved"] and completion["source_producer_reexecuted"] is False and completion["entire_corrected_tanh_vjp_retained"] and completion["all_inputs_unchanged"],"complete successful custody completion without producer replay")
    for path,wanted in completion["inputs"].items():need(pin(capture(path))==wanted,"whole source-completion input")
    parent_image=capture(config["parent_native"])
    need(pin(parent_image)==config["expected_native"]==dict(bytes=12525568,sha256="c203122e7e0fe2e89b0035336a2f52c228d99f4a8c5a02eb1a6460d7994938f7"),"exact actual parent FMA image retained")
    evidence=dict(source_index=pin(index_raw),source_admission=pin(proof_raw),completion=pin(completion_raw),actual_source_terminal=pin(terminal_raw),whole_original3353_producer_inverse=True,all3393_other_functions_unchanged=True,all21_math_bodies_unchanged=True,fused_tanh_vjp_preserved=True,all3395_SSA_calls_and_DAG_rechecked=True,original_outer_failure_preserved=True,source_reexecuted=False,parent_native=pin(parent_image),numerical_qualification_transferred=False)
    return source,proof_raw,evidence
