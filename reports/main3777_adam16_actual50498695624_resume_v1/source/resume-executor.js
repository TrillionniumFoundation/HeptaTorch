async function resumeAdam16OriginalReceiptAfterInterruptedA03(sourcePacket,actualInput,resumeInput,IO){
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

need(resumeInput&&resumeInput.schema==="heptatorch.adam16.actual50498695624.explicit-A03-resume-input.v1"&&resumeInput.completed_case_count===4&&resumeInput.remaining_case_count===28,"fixed only remaining 28 cases");
const interruptionRaw=await read(resumeInput.interruption),interruption=JSON.parse(interruptionRaw);
need(interruption.status==="INTERRUPTED_HOST_RECEIPT_IN_FLIGHT_OUTCOME_UNKNOWN"&&interruption.terminated_cell==="g18:339"&&interruption.termination_tool_result==="Script terminated","one stopped original writer, unknown result preserved");
const checkpointRaw=await read(resumeInput.checkpoint),checkpoint=JSON.parse(checkpointRaw);
need(checkpoint.schema==="heptatorch.adam16.actual50498695624.partial-durable-receipt-checkpoint.v1"&&checkpoint.status==="IN_PROGRESS_NOT_FULL_QUALIFICATION"&&checkpoint.completed_case_count===4&&checkpoint.complete_completed_cases.length===4&&same(checkpoint.actual_expected,actualInput.expected),"exact original four-case checkpoint and same actual input");
const gitSHARaw=await read(resumeInput.git_blob_SHA1_source),gitSHA=new Function(gitSHARaw+"\nreturn gitBlobSHA1;")();
const originalCompleted=new Map(),oldReadbacks=[],oldZipParts=[],oldZipBytes=[];
let originalZipReadbackCheckpoint=null,completedOldReadbackCheckpoint=null;
async function readText(record){
 need(record&&record.encoding==="UTF-8"&&record.complete_readback===true&&Array.isArray(record.complete_parts),"whole saved original text representation");
 const pieces=[];let offset=0;
 for(let i=0;i<record.complete_parts.length;i++){const p=record.complete_parts[i];need(p.ordinal===i&&p.offset===offset&&p.end-p.offset===p.bytes&&p.bytes<=900000,"ordered original text ranges");
  const raw=await read(p);pieces.push(raw);offset=p.end;}
 const raw=pieces.join("");need(offset===record.whole.bytes&&same(pin(raw),record.whole),"whole saved original text reconstructed exactly");return raw;
}
async function readBinary(record){
 need(record&&record.encoding==="canonical-base64"&&record.whole_binary_readback_verified===true,"complete saved binary representation");
 const raw=await readText(record.complete_encoded_representation),bytes=codec.decodeBase64(raw);
 need(base64(bytes)===raw&&same(pin(bytes),record.original_binary),"canonical complete original binary readback");return bytes;
}
function equalBytes(a,b){if(a.length!==b.length)return false;for(let i=0;i<a.length;i++)if(a[i]!==b[i])return false;return true;}

const written=[],completedCases=[];
async function rawBlob(name,raw){
 const wanted=pin(raw);const made=await IO.createBlob(raw,{name,identity:wanted});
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
 const name="original-ZIP/part-"+String(original.ordinal).padStart(3,"0"),encoded=base64(bytes),sha=gitSHA(encoded,U.utf8);
 need(encoded.length<=900000,"original saved ZIP representation is one complete bounded text part");
 const reread=await IO.readBlobRawString(sha);
 need(typeof reread==="string"&&reread===encoded&&same(pin(codec.decodeBase64(reread)),original.identity),"previously persisted entire original ZIP part exists and is byte-exact");
 const row={name:name+".base64/part-000000.txt",blob_sha:sha,...pin(encoded)};
 const representation={schema:"heptatorch.adam16.actual50498695624.complete-text-artifact.v1",name:name+".base64",encoding:"UTF-8",whole:pin(encoded),complete_parts:[{ordinal:0,offset:0,end:row.bytes,...row}],complete_readback:true};
 const storage={schema:"heptatorch.adam16.actual50498695624.complete-binary-artifact.v1",name,encoding:"canonical-base64",original_binary:pin(bytes),complete_encoded_representation:representation,whole_binary_readback_verified:true};
 const receipt={ordinal:original.ordinal,offset:original.offset,end:original.end,identity:storage.original_binary,complete_immutable_readback:true,storage,original_binary_blob_claimed:false};
 oldZipParts.push(receipt);oldZipBytes.push(new Uint8Array(bytes));
 if(oldZipParts.length===3){
  const whole=new Uint8Array(checkpoint.whole_original_ZIP.bytes);let at=0;
  for(const p of oldZipBytes){whole.set(p,at);at+=p.length;}
  need(at===whole.length&&same(pin(whole),checkpoint.whole_original_ZIP),"all three previously persisted pieces rejoin exact original ZIP");
  originalZipReadbackCheckpoint=await rawBlob("resume-v1/checkpoints/original-ZIP-fully-readback.json",JSON.stringify({schema:"heptatorch.adam16.actual50498695624.original-ZIP-resume-readback.v1",whole_original_ZIP:pin(whole),complete_original_part_receipts:oldZipParts,all_original_parts_existed_before_resume:true,original_interruption:resumeInput.interruption,original_application_qualification:"HOLD"},null,2)+"\n");
 }
 return receipt;
}
async function saveCase(event){
 const key=event.side+"/"+String(event.ordinal).padStart(2,"0");
 if(originalCompleted.has(key)){
  const old=originalCompleted.get(key);
  need(same(event.original_case,old.source.complete_original_case)&&same(event.original_image,old.source.original_actual_image)&&same(event.complete_original_file_identities,old.source.complete_original_file_identities)&&same(event.whole_original_ZIP,old.source.whole_original_ZIP),"entire original completed case identity and declaration unchanged");
  need(Object.keys(event.original_raw_files).sort().join(",")===Object.keys(old.files).sort().join(","),"complete seven original case file population");
  for(const [name,bytes]of Object.entries(event.original_raw_files))need(equalBytes(bytes,old.files[name]),"every original completed case byte equals independent Git readback "+key+"/"+name);
  need(JSON.stringify(event.interpretation,null,2)+"\n"===old.interpretationRaw,"whole original complete case interpretation byte-exact");
  completedCases.push(old.receipt);oldReadbacks.push({side:event.side,ordinal:event.ordinal,complete_case_custody:old.receipt.complete_case_custody,all_seven_original_files_byte_equal:true,complete_original_interpretation_byte_equal:true,no_original_case_artifact_rewritten:true});
  if(oldReadbacks.length===4)completedOldReadbackCheckpoint=await rawBlob("resume-v1/checkpoints/original-four-cases-fully-readback.json",JSON.stringify({schema:"heptatorch.adam16.actual50498695624.original-four-case-resume-readback.v1",checkpoint:resumeInput.checkpoint,complete_verified_original_cases:oldReadbacks,original_ZIP_readback:originalZipReadbackCheckpoint,remaining_cases:28,original_application_qualification:"HOLD"},null,2)+"\n");
  return old.receipt;
 }
 need(completedCases.length>=4&&oldReadbacks.length===4&&originalZipReadbackCheckpoint!==null,"no new case before all prior ZIP/cases full readback");
 const stem="resume-v1/cases/"+event.side+"/"+String(event.ordinal).padStart(2,"0"),files={};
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
 await rawBlob("resume-v1/checkpoints/after-case-"+event.side+"-"+String(event.ordinal).padStart(2,"0")+".json",JSON.stringify({schema:"heptatorch.adam16.actual50498695624.partial-durable-receipt-checkpoint.v1",status:"IN_PROGRESS_NOT_FULL_QUALIFICATION",actual_expected:actualInput.expected,completed_case_count:completedCases.length,complete_completed_cases:completedCases,original_application_qualification:"HOLD",whole_original_ZIP:event.whole_original_ZIP},null,2)+"\n");
 return receipt;
}
for(let i=0;i<checkpoint.complete_completed_cases.length;i++){
 const receipt=checkpoint.complete_completed_cases[i];need(receipt.side==="a"&&receipt.ordinal===i&&receipt.complete_case_source_saved===true,"original A00 through A03 only");
 const sourceRaw=await readText(receipt.complete_case_custody),source=JSON.parse(sourceRaw);
 need(source.side==="a"&&source.ordinal===i&&same(source.complete_original_file_identities,receipt.complete_original_file_identities),"entire original custody and receipt match");
 const files={};
 for(const [name,representation]of Object.entries(source.complete_original_file_storage)){
  files[name]=name.endsWith(".json")?UTF8.encode(await readText(representation)):await readBinary(representation);
  need(same(pin(files[name]),source.complete_original_file_identities[name]),"entire saved original file hash "+i+"/"+name);
 }
 need(Object.keys(files).sort().join(",")==="frames.json,report.json,requests.frames.bin,responses.frames.bin,stderr.bin,stdout-after-eof.bin,transport.json","all original seven files");
 const interpretationRaw=await readText(source.complete_interpretation);
 need(same(source.complete_interpretation,receipt.complete_interpretation),"exact old interpretation representation");
 originalCompleted.set("a/"+String(i).padStart(2,"0"),{receipt,source,files,interpretationRaw});
 if(IO.onProgress)await IO.onProgress({event:"original-completed-case-independently-read",side:"a",ordinal:i,complete_case_custody:receipt.complete_case_custody});
}

const complete=await restored.host.receive(capture,actualInput.expected,saveZipPart,saveCase);
need(oldReadbacks.length===4&&completedCases.length-oldReadbacks.length===28,"exactly 28 remaining cases persisted after four whole original readbacks");
need(complete.complete_case_population.length===32&&completedCases.length===32,"all original side/case positions received or explicitly preserved as missing");
const full=await textArtifact("resume-v1/complete-host-result.json",JSON.stringify(complete,null,2)+"\n");
const roster={schema:"heptatorch.adam16.actual50498695624.resumed-durable-original-receipt-roster.v1",original_interruption:resumeInput.interruption,original_checkpoint:resumeInput.checkpoint,complete_original_ZIP_readback:originalZipReadbackCheckpoint,complete_original_four_case_readback:completedOldReadbackCheckpoint,complete_old_case_receipts:checkpoint.complete_completed_cases,remaining_new_case_count:28,complete_actual_input:actualInput,complete_original_host_result:full,complete_saved_artifacts:written,complete_case_receipts:completedCases,original_application_qualification:"HOLD",actual_numeric_root_cause_proven:false};
const raw=JSON.stringify(roster,null,2)+"\n",rosterRecord=await textArtifact("resume-v1/complete-receipt-roster.json",raw);
return {schema:"heptatorch.adam16.actual50498695624.resumed-durable-host-receipt-result.v1",original_interruption:resumeInput.interruption,original_checkpoint:resumeInput.checkpoint,original_four_cases_reused_only_after_complete_readback:4,remaining_cases_written:28,complete_original_ZIP_readback:originalZipReadbackCheckpoint,complete_original_four_case_readback:completedOldReadbackCheckpoint,status:"PASS_COMPLETE_ORIGINAL_ARTIFACT_CUSTODY_ONLY",expected:actualInput.expected,complete_host_result:full,complete_receipt_roster:rosterRecord,complete_case_population:complete.complete_case_population,complete_case_receipts:completedCases,case_reader_passes:complete.case_reader_passes,case_reader_failures:complete.case_reader_failures,cases_with_missing_original_files:complete.cases_with_missing_original_files,whole_original_ZIP:complete.whole_original_ZIP,original_application_qualification:"HOLD",actual_numeric_root_cause_proven:false,no_new_Python_native_or_Torch_execution:true};
}
