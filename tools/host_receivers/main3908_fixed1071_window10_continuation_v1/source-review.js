async function reviewMain3908Window10ContinuationSource(input,bank){
"use strict";
const rows=input.complete_inputs,checks=[];
function need(v,m){if(!v)throw Error("W10 continuation SOURCE review: "+m);checks.push(m);}
const get=role=>{const p=rows.find(x=>x.role===role);need(p&&typeof bank[p.blob_sha]==="string","complete source role "+role);return bank[p.blob_sha];};
const U=new Function(get("original/identity"))(),UTF8=new Function(get("original/utf8")+";return createStrictUtf8();")(),G=new Function("return ("+get("new/git")+");")()(UTF8),git=raw=>G.gitBlob(UTF8.encode(raw));
const parseJSON=new Function(get("original/json"))(),Plan=new Function(get("original/plan_admission")+";return createMain3908Fixed1071PlanAdmission;")()(U,parseJSON),eq=Plan.equal;
need(new Set(rows.map(x=>x.role)).size===rows.length,"unique explicit source role population");
for(const p of rows){need(typeof bank[p.blob_sha]==="string"&&git(bank[p.blob_sha])===p.blob_sha&&U.identity(bank[p.blob_sha]).bytes===p.bytes&&U.identity(bank[p.blob_sha]).sha256===p.sha256,"whole immutable source "+p.role);}
const pending=parseJSON(get("pending-input")).value,profile=parseJSON(get("profile")).value;
need(pending.complete_GO===null&&pending.execution_start===null,"no actual new GO or START was constructed in this source input");
need(eq(pending.complete_profile,Object.fromEntries(["blob_sha","bytes","sha256"].map(k=>[k,rows.find(x=>x.role==="profile")[k]]))),"pending complete profile identity");
const roles=new Set(["profile",...Object.keys(profile.original_sources).map(n=>"original/"+n),...Object.keys(profile.programs).map(n=>"new/"+n),...Object.keys(profile.fixed).map(n=>"fixed/"+n)]);
const readSource=async pin=>{const p=rows.find(x=>roles.has(x.role)&&x.blob_sha===pin.blob_sha&&x.bytes===pin.bytes&&x.sha256===pin.sha256);need(p,"SOURCE loader cannot read actual log/parts or out-of-scope bytes");return bank[pin.blob_sha];};
const entry=new Function(get("entry")+";return loadMain3908Window10BoundedContinuation;")();
const preparation=await entry(pending,{readBlobRaw:readSource},{execute_actual_continuation:false});
need(preparation.status==="HOLD_ROOT_REVIEWED_NEW_GO_AND_DURABLE_START_REQUIRED"&&preparation.current_actual_log_or_part_reads===0&&preparation.current_original_stream_decodes===0&&preparation.actual_START_created===false&&preparation.Git_mutations===0,"source loader remains pending with zero actual access");
const preparedRaw=JSON.stringify(preparation,null,2)+"\n";
need(preparedRaw===get("expected/source-preparation"),"entire SOURCE preparation result exact");
const context=preparation.complete_context_admission;
need(context.original_execution_status==="UNKNOWN"&&context.old_execution_terminal_observed===false&&context.historical_readonly_stream_calls===30&&eq(context.allowed_new_stream_ordinals,[1019,1020,1021,1022]),"old unknown and all historical read-only decode calls retained");
need(context.model.prior.length===27&&context.model.metadata.length===2&&context.model.parts.length===31,"bounded original saved population");
const derive=new Function(get("new/derive")+";return deriveMain3908Window10ContinuationSources;")(),di=parseJSON(get("derivation-input")).value;
const derivation=derive(di,U.identity);
need(JSON.stringify(derivation,null,2)+"\n"===get("expected/derivation"),"entire source derivation replay exact");
need(derivation.complete_window===get("new/window")&&derivation.complete_saved_verifier===get("new/saved_verifier")&&derivation.window_edits.length===4&&derivation.saved_verifier_edits.length===3,"only declared four Window and three saved-verifier edits");
const finalizer="async function finalizeFile(";
need(get("original/window").slice(get("original/window").indexOf(finalizer))===get("new/window").slice(get("new/window").indexOf(finalizer)),"complete original whole-file finalizer and exports unchanged");
const correction=parseJSON(get("source-shape-correction")).value,e=correction.edit;
need(correction.complete_after===get("new/context")&&correction.complete_before.slice(e.character_offset,e.character_offset+e.before.length)===e.before,"first source-review shape error and complete before retained");
need(correction.complete_before.slice(0,e.character_offset)+e.after+correction.complete_before.slice(e.character_offset+e.before.length)===correction.complete_after&&correction.complete_after.slice(0,e.character_offset)+e.before+correction.complete_after.slice(e.character_offset+e.after.length)===correction.complete_before,"complete narrow source-plan shape correction forward and reverse");
need(correction.complete_original_error.message==="W10 continuation context: one whole file and30 outgoing intervals","original source-review failure not erased");
const S={};for(const k of ["identity","utf8","json","codec","plan_admission"])S[k]=get("original/"+k);
S.original_window=get("original/window");for(const k of ["git","durable_io","saved_verifier","saved_sources","executor"])S[k]=get("new/"+k);
const control=new Function(get("controls")+";return checkMain3908Window10ContinuationControls;")(),controlResult=await control(S);
need(JSON.stringify(controlResult,null,2)+"\n"===get("expected/controls"),"entire23-case NON_NATIVE control result exact");
need(controlResult.checks===146&&controlResult.complete_cases.length===23&&controlResult.actual_tool_calls===0&&controlResult.actual_log_or_part_reads===0&&controlResult.actual_stream_decodes===0&&controlResult.actual_START_created===false,"finite controls cannot become actual execution evidence");
const joinPin=profile.original_sources.collection_join;
need(joinPin.blob_sha==="b82ced78b5193990e2da7adbb62155def6b3adfe"&&joinPin.bytes===5650&&joinPin.sha256==="9d24b3d818b78c22e514962b678c79613fefec5739a5773de174dd4cf1101a0c","unchanged original byte-only CollectionJoin");
need(get("new/executor").includes('original_execution_status:"UNKNOWN"')&&get("new/executor").includes("complete_independent_continuation:provenance")&&get("new/executor").includes('schema:"heptatorch.main3908.fixed1071.actual-window-terminal.v1"'),"same byte-only terminal schema explicitly carries new independent provenance");
need(!get("entry").includes("createMain3908Fixed1071ActualExecutor")&&!get("entry").includes("loadMain3908Fixed1071Host("),"old executor and old host loader are retained but never instantiated or invoked");
return{schema:"heptatorch.main3908.window10.bounded-continuation-source-review.v1",status:"PASS_FINITE_CONTINUATION_SOURCE_REVIEW_ONLY",source_checks:checks.length,complete_source_checks:checks,context_checks:context.complete_checks.length,NON_NATIVE_control_checks:controlResult.checks,NON_NATIVE_control_cases:controlResult.complete_cases.length,complete_source_preparation:preparation,complete_NON_NATIVE_controls:controlResult,complete_source_inputs:rows,complete_derivation_identity:U.identity(get("expected/derivation")),complete_original_CollectionJoin:joinPin,actual_log_or_part_reads:0,actual_original_stream_decodes:0,actual_START_created:false,old_execution_status:"UNKNOWN",historical_readonly_stream_calls_preserved:30,Git_or_ref_mutations:0};
}
