async function replayIndependentFiniteF32Peer(packet,readBlobRawString,U){
"use strict";
const checks=[],readback=[];
function need(v,label){if(!v)throw Error("finite F32 independent peer replay: "+label);checks.push(label);}
const id=p=>({bytes:p.bytes,sha256:p.sha256});
const same=(a,b)=>a.bytes===b.bytes&&a.sha256===b.sha256;
need(packet.schema==="heptatorch.main3908.original48.independent-finite-F32-peer-replay-input.v1","exact independent replay input");
need(packet.scope.source_only===true&&packet.scope.actual_original_payload_read===false&&packet.scope.actual_START===false&&packet.scope.global_qualification==="HOLD","source-only scope and explicit qualification hold");
const gitFunction=new Function("return ("+packet.complete_git_identity_source+");")(),git=raw=>gitFunction(raw,U);
async function read(p,label){
need(p&&/^[a-f0-9]{40}$/.test(p.blob_sha)&&Number.isSafeInteger(p.bytes)&&p.bytes>=0&&p.bytes<=2097152&&/^[a-f0-9]{64}$/.test(p.sha256),"complete bounded source pin "+label);
const raw=await readBlobRawString(p);
need(typeof raw==="string"&&same(U.identity(raw),p),"whole raw identity "+label);
need(git(raw)===p.blob_sha,"whole Git identity "+label);
readback.push({ordinal:readback.length,label,pin:p,entire_raw_body_verified:true});
return raw;
}
const nativeReady=JSON.parse(await read(packet.complete_native_ready,"fixed final Native SOURCE Ready"));
const inputRaw=await read(packet.complete_review_input,"complete source-only input"),input=JSON.parse(inputRaw);
const reviewerRaw=await read(packet.complete_reviewer,"independent reviewer");
const sourceProbe=JSON.parse(await read(packet.complete_source_tool_response,"real source-only connector response"));
const expected=await read(packet.complete_expected_result,"complete independent expected result");
need(nativeReady.complete_replay_input.blob_sha===packet.complete_review_input.blob_sha&&same(nativeReady.complete_replay_input,packet.complete_review_input),"peer reads exact final Native input");
need(nativeReady.complete_production_profile.blob_sha===input.complete_profile.pin.blob_sha&&same(nativeReady.complete_production_profile,input.complete_profile.pin),"Native Ready profile is unchanged");
need(nativeReady.complete_loader.blob_sha===input.complete_loader.pin.blob_sha&&same(nativeReady.complete_loader,input.complete_loader.pin),"Native Ready loader is unchanged");
need(nativeReady.actual_entry.blob_sha===input.complete_source_documents.executor.pin.blob_sha&&same(nativeReady.actual_entry,input.complete_source_documents.executor.pin),"Native Ready executor is unchanged");
need(nativeReady.durable_IO.blob_sha===input.complete_source_documents.durable_io.pin.blob_sha&&same(nativeReady.durable_IO,input.complete_source_documents.durable_io.pin),"Native Ready durable IO is unchanged");
need(nativeReady.limitations.actual_STARTs===0&&nativeReady.limitations.actual_original_payload_reads===0&&nativeReady.limitations.actual_native_source_and_image_bound===false&&nativeReady.limitations.global_qualification==="HOLD","original Native SOURCE boundary not reclassified");
const review=new Function("return ("+reviewerRaw+");")();
const result=await review(input,U,sourceProbe),raw=JSON.stringify(result,null,2)+"\n";
need(raw===expected,"complete independent391 result exactly reproduced");
need(result.status==="PASS_LIMITED_SOURCE_INTERFACES_AND_REAL_PENDING_ONLY"&&result.checks===391,"exact finite independent source and pending population");
need(result.scope.actual_payload_reads===0&&result.scope.actual_STARTs===0&&result.scope.native_or_Torch_execution===false,"fresh replay executed no actual receipt or native task");
return{schema:"heptatorch.main3908.original48.independent-finite-F32-peer-fresh-replay.v1",status:"PASS_SOURCE_AND_PENDING_REPLAY_ONLY",complete_read_roster:readback,complete_checks:checks,checks:checks.length,independent_source_checks:result.checks,complete_independent_result:{...U.identity(raw),blob_sha:git(raw)},complete_expected_result:packet.complete_expected_result,whole_result_byte_equal:true,complete_pending_identity:result.complete_pending_check.whole_result_identity,production_files_changed:0,actual_original_payload_reads:0,actual_case_comparisons:0,actual_STARTs:0,original_log_or_archive_reads:0,native_or_Torch_executed:false,actual_native_source_and_image_bound:false,global_qualification:"HOLD"};
}