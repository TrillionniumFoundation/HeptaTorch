async function executeSaved6StagedCodeActualV2(inputRaw,readBlobRaw,createAndReadback,U,onEvent){
"use strict";
const FIXED={"bytes":3388,"sha256":"b9b69a4178c3fbe277750426be9f96ddadc358d1d61d97800fe66f775de12d0a"};
if(JSON.stringify(U.identity(inputRaw))!==JSON.stringify(FIXED))throw Error("complete exact actual v2 execution input");
const I=JSON.parse(inputRaw),started=Date.now(),outputs=[],logical=[],programInputs=[],semanticInputs=[],progress=[];
const requiredType=x=>{if(typeof x!=="string")throw Error("full original raw Git text required");return x;};
async function readPin(p,role){const raw=requiredType(await readBlobRaw(p.blob));const id=U.identity(raw);if(id.bytes!==p.bytes||id.sha256!==p.sha256)throw Error("whole input "+role);programInputs.push({role,...p});return raw;}
const utf8Raw=await readPin(I.transport.dependencies.utf8,"unchanged-strict-UTF8");
const UTF8=new Function(utf8Raw+"\nreturn createStrictUtf8;")()();
async function durable(name,raw,expected){
 if(typeof name!=="string"||!/^[a-zA-Z0-9][a-zA-Z0-9._/-]*$/.test(name)||name.includes("..")||logical.some(r=>r.logical_file===name))throw Error("unique safe logical output "+name);
 const bytes=U.utf8(raw),whole={bytes:bytes.length,sha256:U.digest(bytes)};
 if(expected&&(whole.bytes!==expected.bytes||whole.sha256!==expected.sha256))throw Error("durable whole expected bytes "+name);
 const parts=[];let offset=0,index=0;
 while(offset<bytes.length){
  let end=Math.min(bytes.length,offset+900000);while(end<bytes.length&&(bytes[end]&0xc0)===0x80)end--;
  if(end<=offset)throw Error("UTF8 partition progress");
  const piece=UTF8.decode(bytes.subarray(offset,end)),id=U.identity(piece),created=await createAndReadback(piece);
  if(!created||!/^[0-9a-f]{40}$/.test(created.blob)||created.bytes!==id.bytes||created.sha256!==id.sha256||created.complete_remote_readback!==true)throw Error("whole durable piece readback "+name);
  const path=I.output_prefix+"/"+name+".parts/part-"+String(index).padStart(4,"0")+".utf8";
  outputs.push({path,blob:created.blob,...id,encoding:"UTF-8"});
  parts.push({index,byte_offset:offset,path,...created,encoding:"UTF-8"});offset=end;index++;
 }
 const manifest={schema:"heptatorch.complete-UTF8-result-parts.v1",logical_file:name,whole,part_count:parts.length,part_bytes_maximum:900000,concatenation:"ordered exact UTF-8 bytes, no inserted separators",original_report_content_changed:false,parts};
 const mraw=JSON.stringify(manifest,null,2)+"\n",mi=U.identity(mraw),mr=await createAndReadback(mraw);
 if(!mr||mr.bytes!==mi.bytes||mr.sha256!==mi.sha256||mr.complete_remote_readback!==true)throw Error("whole manifest readback "+name);
 outputs.push({path:I.output_prefix+"/"+name+".manifest.json",blob:mr.blob,...mi,encoding:"UTF-8"});
 const receipt={logical_file:name,whole,manifest:{blob:mr.blob,...mi},part_count:parts.length,all_complete_new_blobs_read_back:true};
 logical.push(receipt);if(onEvent)await onEvent({event:"durable-complete-logical-report",receipt});return receipt;
}
async function event(value){const v=typeof value==="string"?{raw:value}:value;progress.push(v);if(onEvent)await onEvent(v);}
let transport=null,prepared=null,result=null,transportFinal=null,failure=null,stage="freeze-intent";
try{
 await durable("execution-intent.json",JSON.stringify({schema:I.schema,complete_fixed_input:I,status:"STARTED_AUTHORIZED_COMPLETE_ORIGINAL_RECEPTION",original_first_semantic_failure_preserved:true,Python_native_Torch_HIA_executed:false},null,2)+"\n");
 stage="56-source-input-prepare";
 const prepareRaw=await readPin(I.semantics.prepare,"published-v2-semantic-prepare"),manifestRaw=await readPin(I.semantics.manifest,"published-v2-complete56-input-manifest");
 prepared=await new Function(prepareRaw)()(manifestRaw,readBlobRaw,U,async raw=>{semanticInputs.push(JSON.parse(raw));if(semanticInputs.length%14===0)await event({phase:"complete-fixed-semantic-inputs",count:semanticInputs.length,expected:56});});
 await durable("complete-actual-semantic-source-inputs.json",JSON.stringify({complete_input:I,complete_program_readbacks:programInputs,complete_semantic_input_readbacks:semanticInputs,exact_numeric_Owner_predicates_unchanged:true},null,2)+"\n");
 stage="complete-original-three-ZIP-prepare";
 const adapterRaw=await readPin(I.transport.program,"unchanged-actual-transport-adapter"),specRaw=await readPin(I.transport.input,"unchanged-actual-transport-input"),helpers={};
 for(const [name,p]of Object.entries(I.transport.dependencies))helpers[name]=await readPin(p,"unchanged-transport:"+name);
 transport=await new Function(adapterRaw)()(JSON.parse(specRaw),readBlobRaw,helpers,U,async value=>{await event(value);await durable("transport-checkpoint-window-"+value.window+".json",JSON.stringify(value,null,2)+"\n");});
 await durable("complete-actual-transport-preparation.json",JSON.stringify(transport.transportProvenance,null,2)+"\n");
 await durable("complete-actual-execution-inputs.json",JSON.stringify({schema:I.schema,complete_input:I,complete_program_readbacks:programInputs,complete_semantic_input_readbacks:semanticInputs,original_semantic_API_preserved:true,only_published_staged_CodeType_comparison_changed:true,archived_application_code_executed:false},null,2)+"\n");
 stage="complete-4861-original-semantic-reception";
 await event({phase:stage,available:transport.available.length});
 result=await prepared.receive({available:transport.available,readOriginal:transport.readOriginal,persist:durable,onProgress:event,transportProvenance:transport.transportProvenance});
}catch(error){
 failure={schema:"heptatorch.saved622.actual-v2-orchestration-failure.v1",stage,name:error?.name||"Error",message:String(error?.message||error),stack:String(error?.stack||""),complete_fixed_input:I,complete_program_readbacks:programInputs,complete_semantic_input_readbacks:semanticInputs,complete_progress:progress,actual_semantic_result:result,original_first_failure_preserved:true};
 try{await durable("host-orchestration-failure.json",JSON.stringify(failure,null,2)+"\n");}catch(writeError){failure.persistence_error={name:writeError?.name||"Error",message:String(writeError?.message||writeError)};}
}finally{
 if(transport){try{transportFinal=transport.finish();await durable("complete-final-original-ZIP-and-member-custody.json",JSON.stringify(transportFinal,null,2)+"\n");}catch(error){
 const f={stage:"final-original-ZIP-custody",name:error?.name||"Error",message:String(error?.message||error),stack:String(error?.stack||"")};
 if(failure)failure.final_custody_failure=f;else failure=f;
 try{await durable("final-ZIP-custody-failure.json",JSON.stringify(f,null,2)+"\n");}catch(e){f.persistence_error=String(e);}
 }}
}
const status=failure?"FAIL_HOST_ORCHESTRATION_OR_FINAL_CUSTODY":result?.status||"NO_SEMANTIC_RESULT";
const combined={schema:"heptatorch.saved622.actual-v2-complete-driver-result.v1",status,elapsed_ms:Date.now()-started,complete_fixed_input:I,complete_original_semantic_result:result,complete_original_transport_final_custody:transportFinal,complete_orchestration_failure:failure,complete_progress:progress,complete_prior_durable_results:logical.slice(),original_first_failure_preserved:true,archived_code_executed:false,Python_executed:false,native_executed:false,Torch_executed:false,HIA_executed:false,refs_written:false};
await durable("complete-actual-semantic-driver-result.json",JSON.stringify(combined,null,2)+"\n");
return{schema:"heptatorch.saved622.actual-v2-complete-output-roster.v1",status,complete_files:outputs,complete_logical_reports:logical,elapsed_ms:Date.now()-started,complete_actual_semantic_population:result?.actual_semantic_population||null,completed_case_indexes:result?.completed_case_indexes||[],original_files_read:transportFinal?.complete_original_files_read||0,complete_orchestration_failure:failure,original_failures_not_reclassified:true};
}
return executeSaved6StagedCodeActualV2;
