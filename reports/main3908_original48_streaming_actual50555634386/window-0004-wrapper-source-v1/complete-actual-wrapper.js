async function runMain3908Fixed1071Window4ActualOnce(bundle,io){
"use strict";
const key="R1071:WINDOW4_OUTER_ONCE",reads=[];
if(io.load(key)||io.load("FIXED1071_ACTUAL_WINDOW:4"))throw Error("window4 already entered or stopped; no restart");
io.store(key,{status:"ENTERED_ONCE",complete_START:bundle.complete_START,complete_input:bundle.complete_actual_input});
async function read(pin){
 const event={ordinal:reads.length,pin,status:"STARTED"};reads.push(event);
 let response;
 try{response=await io.tools.mcp__codex_apps__github_fetch_blob({repository_full_name:"TrillionniumFoundation/HeptaTorch",blob_sha:pin.blob_sha});}
 catch(error){event.status="FAILED_TOOL";event.error={message:String(error),stack:error.stack||null};throw error;}
 io.store(key+":LAST_UNVALIDATED_READ",{pin,complete_response:response});
 try{
  const raw=response.structuredContent&&response.structuredContent.content;
  if(typeof raw!=="string")throw Error("entire source or input body unavailable");
  const h=io.identity.identity(raw);
  if(h.bytes!==pin.bytes||h.sha256!==pin.sha256||io.gitBlobSha(raw)!==pin.blob_sha)throw Error("entire source or input identity mismatch");
  event.status="PASS_COMPLETE_BYTES_AND_GIT";io.store(key+":LAST_UNVALIDATED_READ",{pin,verified:true,complete_response:null});return raw;
 }catch(error){event.status="FAILED_READBACK";event.error={message:String(error),stack:error.stack||null};event.complete_tool_response=response;throw error;}
}
let result,prior853=null;
try{
 if(bundle.complete_loader.blob_sha!=="62cd382bc8ecc14f78ff9cefc76409fb210bf909"||bundle.complete_profile.blob_sha!=="a636b0411235bbf580bd80773c77b1f3bfa35af4")throw Error("Root-approved exact loader and window4 profile");
 const input=JSON.parse(await read(bundle.complete_actual_input));
 if(input.window_input.window!==4||JSON.stringify(input.window_input.execution_start)!==JSON.stringify(bundle.complete_START)||JSON.stringify(input.complete_profile)!==JSON.stringify(bundle.complete_profile))throw Error("complete one-window actual input and independent START");
 const bare={window:input.window_input.window,complete_official_pins:input.window_input.complete_official_pins,prior_part_receipt_pins:input.window_input.prior_part_receipt_pins||{},complete_host_profile:input.window_input.complete_host_profile};
 const bareIdentity=io.identity.identity(JSON.stringify(bare)+"\n");
 if(bareIdentity.bytes!==1004||bareIdentity.sha256!=="03b9516d1f6c90abfe439935565d1d91cce9d7da4e60ac83ab5f11f280644194")throw Error("complete fixed W4 future bare input including incoming853");
 const priorPin=bundle.complete_prior_part853_index;
 if(!priorPin||priorPin.blob_sha!=="2146b42244c2086a0ac8e19eec35125b08e6ab19"||priorPin.bytes!==1909||priorPin.sha256!=="ea1694596f01e6c4a0e704652b74b8d108328b75bbe8c3e8cc0ee54931a169df"||JSON.stringify(input.window_input.prior_part_receipt_pins)!==JSON.stringify({"853":priorPin}))throw Error("complete real prior853 index bound before actual loader");
 const priorRaw=await read(priorPin);
 prior853={complete_index:priorPin,complete_raw:priorRaw,complete_identity:io.identity.identity(priorRaw)};
 const source=await read(bundle.complete_loader);
 const entry=new Function(source+";return loadMain3908Fixed1071Host;")();
 result=await entry(input,{read,tools:io.tools,load:io.load,store:io.store},{execute_actual_window_bytes:true});
}catch(error){
 const parts=[],files=[];
 for(let i=854;i<=867;i++){const p=io.load("R1071:PART:"+i);if(p)parts.push({ordinal:i,...p});}
 for(let i=814;i<=816;i++){const f=io.load("R1071:WHOLE_FILE:"+i);if(f)files.push({ordinal:i,...f});}
 result={schema:"heptatorch.main3908.fixed1071.window4.outer-failure.v1",status:"FAIL_OUTER_WINDOW4_RECEPTION_STOPPED",error:{name:error.name||null,message:String(error),stack:error.stack||null},complete_prior_part853:prior853,complete_prior_part853_pin:bundle.complete_prior_part853_index,complete_saved_part_indexes:parts,complete_saved_whole_file_receipts:files,complete_entry_guard:io.load("FIXED1071_ACTUAL_WINDOW:4")||null,complete_window_result:io.load("R1071:WINDOW_RESULT_PENDING:4")||null,complete_failure:io.load("R1071:WINDOW_FAILURE_PENDING:4")||null,complete_failure_export_error:io.load("R1071:WINDOW_FAILURE_EXPORT_ERROR:4")||null,complete_pending_IO:io.load("R1071:WINDOW_IO_PENDING:4")||null,complete_wrapper_last_read:io.load(key+":LAST_UNVALIDATED_READ")||null,no_retry:true};
}
const status=result.complete_result?result.complete_result.status:result.status;
const outer={schema:"heptatorch.main3908.fixed1071.window4.complete-actual-outer.v1",status,complete_bundle:bundle,complete_prior_part853:prior853,complete_loader_input_reads:reads,complete_result:result,original_windows0_and1_and2_and3_restarted:false,window5_started:false,originalZIP_or_TAR_redecoded:false,native_or_Torch_executed:false,numerical_semantics_executed:false};
const raw=JSON.stringify(outer,null,2)+"\n";
io.store(key+":COMPLETE_OUTER",{complete_raw:raw,complete_identity:io.identity.identity(raw)});
const pin=await io.publish(raw,"window4/complete-outer-result.json");
io.store(key+":COMPLETE_OUTER",{complete_outer:pin,complete_raw:null});
io.store(key,{status,complete_outer:pin,no_retry:true});
const terminal=result.complete_result||result;
return{status,complete_outer:pin,complete_terminal:terminal.complete_terminal||null,complete_failure:terminal.complete_failure||null,original_parts:terminal.original_part_count===undefined?null:terminal.original_part_count,finished_files:terminal.finished_whole_file_count===undefined?null:terminal.finished_whole_file_count};
}
