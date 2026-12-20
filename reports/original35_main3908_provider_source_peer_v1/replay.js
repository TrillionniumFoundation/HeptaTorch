async function replayOriginal35ProviderSourcePeer(ready,readBlobRaw,onEvent){
 "use strict";
 const U=new Function(ready.complete_identity_source)();
 const same=(a,b)=>JSON.stringify(a)===JSON.stringify(b),reads=[];
 function need(v,m){if(!v)throw Error("original35 provider fresh replay: "+m);}
 async function batch(rows){
  const all=await Promise.allSettled(rows.map(async row=>{
   const raw=await readBlobRaw(row.pin.blob);
   need(typeof raw==="string"&&same(U.identity(raw),{bytes:row.pin.bytes,sha256:row.pin.sha256}),"entire fixed remote input "+row.role);
   return raw;
  }));
  const result=[];
  for(let i=0;i<rows.length;i++){
   const r=all[i];if(r.status!=="fulfilled")throw r.reason;
   reads.push({role:rows[i].role,...rows[i].pin});result.push(r.value);
  }
  if(onEvent)await onEvent({stage:"whole_source_batch_read",complete_requested_roles:rows.map(x=>x.role),complete_read_count:reads.length});
  return result;
 }
 need(ready.schema==="heptatorch.main3908.original35.provider-source-peer-ready.v1","exact Ready schema");
 const [programRaw,mapRaw,expectedRaw]=await batch([
  {role:"complete_reviewer",pin:ready.reviewer},{role:"complete_input_map",pin:ready.complete_input_map},{role:"complete_expected_result",pin:ready.complete_result}
 ]);
 const map=JSON.parse(mapRaw);
 need(map.schema==="heptatorch.main3908.original35.provider-source-peer-input-map.v1"&&map.complete_input_count===18&&map.ordered_complete_inputs.length===18,"entire fixed source input population");
 const rows=map.ordered_complete_inputs.map(({role,...pin})=>({role,pin})),raws=await batch(rows);
 const input={schema:map.input_schema,complete_documents:Object.fromEntries(rows.map((r,i)=>[r.role,{pin:r.pin,raw:raws[i]}])),scope:map.scope};
 const review=new Function(programRaw+"\nreturn reviewOriginal35Main3908Provider;")(),result=review(input,U),actualRaw=JSON.stringify(result,null,2)+"\n";
 need(actualRaw===expectedRaw,"entire594 independent source result exactly equals its original complete frozen bytes");
 return {schema:"heptatorch.main3908.original35.provider-source-peer-fresh-replay.v1",status:"PASS_ALL_WHOLE_SOURCE_INPUTS_AND_COMPLETE_PEER_RESULT_EXACT",
 complete_read_roster:reads,complete_remote_reads:reads.length,complete_fixed_source_inputs:18,complete_fixed_source_bytes:map.complete_input_bytes,
 complete_result:result,complete_result_identity:U.identity(actualRaw),actual_Python_compilation_or_execution:false,native_or_Torch_started:false,
 actual_candidate_workspace_admitted:false,refs_modified:false};
}