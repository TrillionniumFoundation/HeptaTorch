async function replayTensor3908Saved188RootInvocation(packet,readRaw){
"use strict";
const rows=[],cache=new Map();
const identityRaw=await readRaw(packet.identity),U=new Function(identityRaw)(),utf8Raw=await readRaw(packet.utf8),UTF8=new Function(utf8Raw+";return createStrictUtf8();")(),gitRaw=await readRaw(packet.git_identity),G=new Function("return ("+gitRaw+");")()(UTF8);
async function checked(p){if(cache.has(p.blob_sha))return cache.get(p.blob_sha);const raw=await readRaw(p),id=U.identity(raw);if(typeof raw!=="string"||id.bytes!==p.bytes||id.sha256!==p.sha256||G.gitBlob(UTF8.encode(raw))!==p.blob_sha)throw Error("invoker replay complete source identity");cache.set(p.blob_sha,raw);rows.push({...p});return raw;}
await checked(packet.identity);await checked(packet.utf8);await checked(packet.git_identity);
const reviewerRaw=await checked(packet.reviewer),input=JSON.parse(await checked(packet.input)),expectedRaw=await checked(packet.expected_result),history=JSON.parse(await checked(packet.history));
const result=await new Function(reviewerRaw+";return reviewTensor3908Saved188RootInvocation;")()(input,checked),raw=JSON.stringify(result,null,2)+"\n";
if(raw!==expectedRaw)throw Error("entire invoker SOURCE review output differs");
const after=await checked(input.program);
if(after!==history.complete_after_source)throw Error("complete history source identity");
let forward=history.initial_failure.before_complete_source,reverse=after,checks=0;
for(const e of history.complete_sequential_edits){if(forward.slice(e.character_offset,e.character_offset+e.before.length)!==e.before)throw Error("complete source edit before");forward=forward.slice(0,e.character_offset)+e.after+forward.slice(e.character_offset+e.before.length);checks++;}
for(const e of [...history.complete_sequential_edits].reverse()){if(reverse.slice(e.character_offset,e.character_offset+e.after.length)!==e.after)throw Error("complete source edit inverse");reverse=reverse.slice(0,e.character_offset)+e.before+reverse.slice(e.character_offset+e.after.length);checks++;}
if(forward!==after||reverse!==history.initial_failure.before_complete_source)throw Error("complete source forward/inverse output");checks+=2;
return{schema:"heptatorch.public.tensor3908.root-invocation-fresh-replay.v1",status:"PASS_COMPLETE_SOURCE_AND_NON_NATIVE_REPLAY_ONLY",complete_expected_result:packet.expected_result,complete_result_identity:U.identity(raw),counts:{source_and_NON_NATIVE_checks:result.counts.checks,NON_NATIVE_cases:result.counts.NON_NATIVE_cases,exact_history_checks:checks,unique_complete_sources:rows.length,complete_source_bytes:rows.reduce((n,p)=>n+p.bytes,0)},complete_read_roster:rows,original_payload_reads:0,original_loader_calls:0,original_codec_calls:0,actual_GO_or_START_created:false,refs_changed:false};
}
