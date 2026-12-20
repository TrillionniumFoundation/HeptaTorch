async function replayTensor3908IndependentBatchSource(input,readWhole){
"use strict";
if(!input||input.schema!=="heptatorch.public.tensor3908.independent-batch-source-replay-input.v1"||typeof readWhole!=="function")throw Error("fixed complete SOURCE replay interface");
const p=input.utilities,initial=await Promise.all([readWhole(p.identity.blob_sha),readWhole(p.utf8.blob_sha),readWhole(p.git.blob_sha)]);
const U=new Function(initial[0])(),T=new Function(initial[1]+";return createStrictUtf8();")(),G=new Function(initial[2]+";return createReceiptGitBlobIdentity;")()(T);
const reads=[],cache=new Map();
function exact(raw,p,label){const q=U.identity(raw);if(typeof raw!=="string"||q.bytes!==p.bytes||q.sha256!==p.sha256||G.gitBlob(T.encode(raw))!==p.blob_sha)throw Error("whole SOURCE replay identity: "+label);}
for(let i=0;i<3;i++){const pin=[p.identity,p.utf8,p.git][i];exact(initial[i],pin,"utility"+i);cache.set(pin.blob_sha,initial[i]);reads.push({role:"utility"+i,blob_sha:pin.blob_sha,bytes:pin.bytes,sha256:pin.sha256});}
const allowed=new Map(input.complete_allowed_SOURCE_reads.map(row=>[row.blob_sha,row]));
for(const row of [input.reviewer,input.review_input,input.complete_expected_result,...Object.values(p)])allowed.set(row.blob_sha,row);
async function get(sha){const pin=allowed.get(sha);if(!pin)throw Error("unlisted SOURCE identity; actual payload prohibited");if(cache.has(sha))return cache.get(sha);const raw=await readWhole(sha);exact(raw,pin,sha);cache.set(sha,raw);reads.push({role:"complete-source",blob_sha:sha,bytes:pin.bytes,sha256:pin.sha256});return raw;}
const reviewerRaw=await get(input.reviewer.blob_sha),reviewInputRaw=await get(input.review_input.blob_sha),expected=await get(input.complete_expected_result.blob_sha),jraw=await get(p.json.blob_sha),J=new Function(jraw)(),parsed=J(reviewInputRaw);
if(!parsed.stats.complete_parse||!parsed.stats.duplicate_keys_rejected||!parsed.stats.all_unsafe_numeric_lexemes_preserved)throw Error("lossless fixed SOURCE review input");
const result=await new Function(reviewerRaw+";return reviewTensor3908IndependentBatchSource;")()(parsed.value,get);
const raw=JSON.stringify(result,null,2)+"\n";exact(raw,input.complete_expected_result,"entire final SOURCE result");
if(raw!==expected||result.status!=="PASS_COMPLETE_INDEPENDENT_BATCH_SOURCE_ONLY"||result.non_native_control_check_count!==144||result.non_native_control_case_count!==49||result.actual_saved_ZIP_reads!==0||result.actual_member_decodes!==0||result.actual_GO_or_START!==0||result.actual_blob_CREATES!==0||result.ref_writes!==0)throw Error("complete final SOURCE outcome or execution boundary");
return{schema:"heptatorch.public.tensor3908.independent-batch-source-fresh-replay.v1",status:"PASS_COMPLETE_BYTE_EQUAL_SOURCE_REPLAY_ONLY",complete_result_identity:input.complete_expected_result,complete_result:result,complete_fresh_reads:reads,unique_fresh_reads:reads.length,complete_fresh_read_bytes:reads.reduce((n,p)=>n+p.bytes,0),actual_saved_ZIP_reads:0,actual_member_decodes:0,actual_GO_or_START:0,actual_blob_CREATES:0,native_or_Torch_executed:false,ref_writes:0,old_g16_244:"UNKNOWN",public_tensor_qualified:false};
}
