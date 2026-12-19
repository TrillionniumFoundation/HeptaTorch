async function receiveAdam16FrozenOriginalArtifact(sourcePacket,actualInput,IO){
"use strict";
const need=(v,m)=>{if(!v)throw Error("durable Adam16 original receipt: "+m);};
need(IO&&typeof IO.readBlobRawString==="function"&&typeof IO.createBlob==="function","explicit immutable create/read callbacks");
const U=new Function(sourcePacket.complete_identity_source)();
const pin=raw=>U.identity(raw),same=(a,b)=>JSON.stringify(a)===JSON.stringify(b);
async function read(row){need(row&&/^[0-9a-f]{40}$/.test(row.blob_sha),"complete immutable input locator");const raw=await IO.readBlobRawString(row.blob_sha);need(typeof raw==="string"&&same(pin(raw),{bytes:row.bytes,sha256:row.sha256}),"entire original immutable input "+row.blob_sha);return raw;}
const loaderRaw=await read(sourcePacket.loader),loader=new Function("return ("+loaderRaw+");")();
const restored=await loader(sourcePacket,IO.readBlobRawString);
need(restored.status==="PASS_COMPLETE_FROZEN_HOST_SOURCES_ONLY","full frozen host source admission");
const completeSource=JSON.parse(await read(sourcePacket.files["host-source-input.json"]));
const UTF8=new Function("return ("+completeSource.host_codecs.utf8.raw+");")()();
const codec=new Function("return ("+completeSource.host_codecs.zip_codec.raw+");")()();
need(actualInput&&actualInput.schema==="heptatorch.adam16.actual50498695624.actual-relay-input.v1","complete frozen actual receipt input schema");
need(actualInput.expected.run===50506952078&&actualInput.expected.head==="11022f140029f4e77aac5a23a0658cd97f17f0dd"&&actualInput.expected.attempt===1&&Number.isSafeInteger(actualInput.expected.job)&&actualInput.expected.job>0&&Number.isSafeInteger(actualInput.expected.workflow)&&actualInput.expected.workflow>0,"subsequently frozen exact actual relay tuple");
need(Object.keys(actualInput.complete_official_inputs).sort().join(",")==="artifactsRaw,jobsRaw,logRaw,runRaw","four complete original official receiving inputs");
const capture={};for(const [name,row]of Object.entries(actualInput.complete_official_inputs))capture[name]=await read(row);
const written=[],completedCases=[];
async function rawBlob(name,raw){
 const wanted=pin(raw);const made=await IO.createBlob(raw);
 const sha=typeof made==="string"?made:made&&made.blob_sha;
 need(/^[0-9a-f]{40}$/.test(sha),"durable created original representation "+name);
 const reread=await IO.readBlobRawString(sha);
 need(typeof reread==="string"&&reread===raw&&same(pin(reread),wanted),"independent complete created blob readback "+name);
 const row={name,blob_sha:sha,...wanted};written.push(row);
 if(IO.onProgress)await IO.onProgress({event:"complete-artifact-frozen",name,blob_sha:sha,...wanted});
 return row;
}
async function textArtifact(name,raw){
 const bytes=UTF8.encode(raw),parts=[];let at=0;
 if(bytes.length===0){const row=await rawBlob(name+"/part-000000.txt","");parts.push({ordinal:0,offset:0,end:0,...row});}
 while(at<bytes.length){
  let end=Math.min(at+900000,bytes.length);
  if(end<bytes.length)while(end>at&&(bytes[end]&192)===128)end--;
  need(end>at,"positive complete UTF8 piece");
  const text=UTF8.decode(bytes.subarray(at,end)),row=await rawBlob(name+"/part-"+String(parts.length).padStart(6,"0")+".txt",text);
  need(row.bytes===end-at,"all piece byte ranges");
  parts.push({ordinal:parts.length,offset:at,end,...row});at=end;
 }
 need(at===bytes.length,"complete text representation range EOF");
 return {schema:"heptatorch.adam16.actual50498695624.complete-text-artifact.v1",name,encoding:"UTF-8",whole:pin(bytes),complete_parts:parts,complete_readback:true};
}
const alphabet="ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789+/";
function base64(bytes){const blocks=[];let part="";for(let i=0;i<bytes.length;i+=3){const n=(bytes[i]<<16)|((bytes[i+1]||0)<<8)|(bytes[i+2]||0);part+=alphabet[(n>>>18)&63]+alphabet[(n>>>12)&63]+(i+1<bytes.length?alphabet[(n>>>6)&63]:"=")+(i+2<bytes.length?alphabet[n&63]:"=");if(part.length>=65536){blocks.push(part);part="";}}if(part)blocks.push(part);return blocks.join("");}
async function binaryArtifact(name,bytes){
 const expected=pin(bytes),encoded=base64(bytes),back=codec.decodeBase64(encoded);
 need(back instanceof Uint8Array&&same(pin(back),expected),"entire binary representation lossless before storage");
 const representation=await textArtifact(name+".base64",encoded);
 need(same(pin(bytes),expected),"original binary unchanged during complete storage");
 return {schema:"heptatorch.adam16.actual50498695624.complete-binary-artifact.v1",name,encoding:"canonical-base64",original_binary:expected,complete_encoded_representation:representation,whole_binary_readback_verified:true};
}
async function saveZipPart(original,bytes){
 const storage=await binaryArtifact("original-ZIP/part-"+String(original.ordinal).padStart(3,"0"),bytes);
 need(same(storage.original_binary,original.identity),"original ZIP part saved with independent identity");
 return {ordinal:original.ordinal,offset:original.offset,end:original.end,identity:storage.original_binary,complete_immutable_readback:true,storage,original_binary_blob_claimed:false};
}
async function saveCase(event){
 const stem="cases/"+event.side+"/"+String(event.ordinal).padStart(2,"0"),files={};
 for(const [name,bytes]of Object.entries(event.original_raw_files)){
  need(same(pin(bytes),event.complete_original_file_identities[name]),"whole original case source before persistence "+name);
  if(name.endsWith(".json")){
   const raw=UTF8.decode(bytes),record=await textArtifact(stem+"/original/"+name,raw);
   need(same(record.whole,event.complete_original_file_identities[name]),"complete original JSON byte identity "+name);files[name]=record;
  }else files[name]=await binaryArtifact(stem+"/original/"+name,bytes);
 }
 const interpretation=await textArtifact(stem+"/complete-interpretation.json",JSON.stringify(event.interpretation,null,2)+"\n");
 const source={schema:"heptatorch.adam16.actual50498695624.complete-case-custody.v1",side:event.side,ordinal:event.ordinal,complete_original_case:event.original_case,original_actual_image:event.original_image,complete_original_file_identities:event.complete_original_file_identities,complete_original_file_storage:files,complete_interpretation:interpretation,whole_original_ZIP:event.whole_original_ZIP,original_application_qualification:"HOLD",original_failure_reclassified:false,actual_Python_native_or_Torch_executed:false};
 const sourceRecord=await textArtifact(stem+"/complete-case-custody.json",JSON.stringify(source,null,2)+"\n");
 const receipt={side:event.side,ordinal:event.ordinal,complete_case_source_saved:true,complete_original_file_identities:event.complete_original_file_identities,complete_case_custody:sourceRecord,complete_interpretation:interpretation};
 completedCases.push(receipt);
 await rawBlob("checkpoints/after-case-"+event.side+"-"+String(event.ordinal).padStart(2,"0")+".json",JSON.stringify({schema:"heptatorch.adam16.actual50498695624.partial-durable-receipt-checkpoint.v1",status:"IN_PROGRESS_NOT_FULL_QUALIFICATION",actual_expected:actualInput.expected,completed_case_count:completedCases.length,complete_completed_cases:completedCases,original_application_qualification:"HOLD",whole_original_ZIP:event.whole_original_ZIP},null,2)+"\n");
 return receipt;
}
const complete=await restored.host.receive(capture,actualInput.expected,saveZipPart,saveCase);
need(complete.complete_case_population.length===32&&completedCases.length===32,"all original side/case positions received or explicitly preserved as missing");
const full=await textArtifact("complete-host-result.json",JSON.stringify(complete,null,2)+"\n");
const roster={schema:"heptatorch.adam16.actual50498695624.durable-original-receipt-roster.v1",complete_actual_input:actualInput,complete_original_host_result:full,complete_saved_artifacts:written,complete_case_receipts:completedCases,original_application_qualification:"HOLD",actual_numeric_root_cause_proven:false};
const raw=JSON.stringify(roster,null,2)+"\n",rosterRecord=await textArtifact("complete-receipt-roster.json",raw);
return {schema:"heptatorch.adam16.actual50498695624.durable-host-receipt-result.v1",status:"PASS_COMPLETE_ORIGINAL_ARTIFACT_CUSTODY_ONLY",expected:actualInput.expected,complete_host_result:full,complete_receipt_roster:rosterRecord,complete_case_population:complete.complete_case_population,complete_case_receipts:completedCases,case_reader_passes:complete.case_reader_passes,case_reader_failures:complete.case_reader_failures,cases_with_missing_original_files:complete.cases_with_missing_original_files,whole_original_ZIP:complete.whole_original_ZIP,original_application_qualification:"HOLD",actual_numeric_root_cause_proven:false,no_new_Python_native_or_Torch_execution:true};
}
