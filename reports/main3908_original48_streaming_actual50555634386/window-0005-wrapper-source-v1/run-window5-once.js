async function runMain3908Fixed1071Window5ActualOnce(bundle,io){
"use strict";
const key="R1071:WINDOW5_OUTER_ONCE",reads=[];
if(io.load(key)||io.load("FIXED1071_ACTUAL_WINDOW:5"))throw Error("window5 already entered or stopped; no restart");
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
let result,previousTerminal=null;const priorIndexes=[];
try{
 if(bundle.complete_loader.blob_sha!=="62cd382bc8ecc14f78ff9cefc76409fb210bf909"||bundle.complete_profile.blob_sha!=="a636b0411235bbf580bd80773c77b1f3bfa35af4")throw Error("Root-approved exact loader and window5 profile");
 const input=JSON.parse(await read(bundle.complete_actual_input));
 if(input.window_input.window!==5||JSON.stringify(input.window_input.execution_start)!==JSON.stringify(bundle.complete_START)||JSON.stringify(input.complete_profile)!==JSON.stringify(bundle.complete_profile))throw Error("complete one-window actual input and independent START");
 const bare={window:input.window_input.window,complete_official_pins:input.window_input.complete_official_pins,prior_part_receipt_pins:input.window_input.prior_part_receipt_pins||{},complete_host_profile:input.window_input.complete_host_profile};
 const bareIdentity=io.identity.identity(JSON.stringify(bare)+"\n");
 if(bareIdentity.bytes!==1759||bareIdentity.sha256!=="09b05981c53c575206c28021ca90bc1788023bf4f18f7f0ee9d4d51008b0a5ee")throw Error("complete fixed W5 future bare input including incoming862..867");
 const expectedPriorPins={"862":{"blob_sha":"2229c4b96472d4bda02bdc374ea80634281a5df5","bytes":1931,"sha256":"3848bd42015934f2f570cdec83263235ce54d63a2bb8a67e85fe62c315caa1f5"},"863":{"blob_sha":"f1015cc85de71602f2dcc54d102a767ac6586d89","bytes":1937,"sha256":"aa22ef326e9d292525b72d4358a09f1c00979e9834f032d6adc5a758e2642824"},"864":{"blob_sha":"eb1f3634b3ed0e849cfe1f002e03e3c91265a1e7","bytes":1938,"sha256":"471fee47a4d8874b3ff44f304f49e69849e5995b3243bcb2602954c39c868d00"},"865":{"blob_sha":"efdffa9f867beffa0ceaf46a7c881e6cd053302e","bytes":1938,"sha256":"e83aa1a422682b7d0edd944d39ab8ccd612c17678ca9a419bada5aa58a54ae87"},"866":{"blob_sha":"a8652aa00ff51dcdfb71b70afcb0c471fd92882f","bytes":1938,"sha256":"735ccfbfe63ae81f616ab7b2a237bb033f78e41e60224c8725b1e50dc0765640"},"867":{"blob_sha":"9a48827c9ec615545cd27f9a663321ac08f6ebbd","bytes":1936,"sha256":"329a94a51ec49b2e6fd005aa723e7fa88e1a3197ed816c0ec21431063c54c2e5"}},expectedTerminalPin={"blob_sha":"1fd833355b7d4489b3883fc6d5e658b077ff365c","bytes":6802,"sha256":"2e217ac20a11bc4da9077e930a41868ad88c31ab096472e62161a9fcfdcf86a8"},expectedPreviousSTART={"blob_sha":"b4f9b82a4d5594aca47e74d131930d1c053e33f3","bytes":1694,"sha256":"abf9623c758bac574571e86112c5ef807360da3b0f73fd71d39f55dfb0ee5bd7"};
 const pinEq=(x,y)=>!!x&&!!y&&x.blob_sha===y.blob_sha&&x.bytes===y.bytes&&x.sha256===y.sha256;
 if(JSON.stringify(input.window_input.prior_part_receipt_pins)!==JSON.stringify(expectedPriorPins)||JSON.stringify(bundle.complete_prior_part_indexes)!==JSON.stringify(expectedPriorPins)||!pinEq(bundle.complete_previous_window_terminal,expectedTerminalPin))throw Error("exact six real W4 prior indexes and complete previous terminal bound before loader");
 const terminalRaw=await read(expectedTerminalPin),terminal=JSON.parse(terminalRaw);
 if(terminal.schema!=="heptatorch.main3908.fixed1071.actual-window-terminal.v1"||terminal.status!=="PASS_COMPLETE_ORIGINAL_WINDOW_AND_FINISHED_FILE_BYTES_ONLY"||terminal.window!==4||terminal.original_part_count!==14||terminal.finished_whole_file_count!==3||!pinEq(terminal.complete_start,expectedPreviousSTART)||terminal.full_application_qualified!==false)throw Error("complete successful W4 byte-only terminal");
 previousTerminal={complete_terminal:expectedTerminalPin,complete_raw:terminalRaw,complete_identity:io.identity.identity(terminalRaw)};
 for(let ordinal=862;ordinal<=867;ordinal++){
  const priorPin=expectedPriorPins[String(ordinal)],priorRaw=await read(priorPin),record=JSON.parse(priorRaw),matching=terminal.complete_part_indexes.filter(r=>r.ordinal===ordinal);
  if(matching.length!==1||!pinEq(matching[0].complete_index,priorPin)||matching[0].file_ordinal!==817||matching[0].part_index!==ordinal-862||record.schema!=="heptatorch.main3908.fixed1071.complete-part-index.v1"||record.original_run!==50555634386||record.complete_part.ordinal!==ordinal||record.complete_part.window!==4||record.complete_part.file_ordinal!==817||record.complete_part.part_index!==ordinal-862||record.complete_part.start!==675000*(ordinal-862)||record.complete_part.end_exclusive!==675000*(ordinal-861)||record.complete_part.raw_identity.bytes!==675000||!pinEq(record.complete_start,expectedPreviousSTART)||JSON.stringify(record.complete_data_plan)!==JSON.stringify(terminal.complete_data_plan)||record.all_original_byte_hashes_and_roundtrip_verified!==true||record.native_or_application_qualified!==false)throw Error("complete prior index and W4 terminal association "+ordinal);
  priorIndexes.push({ordinal,complete_index:priorPin,complete_raw:priorRaw,complete_identity:io.identity.identity(priorRaw)});
 }
 const source=await read(bundle.complete_loader);
 const entry=new Function(source+";return loadMain3908Fixed1071Host;")();
 result=await entry(input,{read,tools:io.tools,load:io.load,store:io.store},{execute_actual_window_bytes:true});
}catch(error){
 const parts=[],files=[];
 for(let i=868;i<=892;i++){const p=io.load("R1071:PART:"+i);if(p)parts.push({ordinal:i,...p});}
 for(let i=817;i<=817;i++){const f=io.load("R1071:WHOLE_FILE:"+i);if(f)files.push({ordinal:i,...f});}
 result={schema:"heptatorch.main3908.fixed1071.window5.outer-failure.v1",status:"FAIL_OUTER_WINDOW5_RECEPTION_STOPPED",error:{name:error.name||null,message:String(error),stack:error.stack||null},complete_previous_window_terminal:previousTerminal,complete_prior_part_indexes:priorIndexes,complete_prior_part_index_pins:bundle.complete_prior_part_indexes,complete_previous_window_terminal_pin:bundle.complete_previous_window_terminal,complete_saved_part_indexes:parts,complete_saved_whole_file_receipts:files,complete_entry_guard:io.load("FIXED1071_ACTUAL_WINDOW:5")||null,complete_window_result:io.load("R1071:WINDOW_RESULT_PENDING:5")||null,complete_failure:io.load("R1071:WINDOW_FAILURE_PENDING:5")||null,complete_failure_export_error:io.load("R1071:WINDOW_FAILURE_EXPORT_ERROR:5")||null,complete_pending_IO:io.load("R1071:WINDOW_IO_PENDING:5")||null,complete_wrapper_last_read:io.load(key+":LAST_UNVALIDATED_READ")||null,no_retry:true};
}
const status=result.complete_result?result.complete_result.status:result.status;
const outer={schema:"heptatorch.main3908.fixed1071.window5.complete-actual-outer.v1",status,complete_bundle:bundle,complete_previous_window_terminal:previousTerminal,complete_prior_part_indexes:priorIndexes,complete_loader_input_reads:reads,complete_result:result,original_windows0_and1_and2_and3_and4_restarted:false,window6_started:false,originalZIP_or_TAR_redecoded:false,native_or_Torch_executed:false,numerical_semantics_executed:false};
const raw=JSON.stringify(outer,null,2)+"\n";
io.store(key+":COMPLETE_OUTER",{complete_raw:raw,complete_identity:io.identity.identity(raw)});
const pin=await io.publish(raw,"window5/complete-outer-result.json");
io.store(key+":COMPLETE_OUTER",{complete_outer:pin,complete_raw:null});
io.store(key,{status,complete_outer:pin,no_retry:true});
const terminal=result.complete_result||result;
return{status,complete_outer:pin,complete_terminal:terminal.complete_terminal||null,complete_failure:terminal.complete_failure||null,original_parts:terminal.original_part_count===undefined?null:terminal.original_part_count,finished_files:terminal.finished_whole_file_count===undefined?null:terminal.finished_whole_file_count};
}
