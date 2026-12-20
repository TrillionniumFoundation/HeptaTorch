async function invokeFiniteF32Original32Once(tools,load,store,notify){
"use strict";
const ns="finiteF32Actual14",published=load(ns+":GOPublication"),ready=load("finiteF32Source14:Ready"),cache=load("finiteF32Source14:RawByBlob"),id=load(ns+":ExecutionId");
if(load(ns+":ActualInvocationDispatched"))throw Error("finite original comparison already dispatched; explicit recovery required");
if(!published?.published||!published.ref_verified)throw Error("finite Root GO must be durably published first");
const allowed=new Set(load(ns+":SourceLedger").map(x=>x.blob_sha)),sourceReads=[];
const invoke=new Function("return ("+cache[ready.complete_loader.blob_sha]+");")();
store(ns+":ActualInvocationDispatched",{execution_id:id,complete_root_GO:load(ns+":AuthorizationPin"),complete_fixed_input:load(ns+":ActualInputPin"),source_publication:published.commit});
const state={get:key=>load(key),set:(key,value)=>{
 store(key,value);
 if(key.startsWith("main3908-finite-F32/"+id+":publication:case-")&&value?.phase==="VERIFIED"){
  const ordinal=Number(key.slice(key.lastIndexOf("case-")+5));store(ns+":LastCaseStored",{ordinal,result:value.result});
  if(ordinal===0||ordinal===32||ordinal%4===3)notify({finite_F32_execution:id,complete_case_result_stored:ordinal,global_qualification:"HOLD"});
 }
}};
try{
 const result=await invoke(load(ns+":ActualInputRaw"),load(ns+":ActualInputPin"),{authorization:load(ns+":Authorization"),tools,state,readSource:async(pin,label)=>{
  if(!allowed.has(pin.blob_sha)||typeof cache[pin.blob_sha]!=="string")throw Error("fixed complete source allowlist "+label);
  sourceReads.push({label,pin});return cache[pin.blob_sha];
 }});
 store(ns+":ActualResult",result);store(ns+":ActualResultRaw",JSON.stringify(result,null,2)+"\n");store(ns+":ActualSourceReadLedger",sourceReads);
 return {status:result.status,source_reads:sourceReads.length,originals:result.actual_complete_original_files_restored,original_part_reads:result.actual_original_part_reads,terminal:result.complete_result.terminal,complete_terminal:result.complete_result.complete_terminal};
}catch(error){
 store(ns+":ActualInvocationThrown",{name:error.name,message:String(error),stack:error.stack,complete_source_reads:sourceReads,execution_id:id});
 throw error;
}
}
