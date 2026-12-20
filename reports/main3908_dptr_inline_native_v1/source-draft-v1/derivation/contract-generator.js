function derive3908DptrNativeContract(input,U){
"use strict";
const id=x=>U.identity(x),clone=x=>JSON.parse(JSON.stringify(x)),same=(a,b)=>JSON.stringify(sort(a))===JSON.stringify(sort(b));
function sort(v){if(Array.isArray(v))return v.map(sort);if(v&&typeof v==="object")return Object.fromEntries(Object.keys(v).sort().map(k=>[k,sort(v[k])]));return v;}
const dump=x=>JSON.stringify(sort(x),null,2)+"\n",need=(v,m)=>{if(!v)throw Error(m);};
const parent=JSON.parse(input.complete_parent_contract),c=clone(parent),ns=input.namespaces,source=input.source;
need(dump(parent)===input.complete_parent_contract,"complete original sorted native contract");
need(Object.keys(input.source_rows).length===87&&Object.keys(input.complete_core_files).length===16,"whole fixed source/core input populations");
const q={schema:"heptatorch.main3908.dptr-inline.fixed-complete-actual-source-preflight-qualification.v1",
 status:"HOLD_COMPLETE_ACTUAL_MAIN3908_DPTR_INLINE_SOURCE_REPORTS_REQUIRED",
 source,source_publication:input.source_publication,publication:null,
 Owner_source:parent.Owner_source,RNG_source:parent.RNG_source,
 actual_CPython_source_report_qualification:false,complete_reports_independently_received:false,
 actual_ELF_relocation_rows_received:false,actual_archive_ZIP_received:false,actual_performance_compared:false,actual_stack_checked:false,
 old_image_qualification_transferred:false,current_native_image:null,
 complete_evidence:[],complete_original_reports:[],complete_artifact_metadata:[],
 run_id:null,workflow_id:null,job_id:null,head_sha:null,attempt:null,
 workflow_path:".github/workflows/hia-main3908-dptr-inline-source-preflight.yml",
 current_scope:"No original3908 source or image receipt activates this distinct inline source. Complete new original source reports and their actual terminal metadata are required."};
c.schema="heptatorch.main3908.dptr-inline.complete-native-build-contract.v1";
c.namespace=ns.native;c.workflow_path=ns.workflow;c.candidate=source;
c.composition_parent=input.parent;c.historical3884_source=parent.composition_parent;
c.source_namespace=ns.source;c.source_publication_commit=input.source_publication;
c.source_preparation_publication_commit=input.source_publication;
c.source_parent_publication_commit=input.parent_publication;
c.source_preflight_actual_receipt=q;c.native_execution_enabled=false;
c.source_preflight_manifest_path=ns.preflight+"/input-pins.json";
c.source_preflight_original_verifier_path=ns.preflight+"/verify.py";
c.source_composer_path=ns.source+"/compose.py";c.source_preparer_path=ns.source+"/prepare.py";
c.source_preparation_lock_path=ns.source+"/source-lock.json";c.core_composition_lock_path=ns.source+"/model.json";
delete c.composition_report_path;
c.source_index_path=ns.source+"/source-index.json";c.source_plan_path=ns.source+"/complete-plan.json";
c.facts_path=ns.source+"/facts.json";c.partitioner_path=ns.source+"/partition.py";
c.affinity_builder_path=ns.source+"/build_portable.py";
c.owners_path=ns.source+"/units/owners.hepta";c.rng_path=ns.source+"/units/rng03.hepta";
c.basis_checker_paths=Object.fromEntries(Object.entries(parent.basis_checker_paths).map(([k,p])=>[k,ns.source+p.slice(parent.source_namespace.length)]));
c.current_facts_raw=input.source_manifest.current_facts_raw;
c.current_facts_canonical=input.source_manifest.current_facts_canonical;
c.source_parts=input.source_index.source_parts.map(row=>({...row,path:ns.source+"/"+row.path}));
c.partition_name="main3908-dptr-inline-v1";c.import_declarations=6070;
c.source_call_prediction=clone(input.source_index.source_call_prediction);
c.original_global_source_prediction={accepted:true,external_calls:31671,predicate:"external_calls < 32768",threshold:32768};
c.parent_original_global_source_prediction=clone(parent.original_global_source_prediction);
c.historical3884_original_global_source_prediction=clone(parent.parent_original_global_source_prediction);
c.capacity_boundary={external_calls:31671,future_extension_capacity_qualified:false,
 maximum_additional_external_calls_before_rejection:1096,objects_limit:64,objects_used:64,strict_rejection_threshold:32768};
c.existing_forwarder_cost=clone(parent.forwarder_cost);delete c.forwarder_cost;
c.dptr_inline_cost={complete_original_function_bytes:475,exact_original_operations_per_site:11,
 inline_sites:1061,edited_functions:642,unchanged_functions:3266,
 original_blocks:42392,current_blocks:42392,original_instructions:178732,current_instructions:189342,
 all_source_calls_before:43583,all_source_calls_after:43583,extra_source_calls:0,
 actual_relocated_calls_before: null, actual_relocated_calls_after:null,
 predicted_external_calls_before:32732,predicted_external_calls_after:31671,
 original_replaced_path:"caller -> dptr -> getw",
 current_replaced_path:"caller inline eleven operations -> existing local getw forwarder -> getw",
 existing_forwarders_unchanged:24,SSA_live_ranges_changed:true,
 actual_stack_path_bytes:null,actual_machine_frames:null,same_workload_performance:null,speedup_claim:false};
c.source_metrics=clone(input.source_manifest.source_metrics);
c.qualification="HOLD_COMPLETE_NEW_SOURCE_REPORTS_THEN_NATIVE_ELF_STACK_AND_ORIGINAL48X2";
c.scope="Independent dptr-inline source, fresh compiler and streamed linker, full actual ELF/stack and all original48-per-image behavior. Parent3908 source/currentCLI and historical3884 refusal are preserved. No historical source or image qualification transfers.";
c.native_gate_scope="ACTUAL_NATIVE_CONSTRUCTION_ELF_RELOCATIONS_ORIGINAL_MACHINE_STACK_AND_SEPARATE_ORIGINAL48X2";
c.step_word_application_entry={...parent.step_word_application_entry,namespace:ns.app,execution:"only after complete new source receipt and same-workspace seven-stage native/ELF/stack admission"};
c.repository_inputs=clone(parent.repository_inputs);
for(const p of Object.keys(c.repository_inputs))if(p.startsWith("reports/main3884_call_forwarders_source_v1/actual-50535865227-v1/"))delete c.repository_inputs[p];
for(const [p,pin]of Object.entries(input.source_manifest.inputs)){
 if(c.repository_inputs[p]&&!same(c.repository_inputs[p],pin))throw Error("repository pin collision "+p);
 c.repository_inputs[p]=clone(pin);
}
for(const [name,row]of Object.entries(input.source_rows)){
 const p=ns.source+"/"+name,want={bytes:row.bytes,sha256:row.sha256};
 need(same(c.repository_inputs[p],want),"all87 native source dependency pins "+name);
}
c.repository_inputs[c.source_preflight_manifest_path]=input.source_manifest_pin;
c.repository_inputs[c.source_preflight_original_verifier_path]=input.corrected_verifier_pin;
const files={...input.complete_core_files,"README.md":input.complete_readme,"source-qualification.json":dump(q)};
c.local_inputs=Object.fromEntries(Object.keys(files).sort().map(n=>[n,id(files[n])]));
need(Object.keys(c.local_inputs).length===18,"all18 complete native local files");
for(const field of ["base_inputs","limits","source_partition_limits","source_packing_limits","compiler","linker",
 "recorded_builder","Owner_source","RNG_source","qualified_streamed_linker","exact_external_interfaces",
 "complete_forwarder_names","expected_application_compiler_linker_children","current_fresh_linker_native_children",
 "outer_phase_timeout_seconds","native_tool_timeout_seconds","original_toolchain_phase_timeout_seconds","job_timeout_minutes"]){
 need(same(c[field],parent[field]),"entire unchanged native boundary "+field);
}
const raw=dump(c);files["contract.json"]=raw;
const keys=[...new Set([...Object.keys(parent),...Object.keys(c)])].sort();
const changes=keys.filter(k=>!same(parent[k]??null,c[k]??null)||Object.hasOwn(parent,k)!==Object.hasOwn(c,k))
.map(key=>({key,before_present:Object.hasOwn(parent,key),after_present:Object.hasOwn(c,key),
 before:parent[key]??null,after:c[key]??null}));
const restored=clone(c);
for(const row of [...changes].reverse()){if(row.before_present)restored[row.key]=row.before;else delete restored[row.key];}
need(dump(restored)===input.complete_parent_contract,"every complete original native contract byte restored");
return {schema:"heptatorch.main3908.dptr-inline.native-contract-derivation.v1",
 complete_files:files,complete_parent_contract:input.complete_parent_contract,complete_current_contract:raw,
 parent:id(input.complete_parent_contract),current:id(raw),changes,complete_parent_inverse:true,
 complete_source_manifest_input:input.source_manifest_pin,
 complete_corrected_verifier:input.corrected_verifier_pin,
 original_limits_preserved:true,actual_Python_executed:false,actual_native_executed:false,
 qualification:"HOLD_COMPLETE_NEW_SOURCE_REPORTS_THEN_ACTUAL_NATIVE"};
}