async function replayMain3908DivisionReverseCompletions(packet,loaderSource,completeSourceByBlob,expectedRaw,U){
"use strict";
const batches=[],captures=[],pending=[];let scheduled=false,readOrdinal=0;
function flush(){scheduled=false;const batch=pending.splice(0),requested=batch.map(x=>x.ordinal),completed=[];
 for(const item of [...batch].reverse()){completed.push(item.ordinal);item.resolve(item.raw);}
 batches.push({requested,completed});}
function read(blob){const raw=completeSourceByBlob[blob];if(typeof raw!=="string")throw Error("complete source cache missing "+blob);
 const ordinal=readOrdinal++;return new Promise(resolve=>{pending.push({ordinal,raw,resolve});if(!scheduled){scheduled=true;setTimeout(flush,0);}});}
const replay=new Function("return ("+loaderSource+");")();
const result=await replay(packet,read,event=>{if(event.phase==="generated-before-comparison")captures.push({stage:event.stage,complete_raw:event.complete_raw,identity:event.identity});});
const raw=JSON.stringify(result,null,2)+"\n";
const output={schema:"heptatorch.public.tensor-main3908.division-reverse-completion-control.v1",status:"SOURCE_REPLAY_RESULT_CAPTURED_BEFORE_EQUALITY",complete_actual_replay_result:raw,complete_expected_replay_result:expectedRaw,complete_batches:batches,generated_stage_identities:captures.map(r=>({stage:r.stage,identity:r.identity})),every_generated_raw_captured_before_comparison:true,read_only:true,native_executed:false,whole_byte_equal:raw===expectedRaw,reads:readOrdinal};
return output;
}