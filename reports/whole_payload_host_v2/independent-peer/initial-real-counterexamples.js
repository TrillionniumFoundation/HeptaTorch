async function runHostV2PeerCounterexamples(input) {
 "use strict";
 const identity=Function(input.dependencies.identity.source)().identity;
 const codec=Function(input.dependencies.codec.source)();
 const parseJSON=Function(input.dependencies.lossless_json.source)();
 const stream=Function(input.streamingSource+";return createStreamingSHA256;")()();
 const factory=Function(input.receiverSource+";return createBoundedBundleReceiver;")();
 const make=()=>factory(identity,codec,parseJSON,stream);
 const receiver=make(),binding=input.binding;
 const common={profile:"short32v2",contractRaw:input.contractRaw,run:input.run,binding};
 const prep=receiver.receivePreparation({...common,job:input.prepareJob,artifact:input.prepareArtifact,log:input.prepareLog});
 const part=receiver.receivePart({...common,manifestRaw:prep.manifest.raw,index:0,job:input.partJob,artifact:input.partArtifact,log:input.partLog});
 const file=prep.manifest.value.complete_payload.files.find(f=>f.identity.bytes>0&&f.bundle_offset+f.identity.bytes<=1048576);
 if(!file)throw Error("actual complete file in actual part0");
 const args={profile:"short32v2",contractRaw:input.contractRaw,manifestRaw:prep.manifest.raw,binding,path:file.path};
 const good=await receiver.readCompleteFile({...args,getPart:async i=>{if(i!==0)throw Error("only actualpart0");return part;}});
 const controls=[];
 async function one(name,run){try{const result=await run();controls.push({name,rejected:false,result});}catch(e){controls.push({name,rejected:true,message:String(e.message)});}}
 const edits=[
 ["missing_artifact",p=>delete p.proof.artifact],
 ["missing_log",p=>delete p.proof.log],
 ["missing_source_pin",p=>delete p.proof.source_pin],
 ["missing_decoded",p=>delete p.proof.decoded],
 ["missing_job_id",p=>delete p.proof.official.job],
 ["all_five_provenance_erasures",p=>{for(const k of["artifact","log","source_pin","decoded"])delete p.proof[k];delete p.proof.official.job;}],
 ["negative_job_id",p=>p.proof.official.job=-1],
 ["wrong_pin_count",p=>p.proof.source_pin.complete_files=1],
 ["false_decoded_checks",p=>{p.proof.decoded.Adler32_verified=false;p.proof.decoded.whole_compressed_and_raw_SHA256_verified=false;}]
 ];
 for(const[name,edit]of edits)await one(name,async()=>{
  const bad=JSON.parse(JSON.stringify(part));edit(bad);
  const received=await receiver.readCompleteFile({...args,getPart:async()=>bad});
  return{identity:received.proof.identity,whole_payload_received:received.proof.whole_payload_received,complete_covering_parts:received.proof.complete_covering_parts};
 });
 await one("empty_file_unrelated_receiving_run",async()=>{
  const empty=prep.manifest.value.complete_payload.files.find(f=>f.identity.bytes===0);
  if(!empty)throw Error("actual emptyfile required");
  let calls=0;
  const result=await receiver.readCompleteFile({...args,path:empty.path,binding:{run:1,attempt:9,head:"0".repeat(40)},getPart:async()=>{calls++;throw Error("no actualpart");}});
  return{provider_calls:calls,proof:result.proof};
 });
 await one("mutable_pinned_contract_accepts_different_source_run",async()=>{
  const target=make(),changedContract=JSON.parse(input.contractRaw),changedManifest=JSON.parse(prep.manifest.raw);
  const original=changedContract.source_run;changedContract.source_run++;changedManifest.source_run++;
  const contractRaw=JSON.stringify(changedContract),manifestRaw=JSON.stringify(changedManifest);
  let initiallyRejected=false;try{target.validateManifest({profile:"short32v2",contractRaw,manifestRaw});}catch(e){initiallyRejected=true;}
  if(!initiallyRejected)throw Error("initial immutable pin did not reject");
  Object.assign(target.profiles.short32v2.contractIdentity,identity(contractRaw));
  const accepted=target.validateManifest({profile:"short32v2",contractRaw,manifestRaw});
  return{initially_rejected:true,original_source_run:original,changed_source_run:changedContract.source_run,changed_contract:identity(contractRaw),accepted_manifest:accepted.identity};
 });
 return{schema:"heptatorch.whole-payload-host-v2.independent-real-part-counterexamples.v1",baseline:{manifest:prep.manifest.identity,payload:prep.manifest.census,part:part.proof,complete_file:good.proof},controls,actual_full_payload_received:false,native_or_Torch_executed:false};
}