function reviewMain3908GlobalSegmentRecoverySource(input,U,git){
"use strict";
const checks=[],need=(v,label)=>{checks.push({label,pass:v===true});if(v!==true)throw Error("segmented recovery SOURCE: "+label);},raw=input.complete_raw,pins=input.complete_pins;
const identity=s=>({blob_sha:git(s),...U.identity(s)}),same=(a,b)=>JSON.stringify(a)===JSON.stringify(b),instantiate=s=>new Function("return ("+s+");")();
for(const[name,p]of Object.entries(pins)){const s=raw[name];need(typeof s==="string","complete source "+name);const got=identity(s);need(got.blob_sha===p.blob_sha&&got.bytes===p.bytes&&got.sha256===p.sha256,"whole source identity "+name);}
const profile=JSON.parse(raw.profile),plan=JSON.parse(raw.original_plan),schedule=JSON.parse(raw.original_schedule),stages=JSON.parse(raw.stage_plan),derivation=JSON.parse(raw.engine_derivation);
for(const name of ["state","engine","engine_composer","anchor","controller","loader","stage_builder","controls","boundary_reviewer"])need(typeof instantiate(raw[name])==="function","whole callable source "+name);
const P=instantiate(raw.json_types)(U);
const built=instantiate(raw.engine_composer)(raw.original_reviewer,U);
need(JSON.stringify(built,null,2)+"\n"===raw.engine_derivation,"entire engine composition replay including all ten inverse edits");
need(built.complete_before===raw.original_reviewer&&built.complete_after===raw.engine,"whole original and entire derived engine");
need(built.complete_transform_edits.length===10&&built.complete_header_edits.length===9&&built.complete_forward_and_reverse_equal===true,"nine narrow header edits and one explicit whole-control-flow substitution");
let restored=raw.engine;for(const e of built.complete_transform_edits.slice().reverse()){need(restored.slice(e.at,e.at+e.after.length)===e.after,"complete reverse edit "+e.at);restored=restored.slice(0,e.at)+e.before+restored.slice(e.at+e.after.length);}
need(restored===raw.original_reviewer,"entire37742 byte original recovered");
function functions(s){return [...s.matchAll(/^(?:async )?function ([A-Za-z0-9_]+)\(/gm)].map(m=>({name:m[1],at:m.index}));}
const beforeFns=functions(raw.original_reviewer),afterFns=functions(raw.engine),fullFunctions=[];
for(const name of built.original_reader_helpers_body_preserved){
 const a=beforeFns.findIndex(x=>x.name===name),b=afterFns.findIndex(x=>x.name===name);need(a>=1&&b>=1,"same original helper "+name);
 const first=raw.original_reviewer.slice(beforeFns[a].at,beforeFns[a+1].at),second=raw.engine.slice(afterFns[b].at,afterFns[b+1].at);
 need(first===second,"whole unchanged original helper body and header "+name);fullFunctions.push({name,complete_identity:identity(first)});
}
need(fullFunctions.length===18&&beforeFns.length===21,"all eighteen unchanged helpers, two explicit control-flow adaptations");
const rebuilt=instantiate(raw.stage_builder)(P.parse(raw.original_plan,"whole typed source plan").value,P.parse(raw.original_schedule,"whole original read schedule").value,JSON.parse(raw.binding));
need(JSON.stringify(rebuilt,null,2)+"\n"===raw.stage_plan,"whole301 stage plan from full source metadata with exact numeric views");
need(stages.stages===301&&stages.complete_stages.length===301&&stages.remaining_logical_originals===798&&stages.explicit_bridge_rereads===2,"complete exact source populations");
const prefix=stages.complete_old49_prefix;
need(same(prefix,schedule.complete_operations.slice(0,49)),"entire original49 prefix and order");
const ops=stages.complete_stages.flatMap(r=>r.complete_original_operations);need(same(ops,schedule.complete_operations.slice(49)),"all798 remaining original operations exactly equal without permutation");
const inherited=plan.complete_prior_finite32.complete_reused_case_original_file_ordinals,seen=new Set([...inherited,...prefix.map(x=>x.file_ordinal)]);let at=49;
const stageRows=[];
for(let i=0;i<stages.complete_stages.length;i++){
 const r=stages.complete_stages[i];need(r.index===i&&r.first_original_read===at&&r.next_original_read===at+r.complete_original_operations.length,"complete stage bounds "+i);
 let bytes=0;for(const op of r.complete_original_operations){need(op.ordinal===at&&!seen.has(op.file_ordinal),"unmodified one-read schedule slot "+at);seen.add(op.file_ordinal);at++;bytes+=op.identity.bytes;}
 need(r.requires_prior_timeout_reaccess===r.complete_original_operations.some(x=>x.file_ordinal===819),"explicit old819 metadata decision stage "+i);
 need(r.maximum_cases===(r.phase==="case"?1:0)&&r.global_qualification==="HOLD","one complete case maximum and HOLD stage "+i);
 stageRows.push({index:i,phase:r.phase,profile:r.profile,side:r.side,case_index:r.case_index,read_start:r.first_original_read,read_end:r.next_original_read,original_files:r.complete_original_operations.length,original_bytes:bytes,requires_prior_timeout_reaccess:r.requires_prior_timeout_reaccess});
}
need(at===847&&seen.size===1071&&inherited.length===224,"all original1071 with unchanged inherited224");
const cases=stages.complete_stages.filter(r=>r.phase==="case");need(cases.length===96,"all96 case stage rows");
const caseOrdinals=[];
for(const r of cases){const c=plan.complete_cases.find(x=>x.profile===r.profile&&x.side===r.side&&x.case_index===r.case_index);need(!!c,"whole exact original case row");caseOrdinals.push(c.ordinal);
 need(same(r.complete_original_operations.map(x=>x.file_ordinal),r.profile==="f32step16"?[]:c.files.map(x=>x.ordinal)),"unchanged seven files or exact prior32 reuse "+c.ordinal);}
need(caseOrdinals.slice().sort((a,b)=>a-b).every((x,i)=>x===i),"all96 exact distinct original case identities");
need(cases.filter(r=>r.profile==="f32step16").length===32&&cases.filter(r=>r.profile!=="f32step16").length===64,"32 inherited reviews,64 original four-stage reviews");
need(stages.complete_stages.filter(r=>r.phase==="tail").length===171&&Math.max(...stageRows.map(r=>r.original_files))===18,"bounded whole-file stages and original18-file maximum");
const boundaryInput=JSON.parse(raw.boundary_input);boundaryInput.complete_raw={assessment:raw.assessment,original_return:raw.original_return,native_checkpoint:raw.native_checkpoint,image:raw.image,application_source:raw.application_source,final_native:raw.final_native,capture:raw.complete_root_capture};
const boundary=instantiate(raw.boundary_reviewer)(boundaryInput,U,git);need(JSON.stringify(boundary,null,2)+"\n"===raw.boundary_expected,"complete saved-failure boundary rerun with all three original exceptions");
need(boundary.reusable_semantic_prefix.files===49&&boundary.reusable_semantic_prefix.bytes===46160600&&boundary.uncheckpointed_byte_evidence.files===37&&boundary.uncheckpointed_byte_evidence.semantic_completion_claimed===false,"source-owned49 boundary");
need(profile.execution_enabled===false&&profile.source_publication===null&&profile.actual_recovery_stage_completion===null&&profile.execution_scope.global_qualification==="HOLD","no source package grants actual execution or substitutes success");
const oldProfile=JSON.parse(raw.original_profile),oldManifest=JSON.parse(raw.original_fixed_manifest);
need(profile.original_source_profile.blob_sha===pins.original_profile.blob_sha&&profile.original_fixed_inputs.blob_sha===pins.original_fixed_manifest.blob_sha,"exact original source and fixed input manifests");
need(Object.keys(oldProfile.complete_sources).length===25&&Object.keys(oldManifest.complete_inputs).length===25,"all original25 readers and25 complete fixed inputs remain");
need(profile.original_limits.maximum_original_part_bytes===675000&&profile.original_limits.maximum_saved_base64_bytes===900000&&profile.original_limits.maximum_ordinary_original_document_bytes===16777216&&profile.original_limits.maximum_complete_result_bytes===16777216&&profile.original_limits.maximum_case_result_bytes===8388608,"all original byte/report caps unchanged");
need(profile.new_storage_limits.per_state_part_bytes===675000&&profile.new_storage_limits.complete_state_bytes===16777216&&profile.new_storage_limits.state_index_bytes===1048576&&profile.new_storage_limits.per_immutable_Git_call_deadline_ms===45000,"new portable storage is bounded under original limits");
const localKeys={state:"state",engine:"engine",anchor:"anchor",controller:"controller",stage_plan_builder:"stage_builder",stage_plan:"stage_plan",loader:"loader"};
for(const[name,key]of Object.entries(localKeys))need(same(identity(raw[key]),{blob_sha:profile.complete_local_sources[name].blob_sha,bytes:profile.complete_local_sources[name].bytes,sha256:profile.complete_local_sources[name].sha256}),"complete local production pin "+name);
const prep=JSON.parse(raw.preparation_expected);need(prep.actual_tool_calls===0&&prep.actual_state_calls===0&&prep.complete_SOURCE.complete_source_read_roster.length===72,"observed real source preparation only, no actual capability used");
need(prep.complete_SOURCE.original_environment_preparation.whole_source_checks===70&&prep.complete_SOURCE.original_environment_preparation.complete_plan_checks===9580&&prep.complete_SOURCE.original_environment_preparation.complete_read_schedule_checks===1800,"unchanged original full source constructor results");
need(prep.complete_SOURCE.reusable_semantic_originals===49&&prep.complete_SOURCE.old_uncheckpointed_byte_evidence===37&&prep.complete_SOURCE.original_environment_preparation.actual_original_payload_reads===0,"saved context does not promote37 byte-only reads");
const ctl=JSON.parse(raw.controls_expected);need(ctl.status==="PASS_LIMITED_SYNTHETIC_SOURCE_INTERFACES_ONLY"&&ctl.checks===51&&ctl.scenarios===23&&ctl.actual_Global_review_executions===0&&ctl.real_Git_calls===0,"bounded typed-state and once-stage NON_NATIVE controls");
for(const scenario of ctl.complete_scenarios)need(scenario.NON_NATIVE===true&&scenario.actual_original_payload_reads===0&&scenario.actual_STARTs===0,"explicit synthetic scenario "+scenario.name);
const predicates=[
 ["old819_new_scope_only",raw.controller.includes('go.permit_new_scope_read_of_old_timeout819===true')],
 ["both_old_output_probes_forbidden",raw.controller.includes("e7829f349ff1aa1c4ed24377e9afcbc27620d285")&&raw.controller.includes("8f32be46bbfcb6ad42a15363959bf8fd1193297b")],
 ["whole_typed_predecessor_restore",raw.controller.includes("await SP.restore(previous.complete_state_storage,io,previous.complete_checkpoint_meta)")],
 ["durable_whole_terminal",raw.controller.indexOf("await SP.save(")<raw.controller.indexOf('await io.publish("segment-"+input.stage_index+"-complete-terminal"')],
 ["source_readers_not_edited",raw.loader.includes("instantiate(sourceRaw.prepare_environment)")],
 ["whole_fixture_and_resource_paths",fullFunctions.some(r=>r.name==="priorF32")&&fullFunctions.some(r=>r.name==="resourceDocuments")],
 ["prior32_no_payload",raw.engine.includes('need(profile!=="f32step16","all prior32 F32 cases reused without original reads")')],
 ["original_private_and_full14_hold",raw.engine.includes("private_Owner_memory_qualified:false")&&raw.engine.includes("full14_or_is_view_storage_hex_qualified:false")],
 ["complete_actual_input_before_data",raw.controller.indexOf('const actualInputPin=await io.publish')<raw.controller.indexOf('const original=E.createFiles')&&raw.controller.includes("complete_actual_input:actualInputPin")],
 ["explicit_additional_stage_after_done_only",raw.loader.includes('completed.phase==="DONE"')&&raw.loader.includes("function prepareAdditionalStage(nextInput)")],
 ["single_case_ordered_sequences",raw.engine.includes("snapshot_rows:snapshots.rows()")&&raw.engine.includes("replay_rows:replays.rows()")],
 ["full_failure_including_uncommitted_state",raw.controller.includes("complete_uncommitted_state:workingState")&&raw.controller.includes("noteOriginalFailure(")],
 ["original_tool_deadline_and_stop",raw.controller.includes('45 second immutable Git outcome unknown; no automatic retry')&&raw.controller.includes("45000")],
 ["whole_member_index_byte_gate",raw.controller.includes('kind==="bytes"?900000:kind==="prior"?16777216:1048576')&&raw.controller.includes('pin.bytes===4*Math.ceil(fixed.raw_identity.bytes/3)')]
];for(const[label,ok]of predicates)need(ok,"finite interface clause "+label);
return{schema:"heptatorch.main3908.global1071.segmented-recovery-complete-SOURCE-review.v1",status:"PASS_SOURCE_AND_SAVED_BOUNDARY_ONLY_ACTUAL_STAGES_PENDING",checks:checks.length,complete_checks:checks,complete_inputs:pins,complete_unchanged_helper_definitions:fullFunctions,complete_engine_transformation:identity(raw.engine_derivation),complete_stage_population:stageRows,complete_boundary_result:identity(raw.boundary_expected),source_preparation:identity(raw.preparation_expected),limited_NON_NATIVE_controls:identity(raw.controls_expected),original_scope_still_failed:true,reusable_semantic_originals:49,old37_byte_reads_not_promoted:true,old_timeout_cause:"UNKNOWN",new_actual_original_reads:0,new_original_executor_calls:0,new_actual_STARTs:0,refs_written:0,global_qualification:"HOLD"};
}