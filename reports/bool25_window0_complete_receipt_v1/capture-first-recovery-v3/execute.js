async function boundedBool0IO(operation,label,timeoutMs=45000){
 let timer;
 try{return await Promise.race([Promise.resolve().then(operation),new Promise((_,reject)=>{timer=setTimeout(()=>reject(new Error("BOOL0_IO_TIMEOUT_UNKNOWN_INFLIGHT "+label+" after "+timeoutMs+"ms; no retry")),timeoutMs);})]);}
 finally{if(timer!==undefined)clearTimeout(timer);}
}
async function executeBool0CaptureFirstRecovery(ready,io,memory,progress){
"use strict";
const base="reports/bool25_window0_complete_receipt_v1/actual-50480264494-root-reception-v3",prefix="bool0-captured-v3:",need=(ok,label)=>{if(!ok)throw Error("Bool0 explicit captured recovery driver: "+label);},bounded=boundedBool0IO;
need(ready&&ready.schema==="heptatorch.bool25.window0.capture-first-recovery-ready.v1","fixed recovery ready");
need(io&&typeof io.read==="function"&&typeof io.create==="function"&&memory&&typeof memory.set==="function"&&typeof memory.get==="function"&&typeof progress==="function","explicit hosted IO/session/progress capabilities");
need(memory.get(prefix+"execution-started")===undefined,"no previously admitted execution in this namespace; no restart inferred from missing in-flight progress");
memory.set(prefix+"execution-started",{status:"STARTED_EXPLICIT_HOST_RECEIPT",prior_v2_final_result:"UNKNOWN",original_entry_invoked:false,automatic_retry:false});
let U=null,UTF8=null,Git=null,entryInvoked=false,memberCallbacks=0,entryResultCaptured=false,entryStatus=null,unknownIO=null,verifiedRows=[],sourceRows=[];
function capture(key,value){
 const returned=memory.set(prefix+key,value);
 need(!returned||typeof returned.then!=="function","session capture is synchronous");
 if(key===base+"/memory/entry-call-started")entryInvoked=true;
 if(key.startsWith(base+"/memory/members/"))memberCallbacks++;
 if(key===base+"/memory/complete-entry-result"){entryResultCaptured=true;entryStatus=value&&value.status;}
}
async function bootstrapRead(pin){const raw=await bounded(()=>io.read(pin.blob_sha),"bootstrap "+pin.blob_sha,45000);need(typeof raw==="string","complete bootstrap text");return raw;}
try{
 const identityRaw=await bootstrapRead(ready.identity);U=new Function(identityRaw)();
 need(U.identity(identityRaw).bytes===ready.identity.bytes&&U.identity(identityRaw).sha256===ready.identity.sha256,"complete original identity source");
 async function read(pin){
  const raw=await bounded(()=>io.read(pin.blob_sha),"read "+pin.blob_sha,45000),actual=U.identity(raw);
  need(typeof raw==="string"&&actual.bytes===pin.bytes&&actual.sha256===pin.sha256,"whole fixed source/input "+pin.blob_sha);sourceRows.push({blob_sha:pin.blob_sha,...actual});return raw;
 }
 const boundedRaw=await read(ready.bounded_io),harnessRaw=await read(ready.complete_harness),entryRaw=await read(ready.original_entry),utf8Raw=await read(ready.utf8),gitRaw=await read(ready.git_identity),packetRaw=await read(ready.original_actual_inputs),recoveryRaw=await read(ready.complete_recovery_inputs);
 UTF8=new Function(utf8Raw+"\nreturn createStrictUtf8;")()();Git=new Function("return ("+gitRaw+");")()(UTF8);
 for(const [raw,pin]of [[identityRaw,ready.identity],[boundedRaw,ready.bounded_io],[harnessRaw,ready.complete_harness],[entryRaw,ready.original_entry],[utf8Raw,ready.utf8],[gitRaw,ready.git_identity],[packetRaw,ready.original_actual_inputs],[recoveryRaw,ready.complete_recovery_inputs]])
  need(Git.gitBlob(UTF8.encode(raw))===pin.blob_sha,"whole fixed source/input Git identity");
 capture("complete-execution-source-identities",sourceRows);
 const packet=JSON.parse(packetRaw),recovery=JSON.parse(recoveryRaw),module=new Function(harnessRaw+"\nreturn {receiveBoolWindow0Actual,persistBoolWindow0ActualCapture};")();
 async function freeze(path,raw){
  const identity=U.identity(raw);need(typeof raw==="string"&&identity.bytes<=675000&&path.startsWith(base+"/"),"fixed output namespace and675000byte full piece");
  const expectedGit=Git.gitBlob(UTF8.encode(raw));
  capture("write-intent/"+path,{path,raw,identity,expected_git_blob_sha:expectedGit,phase:"BEFORE_CREATE",unknown_inflight:false});
  try{
   const blob=await bounded(()=>io.create(raw),"create "+path,45000);need(typeof blob==="string"&&blob===expectedGit,"created exact expected immutable Git blob");
   capture("created-before-readback/"+path,{path,blob,...identity,expected_git_blob_sha:expectedGit,whole_readback:false});
   const observed=await bounded(()=>io.read(blob),"whole-readback "+path,45000);
   need(observed===raw&&U.identity(observed).bytes===identity.bytes&&U.identity(observed).sha256===identity.sha256,"entire piece readback");
   const row={path,blob,...identity,whole_readback:true};verifiedRows.push(row);capture("complete-verified-output-rows",verifiedRows);return row;
  }catch(error){
   unknownIO={path,expected_git_blob_sha:expectedGit,identity,complete_error:String(error),complete_stack:String(error&&error.stack||""),unknown_inflight:/BOOL0_IO_TIMEOUT_UNKNOWN_INFLIGHT/.test(String(error)),automatic_create_retry:false,read_only_expected_SHA_probe_allowed:true};
   capture("last-output-IO-failure",unknownIO);throw error;
  }
 }
 const api={identity:U,read:sha=>bounded(()=>io.read(sha),"preload "+sha,45000),freeze,capture,progress};
 const start={schema:"heptatorch.bool25.window0.capture-first-execution-start.v1",original_entry:ready.original_entry,original_actual_inputs:ready.original_actual_inputs,complete_harness:ready.complete_harness,complete_recovery_inputs:ready.complete_recovery_inputs,original_failed_publication:"655cec012ed05880cc8a1062ad5e10ae43fa96ce",input_recovery_publication:"bad9a909895f1681f3ed5c4468f9efe2a3e69449",per_IO_timeout_ms:45000,unknown_IO_automatic_retries:0,entry_result_capture_before_output_persistence:true,complete_callback_metadata_capture_before_output_persistence:true,original_decoder_unmodified:true,original_application_or_CI_reexecuted:false};
 capture("START",start);await freeze(base+"/START.json",JSON.stringify(start,null,2)+"\n");
 const result=await module.receiveBoolWindow0Actual(api,packet,entryRaw,utf8Raw,recovery);capture("complete-driver-result",result);
 const terminal={schema:"heptatorch.bool25.window0.capture-first-driver-terminal.v1",status:result.status,original_entry_result_status:entryStatus,entry_result_captured_before_remote_save:entryResultCaptured,original_entry_invoked:entryInvoked,member_callbacks:memberCallbacks,complete_original_member_count:result.original_member_count,complete_original_bytes:result.complete_original_bytes,complete_storage_receipt:result.final_document,verified_output_rows:verifiedRows.length,automatic_unknown_IO_retries:0,new_native_or_CI_execution:false,archived_code_executed:false};
 capture("TERMINAL",terminal);return terminal;
}catch(error){
 const terminal={schema:"heptatorch.bool25.window0.capture-first-driver-terminal.v1",status:"HOLD_CAPTURED_HOST_OR_STORAGE_FAILURE",complete_error:String(error),complete_stack:String(error&&error.stack||""),original_entry_invoked:entryInvoked,member_callbacks:memberCallbacks,entry_result_captured_before_remote_save:entryResultCaptured,original_entry_result_status:entryStatus,unknown_output_IO:unknownIO,complete_verified_output_rows:verifiedRows,complete_execution_sources:sourceRows,automatic_unknown_IO_retries:0,original_native_or_CI_execution:false,original_failure_reclassified:false};
 capture("TERMINAL",terminal);return terminal;
}
}
