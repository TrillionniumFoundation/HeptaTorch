async function runTensor3908Saved188ReverseSource(replay,packet,readVerifiedRaw,capture){
"use strict";
const queue=[],batches=[];let timer=null;
function read(pin,label){
 return new Promise((resolve,reject)=>{
  queue.push({pin,label,resolve,reject});
  if(timer===null)timer=setTimeout(async()=>{
   timer=null;const batch=queue.splice(0),row={ordinal:batches.length,requested:batch.map(x=>({label:x.label,pin:x.pin})),completed:[]};batches.push(row);
   for(const item of batch.slice().reverse()){try{const raw=await readVerifiedRaw(item.pin,item.label);row.completed.push({label:item.label,pin:item.pin});item.resolve(raw);}catch(e){item.reject(e);}}
  },0);
 });
}
const result=await replay(packet,read,capture),raw=JSON.stringify(result,null,2)+"\n";
if(capture("complete-reverse-source-result-before-comparison",raw)!==undefined)throw Error("synchronous complete source capture required");
if(!batches.some(x=>x.requested.length>1)||!batches.every(x=>JSON.stringify(x.completed)===JSON.stringify(x.requested.slice().reverse())))throw Error("actual controlled reverse-completion source condition");
return{schema:"heptatorch.public.tensor3908.saved188-reverse-source-condition.v1",status:"PASS_REVERSE_COMPLETION_CONDITION_SOURCE_ONLY",complete_batches:batches,batch_count:batches.length,multiple_request_batches:batches.filter(x=>x.requested.length>1).length,complete_result:result,actual_payload_reads:0,actual_GO_or_START_created:false,actual_ZIP_inflations:0};
}
