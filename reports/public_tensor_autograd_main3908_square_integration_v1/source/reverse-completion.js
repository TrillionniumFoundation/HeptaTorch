async function replaySquareWithReverseReadCompletion(replay,packet,readRaw,capture,U){
"use strict";
const pending=[],batches=[];let scheduled=false,requestOrdinal=0;
function schedule(){if(!scheduled){scheduled=true;setTimeout(()=>{drain().catch(error=>{for(const row of pending.splice(0))row.reject(error);});},0);}}
async function drain(){
 const items=pending.splice(0),batch=batches.length;
 const outcomes=await Promise.allSettled(items.map(row=>readRaw(row.sha,row.label,row.pin)));
 const record={batch,requested:items.map(row=>({ordinal:row.ordinal,label:row.label,blob_sha:row.sha,bytes:row.pin.bytes,sha256:row.pin.sha256})),completion_order:[],complete_responses:outcomes.map((r,i)=>({request_ordinal:items[i].ordinal,status:r.status,raw_identity:r.status==="fulfilled"?U.identity(r.value):null,error:r.status==="rejected"?String(r.reason):null}))};
 batches.push(record);scheduled=false;
 for(let i=items.length-1;i>=0;i--){record.completion_order.push(items[i].ordinal);if(outcomes[i].status==="fulfilled")items[i].resolve(outcomes[i].value);else items[i].reject(outcomes[i].reason);}
 if(pending.length)schedule();
}
const controlled=(sha,label,pin)=>new Promise((resolve,reject)=>{pending.push({sha,label,pin,resolve,reject,ordinal:requestOrdinal++});schedule();});
const result=await replay(packet,controlled,capture);
const expected=batches.every(row=>JSON.stringify(row.completion_order)===JSON.stringify(row.requested.map(x=>x.ordinal).reverse()));
if(!expected)throw Error("exact reverse completion condition did not hold");
return {schema:"heptatorch.square.whole-replay-reverse-completion-condition.v1",status:"PASS_EXACT_REVERSE_READ_COMPLETION_SOURCE_ONLY",complete_batches:batches,unique_read_requests:requestOrdinal,multiple_request_batches:batches.filter(b=>b.requested.length>1).length,all_request_batches_released_in_exact_reverse_order:expected,complete_replay_result:result,scope:{complete_source_only:true,actual_payload_or_log_read:false,Python_executed:false,native_executed:false,Torch_executed:false,START_created:false,refs_written:false}};
}