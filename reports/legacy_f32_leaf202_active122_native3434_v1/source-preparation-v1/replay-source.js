async function replayActive122Production(packet,readBlob) {
 const U=new Function(packet.complete_identity_source)(),same=(a,b)=>JSON.stringify(a)===JSON.stringify(b);
 const inputs={},readbacks=[],support={};
 for(const dep of packet.complete_immutable_dependencies){
  const raw=await readBlob(dep.blob),fact=U.identity(raw);
  if(typeof raw!=="string"||fact.bytes!==dep.bytes||fact.sha256!==dep.sha256)throw Error("whole fixed input "+dep.name);
  readbacks.push({name:dep.name,blob:dep.blob,...fact,complete_read:true});
  if(dep.name.startsWith("support:"))support[dep.path]=raw;
  else inputs[dep.name]=["current22Cases","current22Torch"].includes(dep.name)?raw:JSON.parse(raw);
 }
 inputs.support=support;
 if(Object.keys(inputs).length!==9||Object.keys(support).length!==4)throw Error("exact complete input census");
 const review=new Function("return ("+packet.complete_review_program+");")();
 const result=review(packet,inputs,U.identity),raw=JSON.stringify(result,null,2)+"\n";
 const expected=await readBlob(packet.complete_author_review.blob),fact=U.identity(expected);
 if(!same(fact,{bytes:packet.complete_author_review.bytes,sha256:packet.complete_author_review.sha256})||expected!==raw)
  throw Error("whole author result must equal independent complete replay");
 return {schema:"heptatorch.legacy202-active122.production-full-replay-receipt.v1",status:"PASS_COMPLETE_FRESH_INPUT_SOURCE_REPLAY_ONLY",
 complete_input_readbacks:readbacks,complete_source_review:result,complete_source_review_identity:U.identity(raw),
 complete_author_report_equal:true,source_report_part_bytes_redecoded:false,
 Python_executed:false,HIA_executed:false,native_executed:false,Torch_executed:false,compiler_executed:false,qualification:"HOLD"};
}