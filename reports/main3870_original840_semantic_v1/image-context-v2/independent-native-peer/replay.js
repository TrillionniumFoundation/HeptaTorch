async function replayWide840IndependentPhysicalPeer(recipeRaw,readBlobRaw){
"use strict";
const recipe=JSON.parse(recipeRaw),U=new Function(recipe.complete_utilities.identity.raw)(),UTF8=new Function(recipe.complete_utilities.utf8.raw+"\nreturn createStrictUtf8;")()(),Git=new Function("return ("+recipe.complete_utilities.git_identity.raw+");")()(UTF8),reads=[],cache=new Map();
function need(v,m){if(!v)throw Error("independent physical peer replay: "+m);}
function check(raw,p,label){need(typeof raw==="string","whole text "+label);const q=U.identity(raw);need(q.bytes===p.bytes&&q.sha256===p.sha256&&Git.gitBlob(U.utf8(raw))===p.blob_sha,"whole pinned text "+label);return raw;}
for(const [name,row]of Object.entries(recipe.complete_utilities))check(row.raw,row.pin,name);
need(recipe.schema==="heptatorch.main3870.image-boundary.independent-peer-input.v1"&&recipe.actual_context_reads_authorized===false&&recipe.actual_STARTs_authorized===false,"source-only fixed peer recipe");
async function read(p,label){if(cache.has(p.blob_sha))return check(cache.get(p.blob_sha),p,label);const raw=check(await readBlobRaw(p.blob_sha),p,label);cache.set(p.blob_sha,raw);reads.push({label,...p});return raw;}
const readyRaw=await read(recipe.subject_ready,"subject Ready"),rosterRaw=await read(recipe.subject_roster,"subject source roster"),ready=JSON.parse(readyRaw),roster=JSON.parse(rosterRaw),raws={};
for(const row of roster.files)raws[row.blob_sha]=await read(row,row.path);
for(const row of recipe.additional_source_pins)raws[row.blob_sha]=await read(row,row.key);
const sourceReplayRaw=raws[ready.complete_source_replay.blob_sha];
need(typeof sourceReplayRaw==="string","source-only replay program present in reviewed roster");
const sourceReplay=new Function(sourceReplayRaw+"\nreturn replayWide840ImageBoundarySource;")();
const replay=await sourceReplay(ready,async sha=>{need(cache.has(sha),"source-only replay cannot read outside fixed source cache");return cache.get(sha);});
const replayRaw=JSON.stringify(replay,null,2)+"\n";
need(replayRaw===raws[recipe.expected_source_replay.blob_sha],"complete source-only replay byte-equal");
const program=await read(recipe.peer_program,"independent finite peer program"),review=new Function(program+"\nreturn reviewWide840LegacyCurrentPhysicalBoundary;")();
const result=review({ready_pin:recipe.subject_ready,roster_pin:recipe.subject_roster,ready_raw:readyRaw,roster_raw:rosterRaw,complete_raws:raws,additional_source_pins:recipe.additional_source_pins,independent_source_replay_raw:replayRaw});
const raw=JSON.stringify(result,null,2)+"\n";
need(raw===await read(recipe.expected_peer_result,"complete expected independent peer"),"entire independent peer result reproduced byte for byte");
return{schema:"heptatorch.main3870.image-boundary.independent-peer-replay.v1",status:"PASS_COMPLETE_SOURCE_ONLY_PEER_REPLAY",complete_read_roster:reads,complete_read_count:reads.length,complete_read_bytes:reads.reduce((n,x)=>n+x.bytes,0),complete_source_replay:U.identity(replayRaw),complete_peer_result:U.identity(raw),finite_peer_checks:result.checks,original_source_checks:replay.source_checks,original_helper_checks:replay.helper_checks,original_refusals:replay.required_field_refusals,entire_source_and_peer_results_equal:true,actual_STARTs:0,actual_context_reads:0,actual_original840_decoder_calls:0,new_native_or_Torch_executions:0,reference_writes:0};
}
