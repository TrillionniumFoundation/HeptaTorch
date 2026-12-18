function reviewThirdLayerCurrentSource(inputs, identity) {
"use strict";
const checks=[],need=(ok,label,evidence={})=>{if(!ok)throw Error("third-layer provenance: "+label);checks.push({label,...evidence});};
const eq=(a,b)=>JSON.stringify(a)===JSON.stringify(b),ev=s=>new Function("return ("+s+");")();
const idcheck=(raw,want,label)=>need(eq(identity(raw),want),label,{actual:identity(raw)});
const old=inputs.original17,dag=inputs.dag3424,composition=inputs.current3434;
const oldFiles=Object.fromEntries(old.complete_files.map(row=>[row.path,row.content]));
for(const row of old.complete_files)idcheck(row.content,{bytes:row.bytes,sha256:row.sha256},"complete original17 production/source file: "+row.path);
const prefix="tests/rankn_double_matmul17_native3394_v1/";
const originalFixtures=JSON.parse(oldFiles[prefix+"fixtures.json"]);
need(originalFixtures.cases.length===17,"all seventeen original case records remain present");
const oldCase=originalFixtures.cases[15],failure=inputs.sourceFailure,metadata=inputs.nativeMetadata;
need(eq(oldCase.recipe,failure.case)&&eq(oldCase.recipe,inputs.positiveFixture.complete_original_case15),
     "exact original case15 recipe across native declaration, actual source failure and separate positive derivation");
need(oldCase.recipe.forward_refusal.name==="third"&&oldCase.recipe.forward_refusal.error===7
     &&oldCase.recipe.backward_not_reached_after_forward_refusal===true,
     "the original historical refusal7 fixture is preserved, including unreachable backward");
need(eq(old.source,dag.complete_whole_composition_report.parent)&&eq(failure.source,old.source)
     &&failure.failed_stage==="forward:third"&&failure.status==="FAIL_COMPLETE_FINITE_CURRENT3394_NONRETAINING_PUBLIC_SOURCE_MODEL",
     "actual source failure belongs to exact old3394, not current3434");
const expectedOldSource={bytes:11128797,sha256:"01890199ff35fad722a10f2a169d237a528557966e244493c21b39d7d9d2c103"};
need(eq(old.source,expectedOldSource),"whole original3394 identity");
need(metadata.run_id===50291728808&&metadata.job_id===155123282862
     &&metadata.run_head==="116cd58bf11ff56512368cf1eb927b4e76f5fb91"
     &&metadata.scope.full_final_log_received===true
     &&metadata.scope.application_inner_reports_received===false,
     "actual native failure has complete outer metadata/log but no received inner trajectory");
for(const row of metadata.complete_fresh_critical_sources){
 need(oldFiles[row.path]===row.content,"whole actual old producer source equals frozen original17: "+row.path);
 idcheck(row.content,{bytes:row.bytes,sha256:row.sha256},"actual producer whole identity: "+row.path);
}
need(eq(metadata.all30_frozen_source_identities,old.complete_files.map(row=>({path:row.path,bytes:row.bytes,sha256:row.sha256}))),
     "all thirty original source identities bound to old failure metadata");
need(metadata.exact_original_failure_lines.length===1
     &&metadata.exact_original_failure_lines[0].endsWith("AssertionError: ('forward:third', 'actual transaction status', 9, 7)")
     &&inputs.nativeLog.split("\n").includes(metadata.exact_original_failure_lines[0]),
     "whole native log contains the exact observed9/expected7 original assertion");
const nativeAssertion={complete_line:metadata.exact_original_failure_lines[0],
 line:inputs.nativeLog.split("\n").indexOf(metadata.exact_original_failure_lines[0])+1,
 inner_native_request_or_Owner_received:false,precise_native_branch_not_inferred:true};
need(metadata.complete_official_application_artifact.id===17234665546
     &&metadata.complete_official_application_artifact.digest==="sha256:46fdbb2fa811ed04c0efa85798f0b6a6b6395ec72f0326baaa679ccdc55ff807",
     "whole archived application remains the immutable unresolved inner evidence");
const hex=s=>{need(typeof s==="string"&&/^(?:[0-9a-f]{2})*$/.test(s),"complete lowercase byte string");return Uint8Array.from(s.match(/../g)||[],x=>parseInt(x,16));};
const u64=(a,o)=>{need(Number.isSafeInteger(o)&&o>=0&&o+8<=a.length,"complete u64 within received bytes");let v=0n;for(let i=7;i>=0;i--)v=(v<<8n)|BigInt(a[o+i]);return v;};
const history=failure.public_source_histories;
need(history.length===25&&failure.complete_original_entry_attempts.length===26,
     "complete original source failure prefix has25public/26entry, not a complete positive case");
const final=history.at(-1),request=hex(final.request_hex),response=hex(final.response_hex);
idcheck(request,final.request,"complete actual source third request identity");
idcheck(response,final.response,"complete actual source third public response identity");
need(final.label==="forward:third"&&final.status==="9"&&request.length===96&&response.length===32
     &&u64(request,8)===1n&&u64(request,16)===96n&&u64(request,24)===0n&&u64(request,32)===32n
     &&u64(response,24)===9n,"complete normal one-command third public32 and observed failure9");
need(eq(final.before,final.after)&&eq(final.before,failure.actual_committed),
     "third source failure retains the complete committed Owner identity");
need(final.attempts.length===1&&final.attempts[0].discarded_trial===true
     &&final.attempts[0].entry_status==="9"&&final.attempts[0].entry_returned==="64",
     "the actual source failed trial was discarded without fabricated retry");
const initial=hex(failure.complete_original_initial_state_hex);
idcheck(initial,failure.original_initial,"complete original64/131072 initial Owner");
const decode=record=>{
 const delta=record.complete_delta_from_initial;
 need(eq(delta.base,identity(initial))&&eq(delta.result,record.identity)
      &&delta.result_length===record.identity.bytes&&delta.full_bytes_compared===delta.result_length
      &&delta.base_normalization==="truncate or extend with zero bytes to result_length before applying every recorded difference",
      "exact original complete-state delta contract");
 const out=new Uint8Array(delta.result_length);out.set(initial.subarray(0,out.length));
 let end=0;
 for(const row of delta.complete_byte_differences){
  const a=hex(row.before_hex),b=hex(row.after_hex);
  need(Number.isSafeInteger(row.offset)&&row.offset>=end&&a.length===b.length&&b.length>0
       &&row.offset+b.length<=out.length,"ordered nonoverlapping complete original delta");
  for(let i=0;i<a.length;i++)need(out[row.offset+i]===a[i]&&a[i]!==b[i],"every recorded original byte before/after");
  out.set(b,row.offset);end=row.offset+b.length;
 }
 idcheck(out,record.identity,"complete reconstructed existing source Owner");
 return out;
};
const committed=decode(failure.complete_states[failure.actual_committed.sha256]);
const trial=decode(failure.complete_states[failure.last_trial.sha256]);
const actualByteDifferences=[];
for(let i=0;i<committed.length;i++)if(committed[i]!==trial[i])actualByteDifferences.push({offset:i,before:committed[i],after:trial[i]});
need(eq(actualByteDifferences,[{offset:0,before:0,after:9},{offset:88,before:0,after:7},{offset:97,before:0,after:32}]),
     "entire existing source failed trial differs only at the three original error/snapshot bytes");
const m=failure.complete_tensor_observations.find(x=>x.label==="forward-result:m").tensor;
const y=failure.complete_tensor_observations.find(x=>x.label==="forward-result:y").tensor;
need(u64(request,40)===BigInt(y.handle)&&u64(request,48)===BigInt(history.find(x=>x.label==="create:c").value),
     "third original request uses exact already returned y and c generation handles");
const descriptor=t=>Array.from({length:84},(_,i)=>u64(committed,t.descriptor_offset+8*i).toString());
const ym=descriptor(y),mm=descriptor(m);
need(eq(ym,y.complete_descriptor_words),"all84 y descriptor words equal the complete pre-third Owner");
need(ym[0]==="5"&&ym[4]==="1"&&ym[5]==="25"&&ym[6]===m.node&&ym[72]==="0"
     &&mm[0]==="5"&&mm[4]==="1"&&mm[5]==="25"&&mm[72]==="0",
     "actual ordinary F32 rank5 third input y has required nonleaf parent m, both op25");
const plan=JSON.parse(inputs.producer.complete_files["tools/current_runtime/legacy_f32_leaf202_affinity3434_v1/complete-plan.json"]);
need(eq(plan.source,composition.candidate)&&plan.complete_function_count===3434,
     "current selected source units bind exact3434 source plan");
const bodies={},unitRows=[];
for(const unit of inputs.units){
 const expected=plan.unit_roster.find(x=>x.name===unit.name);
 need(!!expected,"selected immutable current unit exists in full plan");
 idcheck(unit.content,expected.source,"complete emitted current source unit "+unit.name);
 const rows=[...unit.content.matchAll(/^fn ([A-Za-z_]\w*)\([^\n]* entry\([^)]+\)\n[^]*?\nend\n/gm)];
 need(eq(rows.map(x=>x[1]),expected.complete_defined_function_order)&&rows.length===expected.functions,
      "all actual definitions in exact unit order, imports excluded: "+unit.name);
 for(const row of rows){need(!(row[1] in bodies),"unique selected actual definition "+row[1]);bodies[row[1]]=row[0];}
 unitRows.push({name:unit.name,source:expected.source,complete_definitions:rows.length,blob:unit.blob});
}
const oldRoster=new Map(dag.complete_whole_composition_report.complete_unchanged_original_function_roster.map(x=>[x.name,x.identity]));
const oldGuardNames=[
 "ranknmmad3128_input","ranknf64prefix_previous_ranknmmad3128_input","ranknf64double_previous_ranknmmad3128_input",
 "ranknf64prefix_chain","ranknf64double_inner","ranknf64double_inner_node","ranknf64double_inner_direct",
 "ranknf64double_inner_held","ranknmmad3128_leaf","ranknf64suffix_local","rankndetach3227_previous_command_argument",
 "ranknmmad3128_previous_command_argument","f64zero3143_previous_argument","f64clonejoin_previous_argument",
 "f64sgd2971_previous_command_argument","rankn_descriptor_valid","typedview2765_previous_rankn_descriptor_valid",
 "ranknmmad3128_make","matmul","ranknmmad3128_matmul_dispatch"
];
const oldGuards={};
for(const name of oldGuardNames){idcheck(bodies[name],oldRoster.get(name),"complete unchanged old3394 guard retained in current3434: "+name);oldGuards[name]={identity:identity(bodies[name]),complete_body:bodies[name]};}
const required=(name,text,label)=>need(bodies[name].includes(text),label);
required("ranknf64prefix_previous_ranknmmad3128_input",'branch v9 leaf(classify_s,classify_node) plain(classify_s,classify_node)',"old required input selects terminal leaf validator");
required("ranknmmad3128_leaf",'v6:u64 = const() {"value":40}',"old terminal leaf validator reads op field40");
required("ranknmmad3128_leaf",'v9:u64 = bit.or(v5,v8)',"old terminal leaf validator includes op field in zero aggregate");
required("ranknmmad3128_leaf",'v43:bool = compare.eq(v41,v42)',"old terminal leaf zero aggregate is mandatory");
for(const name of ["ranknf64double_inner_direct","ranknf64double_inner_held"]){
 required(name,'call(parents_s,v43) {"function":"ranknf64prefix_previous_ranknmmad3128_input"}',"old direct/held inner requires terminal left parent: "+name);
 required(name,'call(parents_s,v46) {"function":"ranknf64prefix_previous_ranknmmad3128_input"}',"old direct/held inner requires terminal right parent: "+name);
 required(name,'branch v53 edges(parents_s,parents_node,parents_p,parents_released,v43,v46) no()',"old both terminal parent predicates are mandatory: "+name);
}
required("ranknf64suffix_local",'v18:u64 = const() {"value":14}',"old unary prefix gate recognizes op14");
required("ranknf64suffix_local",'v20:u64 = const() {"value":15}',"old unary prefix gate recognizes op15");
required("ranknf64suffix_local",'v74:bool = compare.eq(v72,v73)',"old unary prefix gate requires F64 dtype4");
const currentBindings={};
for(const [name,body] of Object.entries({...dag.complete_additions,...dag.complete_replacements}))if(name in bodies){
 need(bodies[name]===body,"entire existing current DAG bridge body matches prior complete implementation: "+name);
 currentBindings[name]={identity:identity(body),complete_body:body};
}
need(Object.keys(currentBindings).length===26,"all26 locally available whole DAG bodies bound");
const oldEdits=dag.complete_whole_composition_report.complete_whole_edit_ledger;
need(oldEdits.length===6&&oldEdits.filter(x=>x.kind==="replace").length===5
     &&oldEdits.filter(x=>x.kind==="append").length===1,"historical complete five-function bridge plus30-function append, not a new patch");
const dispatcher=oldEdits.find(x=>x.name==="softmin_protocol_previous_command");
const a='v1624:u64 = call(v1599,v1604,v1605) {"function":"matmul"}';
const z='v1624:u64 = call(v1599,v1604,v1605) {"function":"ranknf32dag_public_matmul"}';
need(dispatcher.before.split(a).length===2&&dispatcher.after===dispatcher.before.replace(a,z)
     &&dispatcher.after.replace(z,a)===dispatcher.before&&bodies.softmin_protocol_previous_command===dispatcher.after,
     "whole original public32 dispatcher changed by exactly one callee, full direct inverse");
const command=oldEdits.find(x=>x.name==="command_argument");
need(dag.complete_additions.ranknf32dag_previous_command_argument===command.before.replace("fn command_argument(","fn ranknf32dag_previous_command_argument("),
     "whole previous argument chain preserved exactly by declaration rename");
required("command_argument",'v3:u64 = const() {"value":32}',"new argument branch limited to public32");
required("command_argument",'v16:u64 = call(graph_s,graph_node) {"function":"ranknf32dag_graph"}',"new ordinary argument path checks complete graph before accepting");
required("command_argument",'v23:u64 = call(previous_s,previous_opcode,previous_position,previous_handle) {"function":"ranknf32dag_previous_command_argument"}',"all old argument fallback remains intact");
required("ranknf32dag_node_local",'call(parents_s,v43) {"function":"ranknf32dag_parent"}',"new local graph validator accepts separately validated graph parent");
required("ranknf32dag_parent",'call(s,node) {"function":"ranknf32dag_selected"}',"new parent branch explicitly classifies F32 op25 DAG nodes");
required("ranknf32dag_graph",'v61:u64 = call(validate_node_s,validate_node_index) {"function":"ranknf32dag_node_local"}',"whole graph gate validates all selected nodes");
required("ranknf32dag_graph",'block cleanup_begin(',"whole graph normal cleanup path remains");
required("ranknf32dag_graph",'v10:u64 = const() {"value":416}',"whole graph checks original marker field416");
required("ranknf32dag_make",'{"function":"ranknmmad3128_record"}',"new constructor retains original graph record writer");
required("ranknf32dag_make",'{"function":"ranknf32dag_graph"}',"new constructor validates resulting complete graph");
need(eq(composition.changed_original_functions,["ranknmmad3128_query_lookup"])
     &&composition.new_functions.length===10
     &&composition.complete_unchanged_names.includes("command_argument")
     &&composition.complete_unchanged_names.includes("ranknf32dag_public_matmul"),
     "later3434 compatibility component does not replace the forward DAG bridge");
const pf=inputs.positiveFixture,parent={
 complete_cases:originalFixtures.cases.map(x=>x.recipe),
 complete_reference_results:originalFixtures.cases.map(x=>({reference:x.reference})),
 complete_reverse_reference:pf.complete_reverse_reference,
 complete_independent_BigInt_polynomial_verifier:pf.complete_exact_verifier
};
const derived=ev(pf.complete_generator)(parent,identity);
need(eq(derived,pf.complete_derived),"entire seven-field positive fixture derivation and exact math report independently reproduced");
need(inputs.current22.cases.length===22&&eq(inputs.current22.cases[15].recipe,derived.fixture)
     &&eq(inputs.current22.cases[15].reference,oldCase.reference),
     "published separate current22 case15 carries same original math and the existing positive fixture");
for(const key of ["inputs","operations","seed"])need(eq(oldCase.recipe[key],derived.fixture[key]),"full original third-layer "+key+" unchanged");
const positiveEvents=inputs.current22.cases[15].plan.complete_noninitial_event_templates;
const expectedEvents=[
 ["forward:third",0],["wrong-seed-atomic-refusal",2],["backward-first-retained",0],["backward-second-freeing",0]
];
for(const [label,status] of expectedEvents)need(positiveEvents.some(x=>x.label===label&&x.expected_status===status),"existing positive runtime acceptance event "+label);
need(inputs.current22.cases[15].plan.public_frames===111
     &&inputs.current22.cases[15].plan.refusals===16,"entire original separate positive111-frame/16-refusal plan is retained");
return {
 schema:"heptatorch.original17-third-layer-current3434.existing-bridge-audit.v1",
 status:"PASS_COMPLETE_EXISTING_SOURCE_AND_FIXTURE_PROVENANCE_CURRENT_NATIVE_APPLICATION_OPEN",
 complete_checks:checks,check_count:checks.length,
 old_native_failure:nativeAssertion,
 old_source_failure:{source:failure.source,public_commands:25,entry_attempts:26,
  complete_final_request:final.request,complete_public_response:final.response,
  complete_internal_response:final.attempts[0].entry_response,
  committed:failure.actual_committed,discarded_trial:failure.last_trial,
  complete_byte_differences:actualByteDifferences},
 actual_source_descriptor_facts:{m_node:m.node,y_node:y.node,complete_pre_third_m_descriptor:mm,complete_pre_third_y_descriptor:ym,
  terminal_parent_gate_rejects_m_op25:true,old_input_gate_has_only_terminal_unary_or_one_matmul_parent_domain:true},
 complete_current_units:unitRows,
 complete_original_unchanged_guards:oldGuards,complete_current_DAG_bridge_bodies:currentBindings,
 original_public32_dispatcher_full_callee_inverse:{complete_before:dispatcher.before,complete_after:dispatcher.after,before:identity(dispatcher.before),after:identity(dispatcher.after)},
 existing_historical_patch_scope:{whole_original_source:old.source,whole_first_DAG_source:dag.complete_whole_composition_report.candidate,
  changed_functions:dag.complete_whole_composition_report.changed,added_functions:dag.complete_whole_composition_report.added,
  full_source_derivation_reference_only:true,whole11MB_not_reconstructed_in_this_audit:true},
 current_source:composition.candidate,
 separate_positive_fixture:derived,
 necessary_runtime_acceptance:{
  consume_same_current3434_affinity_two_cold_images:true,no_recompilation_required:true,
  exact_current22_case_index:15,normal_forward_status:0,original_three_input_specs_and_three_operations_unchanged:true,
  original14_Tensor_fields_full_physical_and_logical_bytes:true,
  first57_retain1_then_clear_leaf_bindings_while_public_gradients_live:true,
  second57_retain0_then_original_freed7_and_complete_Owner_rollback:true,
  wrong_seed2_and_original_custody_refusals:true,complete_final_empty_Owner:true,
  preserve_original17_case15_expected7_and_old_failure:true,
  all_native_process_EOF_and_custody_and_actual_private_Torch_required:true
 },
 current_new_HIA_patch_proposed:false,
 reason_no_redundant_patch:"The old high-rank third-layer argument/parent boundary already has an exact complete DAG admission/dispatch implementation in the current source. No current native application failure or current source defect is established by the old3394 assertion.",
 limitations:{old_native_inner_reports_received:false,precise_old_native_internal_branch_observed:false,
  source_model_failed_trial_is_not_native_memory_evidence:true,current_application_PASS_inferred:false,
  current3434_HIA_VM_executed:false,Python_executed:false,native_executed:false,Torch_executed:false,qualification:"HOLD"}
};
}