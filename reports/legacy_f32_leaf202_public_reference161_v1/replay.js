async function replayCanonical91Owned141Preparation(packet, readBlobRaw, identity) {
  const need=(x,m)=>{if(!x)throw Error("canonical91 preparation replay: "+m);},eq=(a,b)=>JSON.stringify(a)===JSON.stringify(b);
  need(packet.schema==="heptatorch.current3434.canonical91-owned141.complete-preparation-package.v1","exact preparation package");
  need(typeof readBlobRaw==="function"&&typeof identity==="function","explicit read-only blob loader and trusted identity");
  const receipts=[],inputs={};
  const keys=["sourceEvidenceRaw","originalInputRaw","runnerBuilderCode","runnerAssemblyRaw","inputBuilderCode","inputAssemblyRaw","newInputRaw","planCode","exerciseCode","wireEncoderCode","executionWrapperCode"];
  need(eq(Object.keys(packet.replay_inputs),keys),"exact complete11 source review inputs");
  for(const key of keys){
    const pin=packet.replay_inputs[key],raw=await readBlobRaw(pin.blob);
    need(typeof raw==="string"&&eq(identity(raw),{bytes:pin.bytes,sha256:pin.sha256}),"entire immutable input "+key);
    inputs[key]=raw;receipts.push({key,blob:pin.blob,...identity(raw)});
  }
  const reviewRaw=await readBlobRaw(packet.source_reviewer.blob);
  need(eq(identity(reviewRaw),{bytes:packet.source_reviewer.bytes,sha256:packet.source_reviewer.sha256}),"whole complete source reviewer");
  const review=new Function("return ("+reviewRaw+");")(),result=review(inputs,identity),serialized=JSON.stringify(result);
  const originalResult=await readBlobRaw(packet.source_review_result.blob);
  need(serialized===originalResult&&eq(identity(serialized),{bytes:packet.source_review_result.bytes,sha256:packet.source_review_result.sha256}),"entire independently reexecuted source result equals frozen author result");
  return {schema:"heptatorch.current3434.canonical91-owned141.source-replay-receipt.v1",status:"PASS_WHOLE_PREPARATION_REPLAY_NO_HIA_EXECUTION",complete_input_readbacks:receipts,source_reviewer:packet.source_reviewer,complete_result:result,result_identity:identity(serialized),HIA_VM_executed:false,native_executed:false,Torch_executed:false,qualification:"HOLD"};
}