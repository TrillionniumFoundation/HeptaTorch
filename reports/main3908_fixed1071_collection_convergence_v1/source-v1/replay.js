async function replayMain3908Fixed1071CollectionSource(input,readWhole){
"use strict";
const reads=[],cache=new Map();
function need(v,s){if(!v)throw Error("collection complete SOURCE replay: "+s);}
need(input&&input.schema==="heptatorch.main3908.fixed1071.collection-convergence-source-replay-input.v1"&&typeof readWhole==="function","fixed SOURCE replay input");
async function initial(p,role){const raw=await readWhole(p,role);need(typeof raw==="string","whole SOURCE text "+role);cache.set(p.blob_sha,raw);reads.push({role,pin:p});return raw;}
const uRaw=await initial(input.utilities.identity,"identity"),tRaw=await initial(input.utilities.utf8,"utf8"),gRaw=await initial(input.utilities.git,"git"),jRaw=await initial(input.utilities.json,"json");
const U=new Function(uRaw)(),UTF8=new Function(tRaw+";return createStrictUtf8();")(),Git=new Function(gRaw+";return createReceiptGitBlobIdentity;")()(UTF8),J=new Function(jRaw)();
function verify(raw,p){const id=U.identity(raw);need(id.bytes===p.bytes&&id.sha256===p.sha256&&Git.gitBlob(UTF8.encode(raw))===p.blob_sha,"complete immutable whole SOURCE identity");return raw;}
for(const[name,raw]of [["identity",uRaw],["utf8",tRaw],["git",gRaw],["json",jRaw]])verify(raw,input.utilities[name]);
async function get(p,role){if(cache.has(p.blob_sha))return verify(cache.get(p.blob_sha),p);return verify(await initial(p,role),p);}
const mapRaw=await get(input.complete_input_map,"complete-input-map"),map=J(mapRaw).value;
need(map.schema==="heptatorch.main3908.fixed1071.collection-convergence-source-replay-map.v1"&&map.actual_collection_join_enabled===false,"exact finite SOURCE map");
const reviewerRaw=await get(input.complete_reviewer,"reviewer");
need(JSON.stringify(map.complete_reviewer)===JSON.stringify(input.complete_reviewer),"one complete reviewer identity");
const rows=[];
for(const row of map.complete_sources)rows.push({role:row.role,pin:row.pin,complete_raw:await get(row.pin,row.role)});
const review=new Function(reviewerRaw+";return reviewMain3908Fixed1071CollectionSource;")();
const result=await review({schema:"heptatorch.main3908.fixed1071.collection-convergence-complete-source-review-input.v1",complete_sources:rows},U,UTF8,Git,J);
const resultRaw=JSON.stringify(result)+"\n",expectedRaw=await get(input.complete_expected_result,"complete-expected-source-result");
need(resultRaw===expectedRaw,"entire finite SOURCE output byte equality");
need(result.actual_original_Plan_admit_calls===0&&result.actual_original_CollectionJoin_calls===0&&result.actual_payload_reads===0&&result.original_job_log_API_calls===0&&result.archive_or_stream_decodes===0,"SOURCE replay never invokes actual collection or decoder");
return{schema:"heptatorch.main3908.fixed1071.collection-convergence-complete-source-replay.v1",status:"PASS_WHOLE_SOURCE_REPLAY_ONLY",complete_reviewer:input.complete_reviewer,complete_input_map:input.complete_input_map,complete_expected_result:input.complete_expected_result,complete_result_identity:{blob_sha:Git.gitBlob(UTF8.encode(resultRaw)),...U.identity(resultRaw)},complete_result_raw:resultRaw,complete_unique_source_reads:reads,unique_source_callback_reads:reads.length,source_checks:result.checks,NON_NATIVE_controls:result.NON_NATIVE_controls,complete_result_byte_equal:true,actual_Plan_admit_calls:0,actual_CollectionJoin_calls:0,actual_payload_reads:0,original_job_log_API_calls:0,archive_or_stream_decodes:0,Git_CREATES:0,refs_written:false,native_or_Torch_executed:false,whole_project_status:"HOLD"};
}
