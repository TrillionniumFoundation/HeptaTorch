async function replayMain3908Fixed1071PreparedHost(input,io){
"use strict";
const identityRaw=await io.read(input.identity),U=new Function(identityRaw)();
const eq=(a,b)=>JSON.stringify(a)===JSON.stringify(b);
const reads=[];async function read(pin,label){const raw=await io.read(pin),h=U.identity(raw);if(h.bytes!==pin.bytes||h.sha256!==pin.sha256)throw Error("complete host replay input "+label);reads.push({label,blob_sha:pin.blob_sha,bytes:pin.bytes,sha256:pin.sha256});return raw;}
if(!eq(U.identity(identityRaw),{bytes:input.identity.bytes,sha256:input.identity.sha256}))throw Error("complete identity source");
const entryRaw=await read(input.loader,"loader"),entryInputRaw=await read(input.loader_input,"pending input"),expectedPending=await read(input.expected_pending,"entire prior pending output");
const pending=await new Function(entryRaw+";return loadMain3908Fixed1071Host;")()(JSON.parse(entryInputRaw),{read:pin=>read(pin,"pending dependency")},{execute_actual_window_bytes:false});
const pendingRaw=JSON.stringify(pending,null,2)+"\n";
if(pendingRaw!==expectedPending)throw Error("complete source-only host result not reproduced byte for byte");
const reviewerRaw=await read(input.source_reviewer,"source reviewer"),reviewInputRaw=await read(input.source_review_input,"complete source review input"),expectedReview=await read(input.expected_source_review,"entire source review output");
const review=new Function(reviewerRaw+";return reviewMain3908Fixed1071HostSource;")()(JSON.parse(reviewInputRaw),U);
if(JSON.stringify(review,null,2)+"\n"!==expectedReview)throw Error("complete finite source review not reproduced byte for byte");
const controlRaw=await read(input.persistence_controls,"persistence controls"),expectedControls=await read(input.expected_persistence_controls,"entire nonnative storage controls");
const utfRaw=await read(input.utf8,"strict UTF8"),original=await read(input.original_publisher,"original publisher"),bounded=await read(input.bounded_publication,"bounded publication");
const UTF8=new Function(utfRaw+";return createStrictUtf8();")();
const controls=await new Function(controlRaw+";return checkMain3908Fixed1071BoundedPersistence;")()({complete_original_publisher:original,complete_bounded_publication:bounded},U,UTF8);
if(JSON.stringify(controls,null,2)+"\n"!==expectedControls)throw Error("complete nonnative IO controls not reproduced byte for byte");
return{schema:"heptatorch.main3908.fixed1071.complete-prepared-host-replay.v1",status:"PASS_SOURCE_AND_NONNATIVE_PERSISTENCE_ONLY",complete_pending_result_identity:U.identity(pendingRaw),complete_pending_result_byte_equal:true,complete_source_review:review,complete_source_review_byte_equal:true,complete_nonnative_persistence_controls:controls,complete_persistence_controls_byte_equal:true,complete_read_roster:reads.slice().sort((a,b)=>{for(const k of ["label","blob_sha","bytes","sha256"]){if(a[k]<b[k])return -1;if(a[k]>b[k])return 1;}return 0;}),plan_admission_checks:pending.complete_plan_admission.checks,finite_source_checks:review.checks,nonnative_persistence_checks:controls.checks,actual_window_log_reads:0,actual_original_stream_decodes:0,actual_window_START_created:false,originalZIP_received_again:false,native_or_Torch_executed:false};
}
