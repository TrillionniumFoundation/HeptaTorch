async function invokeFixed1071Window6Once(tools,load,store,notify) {
"use strict";
const ns="fixed1071Window6Actual13",rn="fixed1071Window6Recovery13";
if(load(ns+":ActualInvocationDispatched")||load("FIXED1071_ACTUAL_WINDOW:6"))throw Error("actual window6 invocation already dispatched");
const ready=load(rn+":Ready"),cache=load(rn+":RawByBlob"),input=load(ns+":ActualInput"),published=load(ns+":GOPublication");
if(!published||published.published!==true||published.ref_verified!==true)throw Error("complete Root GO must be published before actual decoding");
const allowed=new Set(load(rn+":WholeSourceReadLedger").map(x=>x.blob_sha)),readRoster=[];
const loaderRaw=cache[ready.complete_original_loader.blob_sha],invoke=new Function(loaderRaw+";return loadMain3908Fixed1071Host;")();
store(ns+":ActualInvocationDispatched",{phase:"ACTUAL_WINDOW6_DISPATCHED",source_publication:published.commit,complete_input:load(ns+":ActualInputPin"),complete_START:load(ns+":ExecutionStart")});
const io={tools,load,store:(key,value)=>{
 store(key,value);
 if(key==="FIXED1071_ACTUAL_WINDOW:6"&&value&&Array.isArray(value.completed_part_indexes)){
  const count=value.completed_part_indexes.length;
  if(count===0||count%6===0)notify({window:6,phase:value.status,complete_part_indexes:count});
 }
},read:async pin=>{
 if(!allowed.has(pin.blob_sha)||typeof cache[pin.blob_sha]!=="string")throw Error("immutable whole-source allowlist");
 readRoster.push(pin);return cache[pin.blob_sha];
}};
try{
 const result=await invoke(input,io,{execute_actual_window_bytes:true});
 const raw=JSON.stringify(result,null,2)+"\n";
 store(ns+":ActualOuter",result);store(ns+":ActualOuterRaw",raw);store(ns+":ActualSourceReadLedger",readRoster);
 return {status:result.complete_result.status,window:6,complete_result:result.complete_result,source_reads:readRoster.length};
}catch(error){
 store(ns+":ActualInvocationThrown",{name:error.name,message:String(error),stack:error.stack,source_reads:readRoster,window_guard:load("FIXED1071_ACTUAL_WINDOW:6")});
 throw error;
}
}
