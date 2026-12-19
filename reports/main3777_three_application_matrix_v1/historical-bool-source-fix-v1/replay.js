async function replayCurrent3777BoolHistoricalCheckoutRepair(packet,readBlobRawString) {
 "use strict";
 const need=(v,label)=>{if(!v)throw Error(label);};
 need(packet&&packet.schema==="heptatorch.main3777-bool25.historical-checkout-replay-inputs.v1"&&typeof readBlobRawString==="function","complete immutable replay inputs");
 const rawIdentity=await readBlobRawString(packet.identity.blob_sha),U=new Function(rawIdentity)(),reads=[];
 async function read(pin,label,provided){
  const raw=provided===undefined?await readBlobRawString(pin.blob_sha||pin.blob):provided,got=U.identity(raw);
  need(typeof raw==="string"&&got.bytes===pin.bytes&&got.sha256===pin.sha256,"entire immutable replay dependency "+label);
  reads.push({role:label,blob_sha:pin.blob_sha||pin.blob,bytes:pin.bytes,sha256:pin.sha256});
  return raw;
 }
 await read(packet.identity,"identity",rawIdentity);
 const code=await read(packet.builder,"source_builder"),inputRaw=await read(packet.input,"complete_source_input"),expected=await read(packet.generation_result,"complete_expected_generation");
 const build=new Function("return ("+code+");")()().build,I=JSON.parse(inputRaw),generated=build(I,U),generatedRaw=JSON.stringify(generated,null,2)+"\n";
 need(generatedRaw===expected,"whole1162 generation result reproduces byte for byte");
 const consumerCode=await read(packet.consumer_reviewer,"consumer_reviewer"),consumerInput=JSON.parse(await read(packet.consumer_input,"all27_complete_consumer_sources")),consumerExpected=await read(packet.consumer_result,"complete_expected_consumer_result");
 const review=new Function("return ("+consumerCode+");")(),consumer=review(I,generated,consumerInput,U);
 need(JSON.stringify(consumer,null,2)+"\n"===consumerExpected,"whole109 finite consumer result reproduces byte for byte");
 need(packet.production.length===5&&new Set(packet.production.map(r=>r.path)).size===5,"exact five production outputs");
 const outputs=[];
 for(const row of packet.production){
  const raw=await read(row,"production:"+row.path);
  need(Object.hasOwn(generated.complete_files,row.path)&&raw===generated.complete_files[row.path],"entire actual production output "+row.path);
  outputs.push({path:row.path,blob_sha:row.blob_sha||row.blob,bytes:row.bytes,sha256:row.sha256});
 }
 return{schema:"heptatorch.main3777-bool25.complete-historical-checkout-replay.v1",status:"PASS_COMPLETE_SOURCE_REPAIR_AND_OUTPUT_READBACK_ONLY",complete_immutable_readbacks:reads,complete_generation:generated,complete_finite_consumer_review:consumer,complete_published_output_blobs:outputs,complete_generation_byte_identical:true,complete_consumer_review_byte_identical:true,Python_executed:false,HIA_executed:false,native_executed:false,Torch_executed:false,workflow_dispatched:false,refs_written:false,original_failure_reclassified:false,qualification:"SOURCE_READY_ACTUAL_MATRIX_PENDING"};
}