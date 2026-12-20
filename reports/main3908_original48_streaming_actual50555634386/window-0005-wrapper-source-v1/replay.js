async function replayMain3908Fixed1071Window5WrapperReady(ready,readRaw){
"use strict";
const U=new Function(ready.complete_identity_source)(),gitFunction=new Function("return ("+ready.complete_git_blob_identity_source+");")(),git=raw=>gitFunction(raw,U),checks=[],reads=[],cache=new Map();
function need(v,s){if(!v)throw Error("W5 source Ready replay: "+s);checks.push(s);}
function id(p){return{bytes:p.bytes,sha256:p.sha256};}
function pinEq(a,b){return !!a&&!!b&&a.blob_sha===b.blob_sha&&a.bytes===b.bytes&&a.sha256===b.sha256;}
async function get(label,p){
 if(cache.has(p.blob_sha)){const hit=cache.get(p.blob_sha);need(JSON.stringify(U.identity(hit))===JSON.stringify(id(p)),"cached whole identity "+label);return hit;}
 const raw=await readRaw(p);need(typeof raw==="string"&&JSON.stringify(U.identity(raw))===JSON.stringify(id(p))&&git(raw)===p.blob_sha,"complete exact source or metadata "+label);
 reads.push({ordinal:reads.length,label,...p});cache.set(p.blob_sha,raw);return raw;
}
const raws={};for(const k of ["input","generator","derivation","wrapper","future_input","future_bare","reviewer","controls","execution_plan","authorization_template","source_failure_history","readme"])raws[k]=await get(k,ready.complete_sources[k]);
const input=JSON.parse(raws.input);
for(const[name,row]of Object.entries(input.complete_inputs)){const raw=await get("original "+name,row.pin);need(raw===row.complete_raw,"entire embedded original source "+name);}
for(const row of input.complete_prior_indexes){const raw=await get("incoming index "+row.ordinal,row.pin);need(raw===row.complete_raw,"entire embedded prior metadata "+row.ordinal);}
const derive=new Function(raws.generator+"\nreturn deriveMain3908Fixed1071Window5Wrapper;")(),derivation=derive(input,U,git);
need(JSON.stringify(derivation,null,2)+"\n"===raws.derivation,"entire source derivation byte equal");
need(derivation.complete_after===raws.wrapper&&derivation.complete_future_input===raws.future_input&&derivation.complete_future_bare===raws.future_bare,"all three complete generated production/future bodies equal");
need(derivation.complete_coordinate_inverse===input.complete_inputs.parent_wrapper.complete_raw&&derivation.complete_search_inverse===input.complete_inputs.parent_wrapper.complete_raw&&derivation.complete_future_input_inverse===input.complete_inputs.pending_host.complete_raw,"both wrapper inverses and full pending-input inverse");
const review=new Function(raws.reviewer+"\nreturn reviewMain3908Fixed1071Window5Wrapper;")(),controls=await review(input,derivation,U,git);
need(JSON.stringify(controls,null,2)+"\n"===raws.controls,"all full finite protocol control results byte equal");
const plan=JSON.parse(raws.execution_plan),params=JSON.parse(raws.authorization_template),future=JSON.parse(raws.future_input),bundle=params.complete_actual_bundle_template;
need(plan.window===5&&params.window===5&&plan.original_job===155998393434&&params.original_job===155998393434,"exact current original window and job");
need(JSON.stringify(plan.required_prior_part_ordinals)==="[862,863,864,865,866,867]"&&JSON.stringify(plan.new_part_ordinals)===JSON.stringify(Array.from({length:25},(_,i)=>868+i))&&JSON.stringify(plan.outgoing_part_ordinals)===JSON.stringify(Array.from({length:11},(_,i)=>882+i)),"six incoming25 new11 outgoing");
need(JSON.stringify(plan.finishing_file_ordinals)==="[817]"&&JSON.stringify(plan.deferred_file_ordinals)==="[818]"&&plan.finishing_whole_bytes===13179663&&plan.finishing_whole_bytes===plan.new_raw_part_bytes+plan.incoming_raw_bytes-plan.outgoing_raw_bytes,"sole whole817 and exact original byte equation");
need(plan.original_limits.maximum_encoded_characters===4194304&&plan.original_limits.maximum_raw_bytes===67108864&&plan.original_limits.maximum_file_references===256&&plan.prepared_encoded_characters===3138108&&plan.actual_encoded_including_complete_delivery_proof===null,"original limits and actual delivery remains unknown");
need(pinEq(params.complete_prepared_input_without_START,ready.complete_sources.future_input)&&pinEq(params.complete_bare_input,ready.complete_sources.future_bare)&&pinEq(bundle.complete_wrapper,ready.complete_sources.wrapper),"full Root parameters point to exact generated inputs and wrapper");
need(pinEq(bundle.complete_loader,input.complete_inputs.loader.pin)&&pinEq(bundle.complete_profile,input.complete_inputs.profile.pin)&&pinEq(bundle.complete_previous_window_terminal,input.complete_inputs.previous_terminal.pin),"complete original loader profile and prior terminal fixed");
need(JSON.stringify(bundle.complete_prior_part_indexes)===JSON.stringify(derivation.complete_prior_part_index_pins)&&JSON.stringify(future.window_input.prior_part_receipt_pins)===JSON.stringify(derivation.complete_prior_part_index_pins),"all six exact prior pins in future and bundle");
need(bundle.complete_START===null&&bundle.complete_actual_input===null&&bundle.complete_root_authorization===null&&params.complete_root_authorization===null&&params.previous_window_complete_publication===null&&plan.previous_window_complete_publication===null&&!Object.prototype.hasOwnProperty.call(future.window_input,"execution_start"),"no invented Root publication GO or START");
need(derivation.checks===91&&controls.checks===226&&controls.complete_observations.length===22&&derivation.complete_edits.length===13,"fixed entire source/control populations");
need(controls.actual_START_created===false&&controls.actual_guard_store_touched===false&&controls.original_pending_reexecuted===false&&controls.original_payload_read===false&&controls.refs_written===false,"all controls remained source-only");
need(JSON.parse(raws.source_failure_history).status==="AUTHOR_SOURCE_DRAFT_EDIT_OVERLAP_RECORDED_BEFORE_PUBLICATION","first author derivation failure preserved");
return{schema:"heptatorch.main3908.fixed1071.window5-wrapper-fresh-replay.v1",status:"PASS_COMPLETE_SOURCE_AND_SYNTHETIC_PROTOCOL_ONLY_ACTUAL_HOLD",checks:checks.length,complete_checks:checks,complete_read_roster:reads,source_generation_checks:derivation.checks,source_edits:derivation.complete_edits.length,finite_protocol_checks:controls.checks,finite_controls:controls.complete_observations.length,complete_source_derivation:U.identity(raws.derivation),complete_protocol_controls:U.identity(raws.controls),complete_wrapper:ready.complete_sources.wrapper,complete_future_input:ready.complete_sources.future_input,complete_future_bare:ready.complete_sources.future_bare,complete_prior_part_index_pins:derivation.complete_prior_part_index_pins,prior_terminal:input.complete_inputs.previous_terminal.pin,original_pending_reexecuted:false,actual_START_created:false,actual_wrapper_with_original_loader_called:false,prior_raw_payloads_read:0,original_log_read:false,refs_written:false};
}
