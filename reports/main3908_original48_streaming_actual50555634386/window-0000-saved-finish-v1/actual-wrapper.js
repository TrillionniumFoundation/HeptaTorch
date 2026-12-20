async function runSavedWindow0ActualOnce(bundle,io){
"use strict";
const key="R1071:SAVED_FINISH_WRAPPER_ONCE",reads=[];
if(io.load(key))throw Error("saved-only actual wrapper already entered; read-only recovery required");
io.store(key,{status:"ENTERED_ONCE",complete_START:bundle.complete_START,complete_input:bundle.complete_actual_input});
async function read(pin,label){
 const response=await io.tools.mcp__codex_apps__github_fetch_blob({repository_full_name:"TrillionniumFoundation/HeptaTorch",blob_sha:pin.blob_sha});
 io.store(key+":LAST_UNVALIDATED_READ",{pin,label,complete_response:response});
 const raw=response.structuredContent&&response.structuredContent.content;
 if(typeof raw!=="string")throw Error("actual wrapper complete immutable input unavailable");
 const h=io.identity.identity(raw);
 if(h.bytes!==pin.bytes||h.sha256!==pin.sha256||io.gitBlobSha(raw)!==pin.blob_sha)throw Error("actual wrapper complete immutable identity mismatch");
 reads.push({label,pin});io.store(key+":LAST_UNVALIDATED_READ",{pin,label,complete_response:null,verified:true});return raw;
}
let result;
try{
 if(bundle.complete_program.blob_sha!=="ddef020576b61582c9d19a00cefb16e428cf0016")throw Error("one Root-approved saved-only production source");
 const raw=await read(bundle.complete_actual_input,"entire actual input"),input=JSON.parse(raw);
 if(JSON.stringify(input.complete_continuation_START)!==JSON.stringify(bundle.complete_START))throw Error("exact durable START pin");
 const source=await read(bundle.complete_program,"entire fixed production source");
 const entry=new Function(source+";return finishMain3908Fixed1071Window0SavedParts;")();
 result=await entry(input,{tools:io.tools,load:io.load,store:io.store,progress:io.progress},{finish_existing_saved_parts:true});
}catch(error){
 const newFiles=[];
 for(let i=43;i<254;i++){const row=io.load("FIXED1071_SAVED_WINDOW0_FINISH:WHOLE:"+i);if(row)newFiles.push({ordinal:i,...row});}
 result={status:"FAIL_OUTER_SAVED_FINISH_STOPPED",error:{message:String(error),stack:error.stack},complete_new_finished_receipt_pins:newFiles,
 complete_entry_last_read:io.load("FIXED1071_SAVED_WINDOW0_FINISH:LAST_UNVALIDATED_READ"),
 complete_wrapper_last_read:io.load(key+":LAST_UNVALIDATED_READ"),
 complete_pending_failure:io.load("FIXED1071_SAVED_WINDOW0_FINISH:PENDING_FAILURE"),
 complete_pending_terminal:io.load("FIXED1071_SAVED_WINDOW0_FINISH:PENDING_TERMINAL"),
 complete_pending_IO:io.load("FIXED1071_SAVED_WINDOW0_FINISH:PENDING_IO"),
 complete_entry_guard:io.load("FIXED1071_SAVED_WINDOW0_FINISH:GUARD"),automatic_retry:false};
}
const outer={schema:"heptatorch.main3908.fixed1071.saved-window0.actual-outer.v1",status:result.status,complete_bundle:bundle,complete_wrapper_input_reads:reads,complete_result:result,
 original_failure_reclassified:false,original_window_restarted:false,window1_started:false,native_or_Torch_executed:false,numerical_semantics_checked:false};
const raw=JSON.stringify(outer,null,2)+"\n";io.store(key+":COMPLETE_OUTER",{complete_raw:raw});
const pin=await io.publish(raw,"window0-saved-finish/complete-outer-result.json");
io.store(key+":COMPLETE_OUTER",{complete_outer:pin,complete_raw:null});io.store(key,{status:result.status,complete_outer:pin,automatic_retry:false});
return{status:result.status,complete_outer:pin,complete_terminal:result.complete_terminal||null,complete_failure:result.complete_failure||null,
 new_files:result.newly_finished_whole_files===undefined?(result.complete_new_finished_files||result.complete_new_finished_receipt_pins||[]).length:result.newly_finished_whole_files};
}
