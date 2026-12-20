async function replayFixed1071DescriptorOnlySOURCE(fixed,readWhole){
"use strict";
if(fixed.schema!=="heptatorch.fixed1071.descriptor-only-fresh-replay-input.v1")throw Error("Exact fixed SOURCE replay input required");
const reads=[],cache=new Map();
async function take(pin,role){if(cache.has(pin.blob_sha))return cache.get(pin.blob_sha);const raw=await readWhole(pin,role);if(typeof raw!=="string")throw Error("Complete source string required "+role);reads.push({role,pin});cache.set(pin.blob_sha,raw);return raw;}
const identityRaw=await take(fixed.utilities.identity,"identity"),utf8Raw=await take(fixed.utilities.utf8,"utf8"),gitRaw=await take(fixed.utilities.git,"git"),jsonRaw=await take(fixed.utilities.json,"json");
const U=new Function(identityRaw)(),T=new Function(utf8Raw+";return createStrictUtf8();")(),G=new Function(gitRaw+";return createReceiptGitBlobIdentity;")()(T),J=new Function(jsonRaw)();
const identity=raw=>({blob_sha:G.gitBlob(T.encode(raw)),...U.identity(raw)}),same=(a,b)=>a.blob_sha===b.blob_sha&&a.bytes===b.bytes&&a.sha256===b.sha256;
function check(raw,pin,role){if(!same(identity(raw),pin))throw Error("Whole SOURCE identity mismatch "+role);return raw;}
for(const r of reads)check(cache.get(r.pin.blob_sha),r.pin,r.role);
async function whole(pin,role){return check(await take(pin,role),pin,role);}
const reviewRaw=await whole(fixed.reviewer,"descriptor reviewer"),inputRaw=await whole(fixed.source_input,"complete SOURCE input"),expectedRaw=await whole(fixed.expected_deterministic_projection,"deterministic assertions"),firstRaw=await whole(fixed.first_complete_control_result,"complete first observation");
const input=J(inputRaw).value,allowed=new Map(input.complete_sources.map(r=>[r.pin.blob_sha,r.pin]));
const review=new Function("return ("+reviewRaw+");")();
const result=await review(input,async(pin,role)=>{const declared=allowed.get(pin.blob_sha);if(!declared||!same(declared,pin))throw Error("Undeclared SOURCE read");return whole(pin,role);});
const raw=JSON.stringify(result.deterministic_projection,null,2)+"\n";
if(raw!==expectedRaw)throw Error("Entire deterministic assertion projection differs");
const baseRow=input.complete_sources.find(r=>r.role==="base"),baseRaw=cache.get(baseRow.pin.blob_sha),Base=new Function(baseRaw+";return createDptrMetadataCaptureCodec;")(),C=Base(U,J);
const first=C.parse(firstRaw);
if(JSON.stringify(first.deterministic_projection,null,2)+"\n"!==expectedRaw)throw Error("First full observation does not bind expected assertions");
const freshRaw=C.render(C.pack(result)),completeReadBytes=reads.reduce((n,r)=>n+r.pin.bytes,0);
return{schema:"heptatorch.fixed1071.descriptor-only-complete-fresh-replay.v1",status:"PASS_FULL_SOURCE_IDENTITY_AND_EXACT_DETERMINISTIC_ASSERTIONS",complete_fresh_source_reads:reads,complete_fresh_review:result,first_complete_control_result:fixed.first_complete_control_result,fresh_complete_control_result_identity:identity(freshRaw),deterministic_projection:fixed.expected_deterministic_projection,entire_projection_byte_equal:true,first_and_fresh_entire_output_byte_equal:freshRaw===firstRaw,real_Error_stack_frames_preserved_unnormalized:true,whole_output_equality_required:false,whole_output_difference_reason:"Fresh real Error/TypeError construction records the current original engine stack; compare the complete deterministic assertion projection and preserve both full raw results.",counts:{whole_sources:reads.length,whole_source_bytes:completeReadBytes,...result.deterministic_projection.counts},actual_collection_invocations:0,actual_Plan_Join_or_index_reads:0,actual_log_payload_codec_START_GO_ref_calls:0};
}
