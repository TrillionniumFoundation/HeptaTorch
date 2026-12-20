async function controlSquareReplayReverseCompletion(input,readCompleteSource,onEvent){
"use strict";
const U=new Function(input.packet.complete_identity_source)(),checks=[],requests=[],batches=[],captures=[];let queue=[],scheduled=false;
function need(x,label){if(!x)throw Error(label);checks.push({label,pass:true});}
need(typeof readCompleteSource==="function","only already read full immutable source text callback");
need(U.identity(input.replay_source).sha256==="871d99c4e50868a6361957d360aed6b8280b5af76190e781b3b4fad7bbdb6df3","exact reserved-slot production source replayer");
need(U.identity(input.expected).sha256==="e94b2de73654b15695fad7a70384f297386d053fdda2f06e3fb07eb33d1163ae","complete prior fresh source replay result");
function read(sha){const ordinal=requests.length;requests.push({ordinal,blob_sha:sha});const raw=readCompleteSource(sha);need(typeof raw==="string","complete saved source "+ordinal);
 return new Promise((resolve,reject)=>{queue.push({ordinal,sha,raw,resolve,reject});if(!scheduled){scheduled=true;Promise.resolve().then(()=>{scheduled=false;const rows=queue;queue=[];const order=[];for(const r of rows.slice().reverse()){order.push({ordinal:r.ordinal,blob_sha:r.sha});r.resolve(r.raw);}batches.push({request_order:rows.map(r=>({ordinal:r.ordinal,blob_sha:r.sha})),actual_resolution_order:order});});}});
}
function capture(e){if(e.phase==="generated-before-comparison"){captures.push({stage:e.stage,identity:e.identity});if(onEvent){const x=onEvent(e);need(x===undefined,"complete generated capture returns undefined");}}}
const replay=new Function("return ("+input.replay_source+");")(),out=await replay(input.packet,read,capture),raw=JSON.stringify(out)+"\n";
if(onEvent){const x=onEvent({phase:"reverse-completion-result-before-comparison",complete_raw:raw,identity:U.identity(raw)});need(x===undefined,"whole reverse result callback returns undefined");}
need(raw===input.expected,"entire source replay remains byte identical under forced reverse completion");
need(batches.some(b=>b.request_order.length>=6),"at least one six-member concurrent batch is actually reversed");
for(let i=0;i<batches.length;i++)need(JSON.stringify(batches[i].actual_resolution_order)===JSON.stringify(batches[i].request_order.slice().reverse()),"full reverse resolution batch "+i);
need(out.complete_replay_checks.length===233&&out.complete_read_roster.length===67,"all checks and source rows retained without sorting");
return {schema:"heptatorch.public.tensor-main3908.square-source-replay-reverse-completion.v1",
status:"PASS_SOURCE_ONLY_DETERMINISTIC_COMPLETION_CONTROL",
complete_checks:checks,complete_requests:requests,complete_resolution_batches:batches,
complete_generated_captures:captures,whole_result_identity:U.identity(raw),
expected_whole_result_identity:U.identity(input.expected),
actual_native_executed:false,actual_payloads_read:false,only_already_read_immutable_source_bytes:true};
}