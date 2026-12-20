async function replayFixed1071Window6SourcePreparation(packet,readBlobRaw,U,gitBlobSha){
"use strict";
const checks=[],reads=[],cache=new Map(),inflight=new Map();
const need=(v,s)=>{if(!v)throw Error("W6 source replay: "+s);checks.push(s);};
const same=(a,b)=>JSON.stringify(a)===JSON.stringify(b),bare=p=>({blob_sha:p.blob_sha,bytes:p.bytes,sha256:p.sha256});
need(packet.schema==="heptatorch.main3908.fixed1071.window6-source-replay-input.v1","fixed source replay input");
need(packet.actual_execution_enabled===false&&packet.original_log_reads_allowed===false,"only source replay authorized");
async function get(p,label){
 if(cache.has(p.blob_sha)){const raw=cache.get(p.blob_sha);need(same({blob_sha:gitBlobSha(raw),...U.identity(raw)},bare(p)),"same repeated identity "+label);return raw;}
 if(inflight.has(p.blob_sha))return await inflight.get(p.blob_sha);
 const row={ordinal:reads.length,label,pin:bare(p),status:"STARTED"};reads.push(row);
 const task=(async()=>{
  const raw=await readBlobRaw(p);
  need(typeof raw==="string"&&same({blob_sha:gitBlobSha(raw),...U.identity(raw)},bare(p)),"whole immutable source or metadata "+label);
  row.status="PASS_COMPLETE_BYTES";cache.set(p.blob_sha,raw);return raw;
 })();inflight.set(p.blob_sha,task);return await task;
}
const s=packet.complete_sources,e=packet.complete_expected;
const generatorRaw=await get(s.generator,"generator"),generationInputRaw=await get(s.generation_input,"generation-input");
const gi=JSON.parse(generationInputRaw),generator=new Function(generatorRaw+";return deriveFixed1071Window6SourcePreparation;")();
need(await get(gi.complete_parent_program,"original-W5-pending-program")===gi.complete_parent_program_raw,"entire original W5 program before-image");
need(await get(gi.complete_parent_input,"original-W5-pending-input")===gi.complete_parent_input_raw,"entire original W5 input before-image");
need(await get(gi.complete_previous_ready,"published-W5-Ready")===gi.complete_previous_ready_raw,"complete published W5 Ready");
need(await get(gi.complete_previous_terminal,"actual-W5-terminal")===gi.complete_previous_terminal_raw,"complete W5 actual terminal");
for(const row of gi.complete_incoming_indexes)need(await get(row.pin,"actual-W5-index-"+row.ordinal)===row.complete_raw,"complete original incoming index "+row.ordinal);
const derivation=generator(gi,U,gitBlobSha);
need(JSON.stringify(derivation,null,2)+"\n"===await get(e.derivation,"expected-complete-derivation"),"entire source derivation exact");
for(const [role,text]of [["program",derivation.complete_program],["pending_input",derivation.complete_preparation_input_raw],["pending_host",derivation.complete_host_input_raw],["future_template",derivation.complete_future_template_raw],["boundary",derivation.complete_boundary_raw]])need(await get(s[role],"generated-"+role)===text,"complete generated file "+role);
const pendingInput=JSON.parse(derivation.complete_preparation_input_raw),allow=new Map(pendingInput.complete_allowed_source_and_metadata_inputs.map(x=>[x.pin.blob_sha,x]));
const pending=new Function(derivation.complete_program+";return prepareFixed1071Window6Pending;")();
const result=await pending(pendingInput,async p=>{const row=allow.get(p.blob_sha);need(row&&same(bare(p),bare(row.pin)),"pending source read allowlist");return await get(p,"pending-"+row.role);},U,gitBlobSha);
need(JSON.stringify(result)+"\n"===await get(e.pending_result,"expected-complete-pending-result"),"whole original pending result exact");
need(JSON.stringify(result.complete_plan_projection,null,2)+"\n"===await get(e.projection,"expected-complete-projection"),"whole projected metadata exact");
need(JSON.stringify(result.complete_read_ledger,null,2)+"\n"===await get(e.read_ledger,"expected-complete-read-ledger"),"complete deterministic request-order read ledger exact");
const profile=JSON.parse(await get(pendingInput.complete_allowed_source_and_metadata_inputs.find(x=>x.role==="profile").pin,"review-profile")),profilePin=pendingInput.complete_allowed_source_and_metadata_inputs.find(x=>x.role==="profile").pin;
const reviewRaw=await get(s.reviewer,"reviewer"),review=new Function(reviewRaw+";return reviewFixed1071Window6SourceBoundaries;")();
const reviewInput={schema:"heptatorch.main3908.fixed1071.window6-source-boundary-review-input.v1",complete_derivation:derivation,complete_generation_input:gi,complete_pending_result:result,complete_profile:profilePin,complete_profile_raw:cache.get(profilePin.blob_sha),complete_loader:pendingInput.complete_loader,complete_loader_raw:await get(pendingInput.complete_loader,"review-loader"),complete_executor_raw:await get(profile.complete_sources.executor,"review-executor"),complete_window_raw:await get(profile.complete_sources.window,"review-window")};
const reviewed=review(reviewInput,U,gitBlobSha);
need(JSON.stringify(reviewed,null,2)+"\n"===await get(e.review_result,"expected-whole-review-result"),"whole independent source boundary result exact");
const controlsRaw=await get(s.controls,"refusal-controls"),controls=new Function(controlsRaw+";return checkFixed1071Window6PendingRefusals;")();
const controlled=await controls(derivation,U,gitBlobSha);
need(JSON.stringify(controlled,null,2)+"\n"===await get(e.controls_result,"expected-whole-controls-result"),"all five early refusal controls exact");
need(reads.every(r=>r.status==="PASS_COMPLETE_BYTES"),"all declared immutable reads finished");
const excluded=new Set(Object.values(JSON.parse(gi.complete_parent_input_raw).complete_host_input_raw?JSON.parse(JSON.parse(gi.complete_parent_input_raw).complete_host_input_raw).window_input.complete_official_pins:{}).map(p=>p.blob_sha));
need(reads.every(r=>!excluded.has(r.pin.blob_sha)),"no W5 official log or run originals fetched");
need(result.complete_read_ledger.original_log_reads_during_pending===0&&result.complete_read_ledger.original_part_reads===0&&result.complete_read_ledger.actual_START_created===false,"zero W6 log or payload reads and no START");
return{
 schema:"heptatorch.main3908.fixed1071.window6-source-complete-fresh-replay.v1",
 status:"PASS_COMPLETE_SOURCE_REPLAY_W6_OFFICIALS_AND_EXECUTION_HOLD",
 complete_generation_result:U.identity(JSON.stringify(derivation,null,2)+"\n"),
 complete_pending_result:U.identity(JSON.stringify(result)+"\n"),complete_review_result:U.identity(JSON.stringify(reviewed,null,2)+"\n"),complete_controls_result:U.identity(JSON.stringify(controlled,null,2)+"\n"),
 generation_checks:derivation.complete_checks.length,original_plan_admission_checks:result.complete_original_pending_output.complete_plan_admission.checks,pending_checks:result.complete_checks.length,boundary_review_checks:reviewed.checks,refusal_control_checks:controlled.checks,
 complete_checks:checks.slice().sort(),complete_read_roster:reads,
 original_W5_or_W6_log_reads:0,original_payload_reads:0,actual_decoder_calls:0,actual_START_created:false,
 production_source_changes:0,official_W6_inputs_received:false,full_application_qualified:false,native_or_Torch_executed:false,refs_written:false
};
}
