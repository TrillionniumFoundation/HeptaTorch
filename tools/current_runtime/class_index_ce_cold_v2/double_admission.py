"""Verify the entire two-function double-matmul increment before native compilation."""
import importlib.util,json,sys
from pathlib import Path

def admit(config,parent,inputs,read,pin,need):
    root=Path(config["double_source_root"]);repository=Path(config["source_repository"])
    source_dir=repository/"tools/current_runtime/rankn_f32_double3395_v1"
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
    source=capture(root/"source/aggregate.hepta")
    need(pin(source)==dict(bytes=11117974,sha256="efe1f0747ae8223b0b98a2b7accd47dbc3d7654c1535300d4c64bbbca0087890"),"exact complete double3395 source")
    proof_raw=capture(root/"source/source-admission.json");proof=json.loads(proof_raw)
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
    completion_raw=capture(config["double_completion_report"])
    completion=json.loads(completion_raw)
    need(Path(config["double_completion_report"])==root/"source-admission.json",
         "actual complete portable double source top")
    need(completion["schema"]=="heptatorch.portable-double3395.complete-source.v1" and
         completion["status"]=="PASS_COMPLETE_CHECKOUT_SOURCE" and
         completion["source"]==pin(source) and completion["parent"]==pin(parent) and
         completion["actual_double_source_admission"]==pin(proof_raw) and
         completion["parent_work"]==str(Path(config["source"]).parent),
         "complete independently produced checkout double source")
    for key in ("source_from_complete_checkout_only","all_original841_inputs_unchanged",
                "all_original825_inputs_unchanged","whole_original_portable_fma_composer_inverse",
                "all_original8_source_controls_reexecuted","all_original4_parent_controls_reexecuted",
                "all3395_function_SSA_checked","complete_call_arities_and_DAG_checked",
                "entire_corrected_tanh_vjp_retained","all_inputs_unchanged"):
        need(completion[key] is True,"complete new portable source predicate "+key)
    for key in ("historical_aggregate_input_paths_used","native_built","native_executed",
                "numerical_qualification_transferred","full_pytorch_rewrite_complete"):
        need(completion[key] is False,"new source-only scope "+key)
    package=repository/"tools/current_runtime/portable_training_f32_double3395_v1"
    source_lock_raw=capture(package/"inputs-lock.json");source_lock=json.loads(source_lock_raw)
    need(pin(source_lock_raw)==config["double_source_lock_pin"]==completion["inputs_lock"] and
         len(source_lock["files"])==config["double_source_inputs"]==completion["source_inputs"],
         "entire frozen portable double source population")
    for name,wanted in source_lock["files"].items():
        relative=Path(name)
        need(not relative.is_absolute() and ".." not in relative.parts and
             pin(capture(repository/relative))==wanted,"whole portable double source input "+name)
    composer=module("portable_double_cold_complete_composer",package/"compose.py")
    need(composer.inputs()[0]==source_lock_raw and
         composer.inverse()==completion["composer_inverse"] and
         composer.double_producer_inverse()==completion["whole_original_double_producer_inverses"],
         "complete portable and three-generation original producer inverses")
    parent_revalidation_raw=capture(root/"parent-admission/report.json")
    parent_revalidation=json.loads(parent_revalidation_raw)
    need(pin(parent_revalidation_raw)==completion["actual_parent_revalidation"] and
         parent_revalidation["status"]=="PASS_COMPLETE_CHECKOUT_FMA_PARENT_REVALIDATED" and
         parent_revalidation["source"]==pin(parent) and parent_revalidation["original_source_inputs"]==841 and
         parent_revalidation["all_original841_and825_inputs_checked"] and
         parent_revalidation["all_six_actual_parent_processes_checked"] and
         parent_revalidation["whole_original_fma_source_and_proof_reproduced"] and
         parent_revalidation["all_original8_source_controls_reexecuted"] and
         parent_revalidation["all_original4_parent_controls_reexecuted"] and
         parent_revalidation["all_inputs_unchanged"] and
         parent_revalidation["parent_producer_reexecuted"] is False,
         "entire actual FMA source and all original source-control revalidation")
    need(parent_revalidation["original_source_corruption_controls"]==
         completion["actual_original_fma_corruption_controls"] and
         len(parent_revalidation["original_source_corruption_controls"])==8 and
         all(row["status"]=="PASS_EXPECTED_REJECTION" for row in parent_revalidation["original_source_corruption_controls"]) and
         parent_revalidation["original_parent_corruption_controls"]==
         completion["actual_parent_corruption_controls"] and
         [row["name"] for row in parent_revalidation["original_parent_corruption_controls"]]==
         ["changed-parent-source","missing-original-phase","false-original-exit","false-original-stdout-EOF"] and
         all(row["status"]=="PASS_EXPECTED_REJECTION" for row in parent_revalidation["original_parent_corruption_controls"]),
         "all eight plus four original real source rejections")
    expected=[
        ("complete-fma-parent-revalidation",package/"parent_admission.py",
         ["--parent-work",str(Path(config["source"]).parent),"--output",str(root/"parent-admission")],2400),
        ("complete-double-admission",source_dir/"compose.py",
         ["--parent",config["source"],"--output",str(root/"source")],600),
    ]
    need([row["phase"] for row in completion["processes"]]==[row[0] for row in expected],
         "both actual complete portable double source phases")
    source_phases={}
    for (label,script,arguments,seconds),record in zip(expected,completion["processes"]):
        logs=root/"processes"/label;request_raw=capture(logs/"request.json");request=json.loads(request_raw)
        terminal_raw=capture(logs/"terminal.json");terminal=json.loads(terminal_raw)
        need(request==dict(argv=[sys.executable,"-I","-S","-B",str(script),*arguments],
                           cwd=str(repository),timeout_seconds=seconds),"exact new source request with original limits")
        need(terminal==record["terminal"] and terminal["started"] and terminal["exit_code"]==0 and
             terminal["stdout_EOF"] and terminal["stderr_EOF"] and terminal["stderr_bytes"]==0 and
             not any(terminal.get(k) for k in ("timed_out","execution_error","forced_cleanup",
                      "cleanup_errors","terminated_process_groups","running_descendants_after_cleanup")),
             "actual complete successful source execution and cleanup")
        for channel in ("stdout","stderr"):
            need(pin(capture(logs/("runner."+channel)))==dict(bytes=terminal[channel+"_bytes"],
                 sha256=terminal[channel+"_sha256"]),"complete actual source stream")
        source_phases[label]=dict(request=pin(request_raw),terminal=pin(terminal_raw))
    need(read(root/"aggregate.hepta")==source,"complete published portable double aggregate")
    for path,wanted in parent_revalidation["inputs"].items():
        need(pin(capture(path))==wanted,"whole parent revalidation input")
    for path,wanted in completion["inputs"].items():
        need(pin(capture(path))==wanted,"whole new complete source input")
    parent_image=capture(config["parent_native"])
    need(pin(parent_image)==config["expected_native"]==dict(bytes=12525568,sha256="c203122e7e0fe2e89b0035336a2f52c228d99f4a8c5a02eb1a6460d7994938f7"),"exact actual parent FMA image retained")
    evidence=dict(source_index=pin(index_raw),source_admission=pin(proof_raw),
                  complete_portable_source=pin(completion_raw),
                  complete_parent_revalidation=pin(parent_revalidation_raw),
                  actual_source_phases=source_phases,
                  whole_original3353_producer_inverse=True,
                  all_three_original_producer_inverses=True,
                  all3393_other_functions_unchanged=True,all21_math_bodies_unchanged=True,
                  fused_tanh_vjp_preserved=True,all3395_SSA_calls_and_DAG_rechecked=True,
                  all_original841_and825_inputs_preserved=True,
                  all_original8_and4_controls_preserved=True,
                  historical_failed_completion_consumed=False,
                  new_source_producer_executed=True,parent_native=pin(parent_image),
                  numerical_qualification_transferred=False)
    return source,proof_raw,evidence
