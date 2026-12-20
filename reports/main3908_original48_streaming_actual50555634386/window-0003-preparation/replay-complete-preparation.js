async function replayFixed1071Window3Preparation(ready,readBlobRaw,onEvent){
"use strict";
const U=new Function(ready.complete_identity_source)();
const need=(v,s)=>{if(!v)throw Error("fixed1071 window3 complete replay: "+s);};
need(ready.schema==="heptatorch.main3908.fixed1071.window3-preparation-ready.v1","fixed Ready schema");
need(typeof readBlobRaw==="function","immutable raw blob reader");
const cache=new Map(),reads=[];let git=null;
const emit=(stage,raw)=>{if(onEvent){const r=onEvent({stage,complete_raw:raw,identity:U.identity(raw)});need(r===undefined,"synchronous optional complete-stage capture");}};
async function read(pin){
 const sha=pin.blob_sha||pin.blob,old=cache.get(sha);if(old!==undefined)return old;
 const ordinal=reads.length;reads.push({ordinal,pin:{blob_sha:sha,bytes:pin.bytes,sha256:pin.sha256},status:"READING"});
 let raw;
 try{raw=await readBlobRaw({blob_sha:sha,bytes:pin.bytes,sha256:pin.sha256});}
 catch(e){reads[ordinal].status="FAILED";e.complete_replay_reads=reads;throw e;}
 const h=U.identity(raw);need(typeof raw==="string"&&h.bytes===pin.bytes&&h.sha256===pin.sha256,"entire immutable blob "+sha);
 if(git)need(git(raw)===sha,"entire Git blob "+sha);
 reads[ordinal].status="PASS_COMPLETE_BYTES";cache.set(sha,raw);return raw;
}
const utf8Raw=await read(ready.complete_bootstrap.utf8),publisherRaw=await read(ready.complete_bootstrap.original_publisher);
const UTF8=new Function(utf8Raw+";return createStrictUtf8();")();
const publisher=new Function(publisherRaw+";return createMain3908MetadataPublisher;")()(U,UTF8,{},()=>null,()=>{throw Error("preparation replay cannot create actual state");});
git=raw=>publisher.gitBlobSha(raw);
need(git(ready.complete_identity_source)===ready.complete_bootstrap.identity.blob_sha&&U.identity(ready.complete_identity_source).bytes===ready.complete_bootstrap.identity.bytes&&U.identity(ready.complete_identity_source).sha256===ready.complete_bootstrap.identity.sha256,"whole identity bootstrap");
for(const r of reads)need(git(cache.get(r.pin.blob_sha))===r.pin.blob_sha,"whole bootstrap Git identity");
const prepRaw=await read(ready.complete_preparation_program),prepInputRaw=await read(ready.complete_preparation_input),expectedRaw=await read(ready.complete_expected_preparation_result);
const prep=new Function("return ("+prepRaw+");")();
const result=await prep(JSON.parse(prepInputRaw),read,U,git);
const observed=JSON.stringify(result,null,2)+"\n";emit("complete_pending_preparation",observed);
if(observed!==expectedRaw){const e=Error("entire fresh metadata preparation result differs");e.complete_expected=expectedRaw;e.complete_observed=observed;e.complete_replay_reads=reads;throw e;}
const mapRaw=await read(ready.complete_binding_input_map),reviewRaw=await read(ready.complete_binding_reviewer),expectedReview=await read(ready.complete_expected_binding_result),jsonRaw=await read(ready.complete_bootstrap.strict_json);
const map=JSON.parse(mapRaw),raw={};
for(const [name,pin]of Object.entries(map.complete_inputs))raw[name]=await read(pin);
const review=new Function("return ("+reviewRaw+");")();
const reviewed=review({complete_raw:raw,complete_pins:map.complete_inputs},U,git,new Function(jsonRaw)());
const reviewResult=JSON.stringify(reviewed,null,2)+"\n";emit("complete_official_cross_window_review",reviewResult);
if(reviewResult!==expectedReview){const e=Error("entire fresh source binding result differs");e.complete_expected=expectedReview;e.complete_observed=reviewResult;e.complete_replay_reads=reads;throw e;}
return{
 schema:"heptatorch.main3908.fixed1071.window3-complete-preparation-replay-receipt.v1",
 status:"PASS_EXACT_SOURCE_AND_PENDING_METADATA_REPLAY_ACTUAL_WINDOW3_HOLD",
 complete_pending_result:U.identity(observed),complete_binding_result:U.identity(reviewResult),
 source_plan_checks:result.complete_original_pending_output.complete_plan_admission.checks,
 preparation_wrapper_checks:result.complete_checks.length,binding_checks:reviewed.check_count,
 complete_unique_read_roster:reads,original_payload_streams_decoded:0,actual_START_created:false,actual_payload_parts_published:0,
 originalZIP_or_TAR_decoded:false,native_or_Torch_executed:false,full_collection_or_application_qualified:false
};
}
