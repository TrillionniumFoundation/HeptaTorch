async function invokeFixed1071Window10Once(tools,load,store,notify) {
"use strict";
const ns="w10Actual22",cache=load("w10Actual22:SourceRawByBlob"),ready=load(ns+":SourceReady"),input=load(ns+":ActualInput"),published=load(ns+":GOPublication");
if(load(ns+":ActualInvocationDispatched")||load("FIXED1071_ACTUAL_WINDOW:10"))throw Error("actual window10 invocation already dispatched");
if(!published||published.published!==true||published.ref_verified!==true)throw Error("complete Root GO must be published before actual decoding");
const allowed=new Set(load(ns+":ActualPreparedSourceReadLedger").map(x=>x.blob_sha)),readRoster=[],loaderRaw=cache[ready.complete_unchanged_host_loader.blob_sha];
const invoke=new Function(loaderRaw+";return loadMain3908Fixed1071Host;")();
store(ns+":ActualInvocationDispatched",{phase:"ACTUAL_WINDOW10_DISPATCHED",source_publication:published.commit,complete_input:load(ns+":ActualInputPin"),complete_START:load(ns+":ExecutionStart")});
const io={tools,load,store:(key,value)=>{
 store(key,value);
 if(key==="FIXED1071_ACTUAL_WINDOW:10"&&value&&Array.isArray(value.completed_part_indexes)){
  const count=value.completed_part_indexes.length;
  if(count===0||count%3===0)notify({window:10,phase:value.status,complete_part_indexes:count});
 }
},read:async pin=>{
 if(!allowed.has(pin.blob_sha)||typeof cache[pin.blob_sha]!=="string")throw Error("immutable whole-source allowlist");
 readRoster.push(pin);return cache[pin.blob_sha];
}};
try{
 const result=await invoke(input,io,{execute_actual_window_bytes:true}),raw=JSON.stringify(result,null,2)+"\n";
 store(ns+":ActualOuter",result);store(ns+":ActualOuterRaw",raw);store(ns+":ActualSourceReadLedger",readRoster);
 return{status:result.complete_result.status,window:10,complete_result:result.complete_result,source_reads:readRoster.length};
}catch(error){
 store(ns+":ActualInvocationThrown",{name:error.name,message:String(error),stack:error.stack,source_reads:readRoster,window_guard:load("FIXED1071_ACTUAL_WINDOW:10")});
 throw error;
}
}
