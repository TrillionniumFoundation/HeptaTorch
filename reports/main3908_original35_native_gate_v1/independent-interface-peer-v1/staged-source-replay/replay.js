async function replayOriginal35IndependentSourceStages(input,io){
 const cache=new Map(),reads=[];
 async function raw(pin){if(cache.has(pin.blob_sha))return cache.get(pin.blob_sha);const value=await io.read_complete(pin);if(typeof value!=="string")throw Error("complete source raw absent "+pin.blob_sha);cache.set(pin.blob_sha,value);return value;}
 const identityRaw=await raw(input.identity),gitRaw=await raw(input.git),U=new Function(identityRaw)(),G=new Function("return ("+gitRaw+");")();
 async function checked(pin){const value=await raw(pin),actual=U.identity(value);if(actual.bytes!==pin.bytes||actual.sha256!==pin.sha256||G(value,U)!==pin.blob_sha)throw Error("whole source identity "+pin.blob_sha);if(!reads.some(x=>x.blob_sha===pin.blob_sha))reads.push({blob_sha:pin.blob_sha,...actual});return value;}
 await checked(input.identity);await checked(input.git);
 const results=[],inputs={};
 for(const stage of input.stages){
  for(const p of stage.pins)await checked(p);
  const find=name=>stage.pins.find(p=>p.path.split("/").pop()===name);
  const originalInput=JSON.parse(await checked(find(stage.input))),program=await checked(find("review.js")),expected=await checked(find(stage.result));
  inputs[stage.name]=originalInput;
  const fn=new Function("return ("+program+");")();
  const actual=stage.name==="receipt-v5"?fn(inputs["receipt-v3"],originalInput,U,x=>G(x,U)):fn(originalInput,U,x=>G(x,U));
  const actualRaw=JSON.stringify(actual,null,2)+"\n";
  if(actualRaw!==expected)throw Error("complete independent stage differs "+stage.name);
  results.push({name:stage.name,status:actual.status,checks:actual.check_count===undefined?actual.checks:actual.check_count,complete_result_identity:U.identity(actualRaw),complete_result_blob:find(stage.result).blob_sha,byte_equal:true});
 }
 if(results.map(x=>x.checks).join(",")!=="137,215,53,45")throw Error("exact independent stage population");
 return {schema:"heptatorch.original35.native-interface-peer.staged-source-replay.v1",status:"PASS_COMPLETE_FINITE_SOURCE_STAGE_REPLAY_ONLY",complete_read_roster:reads,complete_stages:results,source_checks:450,scope:input.scope,original_blocker_preserved:true,complete_single_expression_repair_reviewed:true,old402_actual_status_not_inferred:true,final_native_entry_review_pending:true,Python_executed:false,native_or_Torch_executed:false,original_job_log_read:false,archive_or_stream_decoded:false};
}