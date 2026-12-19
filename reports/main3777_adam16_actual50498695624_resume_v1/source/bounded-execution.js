async function executeAdam16ExplicitResume(plan,tools,notify,setTimeout,clearTimeout){
"use strict";
const U=new Function(plan.complete_identity_source)(),UTF8=new Function("return ("+plan.complete_utf8_source+");")()(),repo=plan.repository;
let pending=null,lastCheckpoint=null,created=0,readbacks=0;const progress=[];
async function bounded(kind,details,fn){
 pending={kind,...details};
 let timer;
 try{return await Promise.race([fn(),new Promise((_,reject)=>{timer=setTimeout(()=>reject(Error("single immutable IO timed out after 45000ms; operation outcome UNKNOWN: "+JSON.stringify(pending))),45000);})]);}
 finally{if(timer)clearTimeout(timer);}
}
async function get(sha){
 const r=await bounded("read",{blob_sha:sha},()=>tools.mcp__codex_apps__github_fetch({url:"https://api.github.com/repos/"+repo+"/git/blobs/"+sha}));
 const raw=r.structuredContent&&r.structuredContent.content;
 if(typeof raw!=="string")throw Error("complete immutable blob not returned "+sha);
 readbacks++;pending=null;return raw;
}
async function read(pin){const raw=await get(pin.blob_sha),actual=U.identity(raw);if(actual.bytes!==pin.bytes||actual.sha256!==pin.sha256)throw Error("whole immutable identity mismatch "+pin.blob_sha);return raw;}
async function create(raw,context){
 if(context&&(/requests.frames.bin/.test(context.name)||/complete-interpretation/.test(context.name)||/checkpoints/.test(context.name)))notify({stage:"immutable-write-start",name:context.name,identity:U.identity(raw)});
 const r=await bounded("write",{name:context?context.name:null,identity:U.identity(raw)},()=>tools.mcp__codex_apps__github_create_blob({repository_full_name:repo,content:raw,encoding:"utf-8"}));
 const sha=r.structuredContent&&r.structuredContent.sha;if(!/^[0-9a-f]{40}$/.test(sha||""))throw Error("immutable create returned no exact SHA; UNKNOWN write outcome");
 created++;pending=null;return {blob_sha:sha};
}
async function freeze(name,raw){const made=await create(raw,{name}),back=await get(made.blob_sha);if(back!==raw)throw Error("complete freeze readback "+name);return {name,...made,...U.identity(raw)};}
const start=await freeze("resume-v1/START.json",JSON.stringify({schema:"heptatorch.adam16.actual50498695624.explicit-resume-execution-start.v1",source:plan.executor,input:plan.resume_input,original_actual_input:plan.actual_input,original_source_packet:plan.source_packet,initial_interruption:plan.interruption,prior_completed_cases:4,remaining_cases:28,single_writer:true,original_native_or_CI_rerun:false},null,2)+"\n");
notify({stage:"explicit-resume-start",pin:start});
try{
 const source=await read(plan.executor),resumeInput=JSON.parse(await read(plan.resume_input)),actualInput=JSON.parse(await read(plan.actual_input)),sourcePacket=JSON.parse(await read(plan.source_packet));
 const execute=new Function("return ("+source+");")();
 const value=await execute(sourcePacket,actualInput,resumeInput,{
  readBlobRawString:get,createBlob:create,
  onProgress:async event=>{progress.push(event);if(event.event==="original-completed-case-independently-read")notify({stage:event.event,side:event.side,ordinal:event.ordinal});
   if(event.name&&event.name.includes("/checkpoints/")){lastCheckpoint=event;notify({stage:"complete-resume-checkpoint",...event,created,readbacks});}
  }
 });
 const raw=JSON.stringify(value,null,2)+"\n",bytes=U.utf8(raw),parts=[];let offset=0;
 while(offset<bytes.length){let end=Math.min(offset+900000,bytes.length);if(end<bytes.length)while(end>offset&&(bytes[end]&192)===128)end--;const piece=UTF8.decode(bytes.subarray(offset,end));const row=await freeze("resume-v1/final-result/part-"+String(parts.length).padStart(3,"0")+".json",piece);parts.push({ordinal:parts.length,offset,end,...row});offset=end;}
 const result={schema:"heptatorch.adam16.actual50498695624.explicit-resume-complete-index.v1",status:value.status,whole_result:U.identity(raw),complete_result_parts:parts,complete_original_host_result:value.complete_host_result,complete_receipt_roster:value.complete_receipt_roster,complete_case_count:value.complete_case_population.length,original_four_cases_reused_after_complete_readback:value.original_four_cases_reused_only_after_complete_readback,remaining_cases_written:value.remaining_cases_written,whole_original_ZIP:value.whole_original_ZIP,complete_original_ZIP_readback:value.complete_original_ZIP_readback,complete_original_four_case_readback:value.complete_original_four_case_readback,case_reader_passes:value.case_reader_passes,case_reader_failures:value.case_reader_failures,cases_with_missing_original_files:value.cases_with_missing_original_files,original_interruption:plan.interruption,execution_START:start,last_complete_checkpoint:lastCheckpoint,created,readbacks,original_application_qualification:"HOLD",actual_numeric_root_cause_proven:false,actual_native_or_CI_rerun:false};
 const pin=await freeze("resume-v1/COMPLETE.json",JSON.stringify(result,null,2)+"\n");
 notify({stage:"explicit-resume-complete",pin,status:result.status,case_count:result.complete_case_count});
 return {status:result.status,complete_index:pin,whole_result:result.whole_result,complete_result_parts:parts,created,readbacks};
}catch(error){
 const failure={schema:"heptatorch.adam16.actual50498695624.explicit-resume-incomplete.v1",status:"RESUME_INCOMPLETE_OR_IO_UNKNOWN_NOT_QUALIFIED",error:{name:String(error.name),message:String(error.message),stack:String(error.stack||"")},pending_operation:pending,execution_START:start,last_complete_checkpoint:lastCheckpoint,complete_progress:progress,created,readbacks,original_interruption:plan.interruption,original_application_qualification:"HOLD",actual_native_or_CI_rerun:false};
 const pin=await freeze("resume-v1/INCOMPLETE.json",JSON.stringify(failure,null,2)+"\n");notify({stage:"explicit-resume-incomplete",pin,error:failure.error.message});return {status:failure.status,failure:pin,created,readbacks};
}
}
