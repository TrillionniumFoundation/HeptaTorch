return function finalizeSaved6Application(input,core,admission,extra,U){
"use strict";
const id=U.identity,need=(v,m)=>{if(!v)throw Error(m)},clone=x=>JSON.parse(JSON.stringify(x));
const files=clone(admission.files),original=Object.assign({},input.original_files,extra.original_extras);
const old=JSON.parse(original["contract.json"]),gate=extra.gate_files,gns="tools/current_runtime/saved6_prefix_native3445_v1";
const gc=JSON.parse(gate[gns+"/contract.json"]);
const currentNS="tests/rankn_f32_dag22_saved6_native3445_v1";
const currentWF=".github/workflows/hia-saved6-prefix3445-native22.yml";
const eq=(a,b)=>JSON.stringify(a)===JSON.stringify(b);
for(const [name,text]of Object.entries(original)){
 if(name==="contract.json")continue;
 need(old.local_inputs[name]&&eq(id(text),old.local_inputs[name]),"complete immutable original input "+name);
}
for(const name of ["failure.py","historical-contract.json"])files[name]=original[name];
const fullEdits=[...core.ledgers,...admission.ledgers];
function wholeEdit(file,before,after,label){
 need(before&&after&&before!==after&&after.split(before).length<=2,label);
 return {file,label,before,after,count:1,source_offsets:[0],target_offsets:[0],
   before_whole:id(before),after_whole:id(after),global_inverse:true,coordinate_inverse:true};
}
function replay(previous,rows,actual,label){
 let cur=previous;
 for(const row of rows){
  need(eq(id(cur),row.before_whole)&&cur.split(row.before).length-1===row.count,label+":pre");
  const offsets=[];for(let at=cur.indexOf(row.before);at!==-1;at=cur.indexOf(row.before,at+row.before.length))offsets.push(at);
  need(eq(offsets,row.source_offsets),label+":offsets");
  cur=cur.split(row.before).join(row.after);
  need(eq(id(cur),row.after_whole),label+":post");
 }
 need(cur===actual,label+":complete forward");
 let global=cur,position=cur;
 for(const row of [...rows].reverse()){
  need(global.split(row.after).length-1===row.count,label+":inverse population");
  global=global.split(row.after).join(row.before);
  for(const at of [...row.target_offsets].reverse()){
   need(position.slice(at,at+row.after.length)===row.after,label+":inverse coordinate");
   position=position.slice(0,at)+row.before+position.slice(at+row.after.length);
  }
  need(global===position&&eq(id(global),row.before_whole),label+":whole inverse");
 }
 need(global===previous&&position===previous,label+":restored immutable file");
}
files["README.md"]=extra.readme;
const previousFiles={},derivations=[],unchangedFiles=[];
for(const name of Object.keys(old.local_inputs)){
 if(name==="source-provenance.json")continue;
 if(!(name in files)){
  need(extra.external_files.some(r=>r.name===name&&eq({bytes:r.bytes,sha256:r.sha256},old.local_inputs[name])),"only exact external original file "+name);
  unchangedFiles.push({file:name,identity:old.local_inputs[name],external:true});
  continue;
 }
 const before=original[name],after=files[name];
 need(typeof before==="string","complete previous file available "+name);
 if(before===after){unchangedFiles.push({file:name,identity:id(before),external:false});continue;}
 previousFiles[name]=before;
 let rows=fullEdits.filter(row=>row.file===name);
 if(rows.some(row=>typeof row.before!=="string")||rows.length===0){
   rows=[wholeEdit(name,before,after,"complete authored file transaction; original whole file recoverable")];
 }
 replay(before,rows,after,name);
 derivations.push({file:name,original:id(before),current:id(after),edits:rows});
}
function defs(raw){
 const lines=raw.match(/[^\n]*\n|[^\n]+$/g)||[],found=[],stack=[];
 for(let i=0;i<lines.length;i++){
  const m=/^(\s*)(?:async )?(def|class) ([A-Za-z_]\w*)\b/.exec(lines[i]);
  if(!m)continue;
  const indent=m[1].length;
  while(stack.length&&stack[stack.length-1].indent>=indent)stack.pop();
  const name=(stack.length?stack[stack.length-1].name+".":"")+m[3];
  let end=i+1;
  for(;end<lines.length;end++){
   if(/^\s*(?:#.*)?$/.test(lines[end].trimEnd()))continue;
   const prefix=/^\s*/.exec(lines[end])[0].length;
   if(prefix<=indent)break;
  }
  while(end>i+1&&/^\s*(?:#.*)?$/.test(lines[end-1].trimEnd()))end--;
  found.push([name,lines.slice(i,end).join("")]);
  stack.push({name,indent});
 }
 return Object.fromEntries(found);
}
const protectedRows=[],protectedFacts=[];
for(const [name,raw]of Object.entries(original)){
 if(!name.endsWith(".py")||typeof files[name]!=="string"||name==="source_binding.py"||name==="complete-cold-reader.py")continue;
 const a=defs(raw),b=defs(files[name]),names=Object.keys(a).filter(n=>a[n]===b[n]);
 if(names.length){protectedRows.push({file:name,names});protectedFacts.push(...names.map(n=>({file:name,name:n,identity:id(a[n])})));}
}
for(const [file,names]of [
 ["observer.py",["Memory"]],["native.py",["Native.call","Native.owner","Native.observe"]],
 ["replay.py",["Replay.call","Replay.owner","Replay.observe"]],["qualify.py",["tensor_equal"]],
 ["reference.py",["tensor"]],["check.py",["qualified","controls","replay_derivation"]],
 ["run.py",["preparation","environment_inventory"]]]){
 const actual=protectedRows.find(row=>row.file===file)?.names||[];
 for(const name of names)need(actual.includes(name),"required entire original protected definition "+file+":"+name);
}
need(files["archive.py"]===original["archive.py"]&&files["failure.py"]===original["failure.py"],
 "whole original failure/archival sources");
const authored={};
for(const name of ["prefix-policy.py","source_binding.py","source-binding.json","README.md"])authored[name]=id(files[name]);
const fixture=JSON.parse(files["fixtures.json"]),population=fixture.planned_current_population.per_cold;
need(eq(population,{public_commands:2113,public_frames:2135,refusals:287,owner_observations:2709,tensors:453,atomic_refusals:285,prefix_commits:2}),
 "all original cases plus exact new lifecycle plan census");
const provenance={
 schema:"heptatorch.saved6-prefix3445.complete22-source-provenance.v1",
 source:input.new_source,Owner:input.new_Owner,qualification:"HOLD",
 original_application_commit:input.original_commit,
 complete_previous_contract:original["contract.json"],previous_contract_identity:id(original["contract.json"]),
 complete_previous_source_provenance:original["source-provenance.json"],
 complete_previous_files:previousFiles,complete_source_derivations:derivations,
 complete_unchanged_definitions:protectedRows,complete_unchanged_definition_source_facts:protectedFacts,
 complete_unchanged_previous_files:unchangedFiles,complete_authored_file_pins:authored,
 complete_literal_20_unchanged:extra.literal20,
 complete_fixture_policy_derivation:extra.fixture_ledger,
 complete_native_cold_source_derivation:JSON.parse(files["cold-reader-edits.json"]),
 original_cold_reader_edits_preserved:true,
 historical_HIA_execution_transferred:false,
 complete_generator_origins:extra.generator_origins,
 source_only:{Python_executed:false,HIA_executed:false,native_executed:false,Torch_executed:false,qualification:"HOLD"}
};
files["source-provenance.json"]=JSON.stringify(provenance,null,2)+"\n";
const contract=clone(old);
contract.schema="heptatorch.rankn-f32-dag22-saved6-native3445.native-contract.v1";
contract.source=input.new_source;contract.source_functions=3445;contract.required_Owner=input.new_Owner;
contract.dedicated_namespace=currentNS;contract.application_workflow_path=currentWF;
contract.native_gate=Object.assign({},old.native_gate,{
 namespace:gns,publication_commit:extra.gate_publication_commit,
 publication_pending:extra.gate_publication_commit===null,
 baseline_commit:gc.baseline_commit,upstream_commit:gc.upstream_commit,
 contract:id(gate[gns+"/contract.json"]),source:input.new_source,Owner_source:input.new_Owner,
 units:63,cold_builds:2,compiler_linker_children:128,
 source_publication_commit:gc.source_publication_commit,
 whole_source_publication_commit:"4a9fcb8cc027232d33abdfa57575c7aa1523658c",
 complete_gate_source_packet:extra.gate_packet,
 complete_actual_Owner_paths:["admission/saved6-composition/owners.hepta",
 "cold/a/source/units/owners.hepta","cold/a/native/owners.hepta",
 "cold/b/source/units/owners.hepta","cold/b/native/owners.hepta"],
 actual_image_identity_not_prebound:true
});
need(eq(contract.native_gate.original_limits,gc.limits)&&eq(contract.native_gate.source_partition_limits,gc.source_partition_limits)
 &&contract.native_gate.native_tool_timeout_seconds===gc.native_tool_timeout_seconds
 &&contract.native_gate.outer_phase_timeout_seconds===gc.outer_phase_timeout_seconds
 &&contract.native_gate.original_toolchain_phase_timeout_seconds===gc.original_toolchain_phase_timeout_seconds,
 "all original compile link source limits match actual new gate exactly");
contract.planned_population={
 recipes:22,native_processes:44,empty_initializers:44,
 public_commands:4226,public_frames:4270,actual_refusals_if_all_cases_pass:574,
 actual_atomic_rollbacks_if_all_cases_pass:570,Saved6_prefix_commits:4,
 whole_owner_reads:5418,complete_tensor_comparisons:906,
 reference_trajectories:22,reference_supervised_numerical_processes:1,
 per_cold:population,semantic_reference_exceptions:29,original_semantic_negatives:29,
 original_atomic_semantic_negatives:27,selected_saved6_semantic_prefixes:2,
 native_wire_refusals_without_Torch_translation:0,planning_is_not_execution:true
};
contract.producer_inputs=clone(gc.repository_inputs);
for(const[name,pin]of Object.entries(gc.local_inputs))contract.producer_inputs[gns+"/"+name]=pin;
contract.producer_inputs[gns+"/contract.json"]=id(gate[gns+"/contract.json"]);
contract.producer_inputs[gc.workflow_path]=id(gate[gc.workflow_path]);
contract.local_inputs={};
for(const[name,raw]of Object.entries(files))if(name!=="contract.json")contract.local_inputs[name]=id(raw);
for(const row of extra.external_files){
 need(!(row.name in contract.local_inputs),"unique existing external whole file");
 contract.local_inputs[row.name]={bytes:row.bytes,sha256:row.sha256};
}
need(Object.keys(contract.local_inputs).length===Object.keys(old.local_inputs).length+1,
 "entire old27 plus one complete explicit policy module");
contract.source_provenance=id(files["source-provenance.json"]);
contract.actual_success_status="PASS_ACTUAL_DECLARED22_SAVED6_3445_NATIVE_AND_REFERENCE";
contract.bounded_qualification_status="PASS_BOUNDED_DECLARED22_SAVED6_3445_ONLY";
contract.scope=Object.assign({},old.scope,{
 retained_full_rows_byte_identical:false,retained_full_rows_byte_identical_except_named13_and21:true,
 old_all22_original_rows_preserved_in_provenance:true,
 all_existing_actual_failures_preserved:true,retained3438_not_integrated:false,
 complete_retained_freed7_helpers_and_Owner_are_part_of_current_source:true,
 retained_error7_qualification_transferred:false,
 selected_saved6_prefix_case_indices:[13,21],
 remaining20_complete_literal_rows_byte_identical:true,
 all29_original_semantic_negative_events_preserved:true,
 other27_semantic_negative_events_still_atomic:true,
 two_added_stale_held_release_refusals:true,
 original14_fields_unchanged:true,
 independent_c_math_and_every_before_after_leaf_required:true,
 entire_current_Owner_cold_source_and_native_bytes_bound:true
});
contract.current_execution={
 exact_source:input.new_source,required_Owner:input.new_Owner,
 compiler_executed_here:false,Python_source_admission_executed_here:false,
 native_application_executed:false,Torch_executed:false,
 all44_native_processes_and22_reference_trajectories_are_plans:true,
 actual_new_native_image_binding_and_all_application_gates_required:true,qualification:"HOLD",
 historical_fixture_source:old.historical_fixture_source
};
contract.current_source_binding={
 source:input.new_source,required_Owner:input.new_Owner,
 historical_fixture_source:old.historical_fixture_source,
 complete_binding_data:id(files["source-binding.json"]),
 complete_binding_code:id(files["source_binding.py"]),
 complete_previous_source_binding:old.current_source_binding,
 complete_three_additional_stages:["retained_freed7_four_helpers","Int64_exact_argument","Saved6_six_helpers"],
 complete_previous_application_source:old.source,
 whole_current_source_and_all4_published_parts_required:true,
 whole_three_Owner_edits_and_all5_actual_Owner_files_required:true,
 all_original_ABI_bodies_unchanged:true,original69_ABI_bodies_unchanged:69,
 historical_HIA_executed:false,actual_current_image_and_Memory_required:true,
 historical_fixtures_not_relabelled:true,old_runtime_qualification_transferred:false
};
contract.shared_cold_execution={
 same_job_required:true,native_gate_publication:extra.gate_publication_commit,
 complete_fixed_native_gate_contract:id(gate[gns+"/contract.json"]),
 images:["cold/a/native/heptatorch","cold/b/native/heptatorch"],
 private_environment_and_output_unique_per_profile:true,
 original_native_gate_no_application_receipt_reuse:true,
 actual_combined_source:input.new_source,
 current_Owner_source:input.new_Owner,qualification:"HOLD"
};
contract.immediate_previous_atomic22={
 source:old.source,namespace:old.dedicated_namespace,publication:input.original_commit,
 fixture:id(original["fixtures.json"]),contract:id(original["contract.json"]),
 run_id:50419639592,job_id:155566441972,attempt:1,
 conclusion:"failure",actual_native_trajectories:"PASS",actual_Torch_trajectories:"PASS",
 failed_qualification:"original all_leaf_gradients_none predicate for Saved6 cases13 and21",
 original_result_preserved:true,original_fixture_and_comparator_not_modified:true,
 complete_actual_diagnostic:extra.actual_diagnostic,
 actual_new_application_result_inferred:false
};
contract.source_only_author_evidence={
 complete_original_application_sources:true,complete_hosted_whole_source_derivations:true,
 full_fixture_plan_and_source_inputs_only:true,Python_executed:false,HIA_executed:false,
 native_executed:false,Torch_executed:false,qualification:"HOLD"
};
files["contract.json"]=JSON.stringify(contract,null,2)+"\n";
return {
 schema:"heptatorch.saved6-prefix3445.complete22-source-candidate.v1",
 files,external_files:extra.external_files,contract,provenance,
 original_file_pins:Object.fromEntries(Object.entries(original).map(([k,v])=>[k,id(v)])),
 complete_protected_definition_facts:protectedFacts,
 complete_source_derivation_summary:derivations.map(row=>({file:row.file,original:row.original,current:row.current,edits:row.edits.length})),
 complete_scope:{Python_executed:false,HIA_executed:false,native_executed:false,Torch_executed:false,qualification:"HOLD",workflow_not_yet_emitted:true}
};
};