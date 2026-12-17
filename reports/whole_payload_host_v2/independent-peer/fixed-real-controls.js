async function verifyFixedHostV2(input){
 "use strict";
 const d=input.dependencies,identity=Function(d.identity.source)().identity,codec=Function(d.codec.source)(),parseJSON=Function(d.lossless_json.source)();
 const stream=Function(input.streamingSource+";return createStreamingSHA256;")()();
 const receiver=Function(input.receiverSource+";return createBoundedBundleReceiver;")()(identity,codec,parseJSON,stream);
 const binding=input.binding,base={profile:"short32v2",contractRaw:input.contractRaw,binding,run:input.run};
 const preparation={...base,job:input.prepareJob,artifact:input.prepareArtifact,log:input.prepareLog};
 const prepared=receiver.receivePreparation(preparation);
 const partInput={...base,manifestRaw:prepared.manifest.raw,index:0,job:input.partJob,artifact:input.partArtifact,log:input.partLog};
 const part=receiver.receivePart({...partInput,preparation});
 const file=prepared.manifest.value.complete_payload.files.find(f=>f.identity.bytes>0&&f.bundle_offset+f.identity.bytes<=1048576);
 const args={profile:base.profile,contractRaw:base.contractRaw,binding,manifestRaw:prepared.manifest.raw,preparation,path:file.path,getPart:async i=>{if(i!==0)throw Error("missing actual part "+i);return partInput;}};
 const good=await receiver.readCompleteFile(args);
 if(good.proof.identity.sha256!=="ee77b4f56b8dc8c5976ff116c9b289ae140fa69eb5456f446a9dfdd91cbebeed")throw Error("real baseline");
 const results=[];async function reject(name,fn){let message=null;try{await fn();}catch(e){message=String(e.message);}results.push({name,rejected:message!==null,message});if(message===null)throw Error("control accepted "+name);}
 const clone=x=>JSON.parse(JSON.stringify(x));
 for(const name of ["missing_artifact","missing_log","missing_source_pin","missing_decoded","missing_job_id","all_five_provenance_erasures","negative_job_id","wrong_pin_count","false_decoded_checks"]){
  const bad=clone(part);
  if(name==="missing_artifact")delete bad.proof.artifact;
  if(name==="missing_log")delete bad.proof.log;
  if(name==="missing_source_pin")delete bad.proof.source_pin;
  if(name==="missing_decoded")delete bad.proof.decoded;
  if(name==="missing_job_id")delete bad.proof.official.job;
  if(name==="all_five_provenance_erasures"){for(const k of["artifact","log","source_pin","decoded"])delete bad.proof[k];delete bad.proof.official.job;}
  if(name==="negative_job_id")bad.proof.official.job=-1;
  if(name==="wrong_pin_count")bad.proof.source_pin.complete_files=1;
  if(name==="false_decoded_checks"){bad.proof.decoded.Adler32_verified=false;bad.proof.decoded.whole_compressed_and_raw_SHA256_verified=false;}
  await reject(name,()=>receiver.readCompleteFile({...args,getPart:async()=>bad}));
 }
 const empty=prepared.manifest.value.complete_payload.files.find(f=>f.identity.bytes===0);
 await reject("empty_file_unrelated_receiving_run",()=>receiver.readCompleteFile({...args,path:empty.path,binding:{run:1,attempt:9,head:"0".repeat(40)}}));
 await reject("mutable_pinned_contract_accepts_different_source_run",async()=>{Object.assign(receiver.profiles.short32v2.contractIdentity,{bytes:1,sha256:"0".repeat(64)});});
 const mark=receiver.profiles.short32v2.pinStatus;
 function editLog(log,status,edit){
  const lines=log.split("\n"),matches=receiver.records(log).filter(r=>r.value.status===status);
  if(matches.length!==1)throw Error("unique row");
  const row=matches[0],index=row.line-1,prefix=/^[0-9]{4}-[0-9]{2}-[0-9]{2}T\S+Z /.exec(lines[index])?.[0]??"",value=clone(row.value);
  if(edit===null)lines.splice(index,1);else{edit(value);lines[index]=prefix+JSON.stringify(value);}
  return lines.join("\n");
 }
 const partMutations=[
  ["raw_input_missing_job_id",x=>delete x.job.id],
  ["raw_input_missing_artifact",x=>delete x.artifact],
  ["raw_input_missing_log",x=>delete x.log],
  ["raw_input_missing_source_pin",x=>x.log=editLog(x.log,mark,null)],
  ["raw_input_wrong_source_pin_count",x=>x.log=editLog(x.log,mark,v=>v.complete_files=1)],
  ["raw_input_failed_job",x=>x.job.conclusion="failure"],
  ["raw_input_wrong_part_run",x=>x.run.id++],
  ["raw_input_wrong_part_head",x=>x.job.head_sha="0".repeat(40)],
  ["raw_input_wrong_part_attempt",x=>x.job.run_attempt++],
  ["raw_input_wrong_artifact_digest",x=>x.artifact.digest="sha256:"+"0".repeat(64)]
 ];
 for(const[name,change]of partMutations){const bad=clone(partInput);change(bad);await reject(name,()=>receiver.readCompleteFile({...args,getPart:async()=>bad}));}
 await reject("missing_preparation",()=>receiver.readCompleteFile({...args,preparation:undefined}));
 const wrongPreparation=clone(preparation);wrongPreparation.run.id++;
 await reject("wrong_preparation_run",()=>receiver.readCompleteFile({...args,preparation:wrongPreparation}));
 await reject("whole_manifest_raw_differs",()=>receiver.readCompleteFile({...args,manifestRaw:args.manifestRaw+" "}));
 const missingPreparePin=clone(preparation);missingPreparePin.log=editLog(missingPreparePin.log,mark,null);
 await reject("missing_preparation_source_pin",()=>receiver.readCompleteFile({...args,preparation:missingPreparePin}));
 const child=prepared.manifest.value.complete_payload.files.find(f=>f.path==="recovered/complete-child-diagnostics.json");
 await reject("partial_complete_file_missing_part1",()=>receiver.readCompleteFile({...args,path:child.path}));
 const emitted=[];await reject("whole_assembly_missing_part1",()=>receiver.assembleStream({...args,extractPaths:[file.path],onFile:async entry=>emitted.push({proof:entry.proof,hex_chars:entry.hex.length})}));
 if(emitted.length!==1||emitted[0].proof.whole_payload_received!==false)throw Error("partial extraction scope");
 let emptyCalls=0;const emptyGood=await receiver.readCompleteFile({...args,path:empty.path,getPart:async()=>{emptyCalls++;throw Error("empty must not need nonexistent bytes");}});
 if(emptyCalls!==0||emptyGood.hex!==""||emptyGood.proof.preparation.official.run!==binding.run||emptyGood.proof.whole_payload_received!==false)throw Error("legitimate empty scope");
 return{schema:"heptatorch.whole-payload-host-v2.independent-fixed-real-input-controls.v1",baseline:{manifest:prepared.manifest.identity,part:part.proof.part,file:good.proof.identity,preparation:good.proof.preparation.official},negative_controls:results,all_rejected:true,legitimate_empty:{path:empty.path,provider_calls:emptyCalls,proof:emptyGood.proof},partial_assembly_after_missing_part:{emitted_complete_files:emitted,whole_assembly_returned:false},actual_full_payload_received:false,native_or_Torch_executed:false};
}