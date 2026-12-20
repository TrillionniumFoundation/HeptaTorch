async function replaySubComponentCompletionSchedule(loaderRaw,packet,readBlobRawString,order,onEvent){
"use strict";
if(!["forward","reverse"].includes(order))throw Error("exact completion schedule");
if(typeof readBlobRawString!=="function")throw Error("whole original source reader");
const batches=[];let pending=[],scheduled=false,serial=0;
function wrapped(sha){
return new Promise((resolve,reject)=>{
pending.push({sha,resolve,reject});
if(!scheduled){scheduled=true;setTimeout(()=>{void flush();},0);}
});
}
async function flush(){
const batch=pending;pending=[];scheduled=false;
const ordinal=serial++;
const row={ordinal,complete_requested_blobs:batch.map(x=>x.sha),complete_resolved_blobs:[],complete_resolution_ordinals:[],all_original_raw_reads_complete:false};
batches.push(row);
const settled=await Promise.allSettled(batch.map(x=>readBlobRawString(x.sha)));
row.all_original_raw_reads_complete=settled.every(x=>x.status==="fulfilled"&&typeof x.value==="string");
const indices=batch.map((_,i)=>i);if(order==="reverse")indices.reverse();
for(const index of indices){
row.complete_resolved_blobs.push(batch[index].sha);row.complete_resolution_ordinals.push(index);
const item=settled[index];if(item.status==="fulfilled")batch[index].resolve(item.value);else batch[index].reject(item.reason);
}
}
const result=await new Function("return ("+loaderRaw+");")()(packet,wrapped,onEvent);
if(pending.length!==0||scheduled||batches.some(x=>!x.all_original_raw_reads_complete))throw Error("all scheduled original source reads must be complete");
for(const row of batches){
const expected=row.complete_requested_blobs.map((_,i)=>i);if(order==="reverse")expected.reverse();
if(JSON.stringify(row.complete_resolution_ordinals)!==JSON.stringify(expected))throw Error("actual callback completion order");
}
return {schema:"heptatorch.sub.component-source-completion-schedule.v1",order,complete_callback_batches:batches,complete_replay_result:result,
scope:{all_source_bytes_original:true,loader_predicates_executed:true,completion_order_control_only:true,original_checks_sorted:false,original_checks_deleted:false,Python_execution:false,native_execution:false,Torch_execution:false,refs_written:false}};
}