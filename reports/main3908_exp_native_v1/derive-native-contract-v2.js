function deriveExpNativeContract(input,U){
"use strict";
const clone=x=>JSON.parse(JSON.stringify(x)),pin=s=>U.identity(s),encode=x=>JSON.stringify(x,null,2)+"\n";
const old=JSON.parse(input.complete_original_contract),c=clone(old);
const sourceNS="tools/current_runtime/main3908_exp_source_v1",nativeNS="tools/current_runtime/main3908_exp_native_v1",preflightNS="tools/current_runtime/main3908_exp_preflight_v1";
const source={bytes:12837451,sha256:"71a61e77af2afcd6bfc3f229b9636fbd73a6ef876e4a92e5f0b6c861d01cc26b"};
const model=JSON.parse(input.complete_model),plan=JSON.parse(input.complete_plan),index=JSON.parse(input.complete_source_index);
if(JSON.stringify(model.candidate_source)!==JSON.stringify(source)||plan.predicted_external_call_sites!==32729)throw Error("fixed full model/plan");
const q={schema:"heptatorch.main3908.exp.fixed-complete-actual-source-preflight-qualification.v1",
status:"HOLD_MISSING_COMPLETE_ACTUAL_EXP_SOURCE_REPORTS",publication:null,source_publication:null,source,
Owner_source:old.Owner_source,RNG_source:old.RNG_source,actual_CPython_source_report_qualification:false,
complete_reports_independently_received:false,old_image_qualification_transferred:false,current_native_image:null,
run_id:null,workflow_id:null,job_id:null,head_sha:null,attempt:null,
workflow_path:".github/workflows/hia-main3908-exp-source-preflight.yml",job_name:null,
original_required_job_steps:[],complete_artifact_metadata:[],complete_original_reports:[],complete_evidence:[],
complete_original_job_log:null,complete_transport_receipt:null,complete_semantic_receipt:null,
exact_transport_status:null,exact_semantic_status:null,original_counts:null,original_missing_reports:null,
original_export_EOF:null,complete_official_context:null};
const qraw=encode(q),files={...input.complete_core_files};
files["source-qualification.json"]=qraw;files["README.md"]=input.complete_new_README;
files["check_source.py"]=input.complete_source_checker;
const newRepo={};
for(const[path,p]of Object.entries(old.repository_inputs)){
 if(path.startsWith("tools/current_runtime/main3908_dptr_inline_source_v1/")||
    path.startsWith("tools/current_runtime/main3908_dptr_inline_preflight_v1/")||
    path.startsWith("reports/main3908_dptr_inline_source_v1/"))continue;
 newRepo[path]=p;
}
for(const row of input.complete_SOURCE_production_roster){
 if(!row.path.startsWith(sourceNS+"/")&&!row.path.startsWith(preflightNS+"/"))continue;
 const p={bytes:row.bytes,sha256:row.sha256};
 if(newRepo[row.path]&&JSON.stringify(newRepo[row.path])!==JSON.stringify(p))throw Error("source collision");
 newRepo[row.path]=p;
}
const manifest=JSON.parse(input.complete_preflight_manifest);
if(Object.keys(manifest.inputs).length!==307||Object.entries(manifest.inputs).some(([p,v])=>JSON.stringify(newRepo[p])!==JSON.stringify(v)))throw Error("all307 original SOURCE inputs");
c.schema="heptatorch.main3908.exp.complete-native-build-contract.v1";
c.namespace=nativeNS;c.workflow_path=".github/workflows/hia-main3908-exp-native.yml";
c.scope="Independent repaired-expf source, fresh compiler and streamed linker, complete actual ELF/stack, unchanged original48-per-image behavior and separately required all17 affected expf callsites. No source or image qualification is inherited.";
c.candidate=source;c.native_execution_enabled=false;c.source_preflight_actual_receipt=q;
c.source_publication_commit=null;c.source_preparation_publication_commit=null;
c.source_namespace=sourceNS;c.source_preflight_manifest_path=preflightNS+"/input-pins.json";
c.source_preflight_original_verifier_path=preflightNS+"/verify.py";
for(const[k,leaf]of Object.entries({affinity_builder_path:"build_portable.py",core_composition_lock_path:"model.json",
facts_path:"facts.json",owners_path:"units/owners.hepta",partitioner_path:"partition.py",rng_path:"units/rng03.hepta",
source_composer_path:"compose.py",source_index_path:"source-index.json",source_plan_path:"complete-plan.json",
source_preparation_lock_path:"source-lock.json",source_preparer_path:"prepare.py"}))c[k]=sourceNS+"/"+leaf;
for(const[k,v]of Object.entries(c.basis_checker_paths))c.basis_checker_paths[k]=sourceNS+"/"+v.split("/").slice(-2).join("/");
c.current_facts_raw=c.current_facts_canonical=newRepo[c.facts_path];
c.partition_name=plan.profile;c.partition_prefix=plan.prefix;c.import_declarations=6085;
c.source_metrics={all_calls:43561,blocks:42390,complete_core_bodies_matched:3908,external_calls:32729,
functions:3908,global_exports:3919,instructions:178691,scoped_definitions:3936,units_planned:64};
c.source_call_prediction=clone(plan.source_call_prediction);
c.original_global_source_prediction={accepted:true,external_calls:32729,predicate:"external_calls < 32768",threshold:32768};
c.capacity_boundary={external_calls:32729,future_extension_capacity_qualified:false,
maximum_additional_external_calls_before_rejection:38,objects_limit:64,objects_used:64,strict_rejection_threshold:32768};
delete c.dptr_inline_cost;
c.expf_repair_cost={changed_original_functions:1,unchanged_original_functions:3907,all_original_ABIs:3908,
original_guard_prefix_bytes:870,original_blocks:42392,current_blocks:42390,original_instructions:178732,
current_instructions:178691,all_source_calls_before:43583,all_source_calls_after:43561,
predicted_external_calls_before:32732,predicted_external_calls_after:32729,
complete_body_relocations:19,changed_units:6,unchanged_units:58,original_DFS_order_adjustments:3,
whole_binary32_domain_proved:false,numerical_evidence:"BOUNDED_NON_NATIVE_SOURCE_ONLY",
actual_machine_frames:null,actual_stack_path_bytes:null,actual_relocated_calls:null,
all_affected_caller_native_regressions:null,same_workload_performance:null,speedup_claim:false};
c.complete_existing_exp_caller_bindings=clone(model.complete_original_exp_callers);
c.affected_exp_callsite_regression={required_complete_callers:16,required_source_call_sites:17,
complete_callers:clone(model.complete_original_exp_callers),source_mapping:input.complete_callsite_mapping_pin,
actual_regression_receipts:null,all_source_callsites_exercised:false,qualification:"HOLD",
coverage_gaps:["wire14 op9 scalar dedicated path","both sigmoidf sign branches require explicit cases",
"nograd_softmax scalar op21 is not public140 op20","nonspatial legacy op21 is not spatial axis1"]};
c.source_parts=index.source_parts.map(row=>({...row,path:sourceNS+"/"+row.path,kind:"aggregate-source"}));
c.repository_inputs=Object.fromEntries(Object.entries(newRepo).sort(([a],[b])=>a.localeCompare(b)));
c.local_inputs=Object.fromEntries(Object.entries(files).sort(([a],[b])=>a.localeCompare(b)).map(([n,s])=>[n,pin(s)]));
c.step_word_application_entry={...c.step_word_application_entry,namespace:"tests/main3908_exp_public48_v1"};
c.step_word_application_entry_pending=true;c.wide_application_entry_pending=true;
c.source_gate_template={publication:input.original_template_commit,namespace:old.namespace,
complete_contract:pin(input.complete_original_contract),qualification_transferred:false};
c.qualification="HOLD_COMPLETE_NEW_SOURCE_RECEIPT_NATIVE_ELF_STACK_ORIGINAL48X2_AND17CALLS";
if(Object.keys(c.local_inputs).length!==19||Object.keys(c.repository_inputs).length!==353)throw Error("fixed local/repository population");
for(const k of ["limits","source_partition_limits","source_packing_limits","base_inputs","qualified_streamed_linker",
"compiler","linker","recorded_builder","Owner_source","RNG_source","complete_forwarder_names",
"expected_application_compiler_linker_children","current_fresh_linker_native_children","outer_phase_timeout_seconds",
"native_tool_timeout_seconds","original_toolchain_phase_timeout_seconds","source_parent_publication_commit",
"parent_original_global_source_prediction","historical3884_original_global_source_prediction"]){
 if(JSON.stringify(c[k])!==JSON.stringify(old[k]))throw Error("unchanged complete gate "+k);
}
const before=clone(old),after=clone(c),changes=[];
for(const k of [...new Set([...Object.keys(before),...Object.keys(after)])].sort()){
 if(JSON.stringify(before[k])!==JSON.stringify(after[k]))changes.push({key:k,before_present:k in before,after_present:k in after,before:k in before?before[k]:null,after:k in after?after[k]:null});
}
const restored=clone(after);for(const r of [...changes].reverse())if(r.before_present)restored[r.key]=r.before;else delete restored[r.key];
const ordered=x=>Array.isArray(x)?x.map(ordered):x!==null&&typeof x==="object"?Object.fromEntries(Object.keys(x).sort().map(k=>[k,ordered(x[k])])):x;
const canonical=x=>JSON.stringify(ordered(x));
if(canonical(restored)!==canonical(before))throw Error("whole top-level metadata inverse");
return {schema:"heptatorch.main3908.exp.native-contract-construction.v1",status:"PASS_COMPLETE_DISABLED_NATIVE_CONTRACT_SOURCE_ONLY",
files:{...files,"contract.json":encode(c)},contract:c,complete_before:input.complete_original_contract,
complete_after:encode(c),changes,complete_inverse:before,original_toolchain_native_gates_unchanged:true,
actual_source_qualification:null,actual_native_image:null,compiler_executed:false,linker_executed:false,native_executed:false,Torch_executed:false};
}