
return (async function(){
"use strict";
const repo="TrillionniumFoundation/HeptaTorch",U=new Function(load("identity.raw"))();
const driver=load("saved6_v2_driver"),input=load("saved6_v2_execution_input");
if(JSON.stringify(U.identity(driver.raw))!==JSON.stringify({bytes:driver.bytes,sha256:driver.sha256})||JSON.stringify(U.identity(input.raw))!==JSON.stringify({bytes:input.bytes,sha256:input.sha256}))throw Error("frozen executable driver/input identity");
if(load("saved6_v2_actual_progress")!=null)throw Error("single actual V2 execution already has state");
const UTF8=new Function(load("semantic_fix_review_raw").utf8+"\nreturn createStrictUtf8;")()();
const codec=new Function(load("saved6_actual_codec_raw")+"\nreturn createReceiptZipCodec;")()();
const started=Date.now(),reads=[],writes=[],events=[],fallbacks=[];
const state={status:"STARTED",started_ms:started,driver:{blob:driver.blob,bytes:driver.bytes,sha256:driver.sha256},input:{blob:input.blob,bytes:input.bytes,sha256:input.sha256},reads:0,writes:0,event_count:0,last_event:null};
function save(){store("saved6_v2_actual_progress",state);store("saved6_v2_actual_git_reads",reads);store("saved6_v2_actual_git_writes",writes);store("saved6_v2_actual_events",events);store("saved6_v2_actual_fallbacks",fallbacks);}
save();notify({actual_v2_started:true,driver:driver.blob,input:input.blob});
async function readBlobRaw(sha){
 if(typeof sha!=="string"||!/^[0-9a-f]{40}$/.test(sha))throw Error("literal Git blob SHA required");
 let r=await tools.mcp__codex_apps__github_fetch_blob({repository_full_name:repo,blob_sha:sha}),raw=r.structuredContent?.content;
 if(r.isError||typeof raw!=="string"){
  const first=r;const other=await tools.mcp__codex_apps__github_fetch({url:"https://api.github.com/repos/"+repo+"/git/blobs/"+sha});
  const c=other.structuredContent;let obj=c?.structuredContent;
  if(!obj||typeof obj!=="object"||obj.sha===undefined){try{obj=JSON.parse(c?.content);}catch{obj=null;}}
  if(obj&&obj.sha!==undefined){
   if(obj.sha!==sha||obj.encoding!=="base64"||typeof obj.content!=="string"||!Number.isSafeInteger(obj.size)||obj.size<0)throw Error("complete approved Git blob wrapper");
   const bytes=codec.decodeBase64(obj.content.replace(/\n/g,""));if(bytes.length!==obj.size)throw Error("whole approved Git blob size");
   raw=UTF8.decode(bytes);
  }else raw=c?.content;
  fallbacks.push({blob:sha,complete_original_error:first,approved_endpoint:"/git/blobs/"+sha,whole_fallback_response_identity:U.identity(JSON.stringify(other)),accepted_full_raw:!other.isError&&typeof raw==="string"});save();
  if(other.isError||typeof raw!=="string")throw Error("complete approved Git blob read failed "+sha);
 }
 reads.push({ordinal:reads.length,blob:sha,...U.identity(raw)});state.reads=reads.length;save();return raw;
}
async function createAndReadback(raw){
 if(typeof raw!=="string")throw Error("UTF8 output string required");
 const expected=U.identity(raw),created=await tools.mcp__codex_apps__github_create_blob({repository_full_name:repo,content:raw,encoding:"utf-8"});
 const sha=created.structuredContent?.sha;
 if(created.isError||typeof sha!=="string"||!/^[0-9a-f]{40}$/.test(sha)){store("saved6_v2_actual_writer_failure",{phase:"create",expected,complete_response:created,complete_raw:raw});throw Error("immutable output create failed");}
 const got=await readBlobRaw(sha),id=U.identity(got);
 if(got!==raw||id.bytes!==expected.bytes||id.sha256!==expected.sha256){
  store("saved6_v2_actual_writer_failure",{phase:"whole-readback",blob:sha,expected,actual:id,complete_requested_raw:raw,complete_readback_raw:got});
  throw Error("complete immutable output readback unequal "+sha);
 }
 const receipt={blob:sha,...expected,complete_remote_readback:true};writes.push({ordinal:writes.length,...receipt});state.writes=writes.length;save();return receipt;
}
async function event(value){
 events.push(value);state.event_count=events.length;state.last_event=value;save();
 if(value.event==="durable-complete-logical-report")notify({saved_complete_report:value.receipt.logical_file,whole:value.receipt.whole,manifest:value.receipt.manifest.blob});
 else notify(value);
}
try{
 const result=await new Function(driver.raw)()(input.raw,readBlobRaw,createAndReadback,U,event);
 const raw=JSON.stringify(result,null,2)+"\n",receipt=await createAndReadback(raw);
 store("saved6_v2_actual_result",{...receipt,raw,obj:result});
 state.status=result.status;state.finished_ms=Date.now();state.elapsed_ms=Date.now()-started;state.final_roster=receipt;save();
 notify({actual_v2_finished:true,status:result.status,roster:receipt,original_files_read:result.original_files_read,completed_case_indexes:result.completed_case_indexes,logical_reports:result.complete_logical_reports.length,output_files:result.complete_files.length});
 return {status:result.status,roster:receipt,original_files_read:result.original_files_read,completed_case_indexes:result.completed_case_indexes};
}catch(error){
 const failure={schema:"heptatorch.saved622.actual-v2-host-call-failure.v1",name:error?.name||"Error",message:String(error?.message||error),stack:String(error?.stack||""),state:JSON.parse(JSON.stringify(state)),complete_git_reads:reads,complete_git_writes:writes,complete_events:events,complete_fallbacks:fallbacks,original_failures_preserved:true,actual_result_not_assumed:true};
 store("saved6_v2_actual_outer_failure",failure);state.status="ACTUAL_HOST_CALL_FAILURE";state.finished_ms=Date.now();save();
 try{const raw=JSON.stringify(failure,null,2)+"\n";const p=await createAndReadback(raw);store("saved6_v2_actual_outer_failure_pin",p);notify({actual_v2_outer_failure:p,name:failure.name,message:failure.message});}catch(w){store("saved6_v2_actual_outer_failure_persist_error",{name:w?.name||"Error",message:String(w?.message||w)});}
 return {status:state.status,name:failure.name,message:failure.message};
}
})();