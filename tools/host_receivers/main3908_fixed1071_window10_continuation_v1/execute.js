function createMain3908Window10BoundedExecutor(C,IO){
"use strict";
const {U,parseJSON,git,Plan,token,context,profile,profile_pin,makeSaved,makeWindow}=C,eq=Plan.equal;
const namespace="main3908-fixed1071:window10-bounded-continuation-v1",guard="main3908-global1071:window10-bounded-continuation-v1",authorization="ROOT_REVIEWED_FIXED1071_WINDOW10_BOUNDED_CONTINUATION_V1";
const retained=new Map(),captureFailures=[];let invoked=false,Saved=null,partIndexes=[],wholeFiles=[],windowPin=null,logReads=0,windowCalls=0,stage="SOURCE_READY";
function need(v,m){if(!v)throw Error("W10 bounded continuation: "+m);}
function id(p){return{bytes:p.bytes,sha256:p.sha256};}
function pin(p){need(p&&/^[0-9a-f]{40}$/.test(p.blob_sha)&&Number.isSafeInteger(p.bytes)&&p.bytes>=0&&/^[0-9a-f]{64}$/.test(p.sha256),"whole immutable pin");return p;}
function decode(raw){const p=parseJSON(raw);need(p.stats.complete_parse&&p.stats.duplicate_keys_rejected&&p.stats.all_unsafe_numeric_lexemes_preserved,"complete lossless actual metadata");return p.value;}
function describe(error){
 if(error===undefined)return{thrown_type:"undefined"};
 if(error===null)return{thrown_type:"null",complete_value:null};
 if(typeof error!=="object")return{thrown_type:typeof error,complete_value:typeof error==="bigint"?error.toString():error};
 const own={};for(const key of Object.getOwnPropertyNames(error)){const d=Object.getOwnPropertyDescriptor(error,key);if(d&&Object.hasOwn(d,"value"))own[key]=d.value===undefined?{explicit_type:"undefined"}:d.value;}
 return{thrown_type:"object",name:String(error.name||"Error"),message:String(error.message||error),complete_stack:typeof error.stack==="string"?error.stack:null,complete_own_data_properties:own};
}
function retain(label,value){
 retained.set(label,value);
 try{IO.capture(label,value);}catch(e){const f={label,complete_value:value,complete_capture_exception:describe(e)};captureFailures.push(f);const x=Error("complete local capture retained but external capture failed");x.complete_capture_failure=f;throw x;}
}
function bare(input){return{schema:"heptatorch.main3908.window10.bounded-continuation-input.v1",complete_profile:input.complete_profile,namespace:input.namespace};}
function goValue(input,sourcePublication){
 need(typeof sourcePublication==="string"&&/^[0-9a-f]{40}$/.test(sourcePublication),"actual published continuation source commit");
 return{schema:"heptatorch.main3908.window10.bounded-continuation-GO.v1",status:"AUTHORIZE_ONE_NEW_BOUNDED_CONTINUATION",authorization,source_publication:sourcePublication,complete_source_profile:input.complete_profile,complete_input_identity:U.identity(JSON.stringify(bare(input))+"\n"),namespace,complete_old_START:context.model.original_start,complete_readonly_recovery:profile.fixed.readonly_recovery,original_execution_cell:"g9:260",original_execution_status:"UNKNOWN",old_executor_restart_authorized:false,historical_readonly_stream_calls:30,allowed_new_stream_ordinals:[1019,1020,1021,1022],reuse_only_part_ordinals:Array.from({length:27},(_,i)=>992+i),new_continuation_invocations:1,original_log_API_calls_authorized:0,original_ZIP_or_TAR_reads_authorized:0,native_or_Torch_executions_authorized:0,unknown_create_requires_stop:true};
}
function startValue(input){
 return{schema:"heptatorch.main3908.window10.bounded-continuation-START.v1",status:"START_NEW_BOUNDED_CONTINUATION",authorization,window:10,complete_GO:input.complete_GO,complete_input_identity:U.identity(JSON.stringify(bare(input))+"\n"),complete_source_profile:input.complete_profile,namespace,complete_old_START:context.model.original_start,complete_readonly_recovery:profile.fixed.readonly_recovery,original_execution_status:"UNKNOWN",old_executor_restarted:false,only_new_stream_ordinals:[1019,1020,1021,1022],one_new_continuation_only:true};
}
function requirements(input){
 need(input&&input.schema==="heptatorch.main3908.window10.bounded-continuation-input.v1"&&eq(input.complete_profile,profile_pin)&&input.namespace===namespace,"fixed source-bound continuation input");
 return{schema:"heptatorch.main3908.window10.bounded-continuation-pending.v1",status:"HOLD_SEPARATE_ROOT_GO_AND_DURABLE_NEW_START_REQUIRED",authorization,namespace,guard,complete_input_identity:U.identity(JSON.stringify(bare(input))+"\n"),original_execution_status:"UNKNOWN",complete_old_START:context.model.original_start,complete_readonly_recovery:profile.fixed.readonly_recovery,expected_reused_parts:27,expected_new_streams:4,expected_finished_files:[840],outgoing_part_ordinals:Array.from({length:30},(_,i)=>993+i),historical_readonly_stream_calls:30,old_executor_called:false,actual_START_created:false,original_log_reads:0,original_stream_decodes:0};
}
async function publishJSON(label,value){
 const raw=JSON.stringify(value)+"\n",expected={blob_sha:git(raw),...U.identity(raw)};
 retain("pending/"+label,{complete_raw:raw,complete_expected:expected});
 const result=await IO.publish(label,raw,expected);
 need(result.blob_sha===expected.blob_sha&&eq(id(result),id(expected))&&result.complete_remote_readback_verified===true,"entire new metadata readback "+label);
 retain("pending/"+label,{complete_raw:null,complete_saved:result});return result;
}
function snapshot(){return{stage,complete_local_captures:Object.fromEntries(retained),complete_capture_failures:captureFailures.slice(),complete_IO:IO.audit(),complete_IO_captured_state:IO.capturedState(),complete_part_indexes:partIndexes.slice(),complete_finished_files:wholeFiles.slice(),complete_window_result:windowPin,original_log_blob_reads:logReads,new_window_invocations:windowCalls,complete_saved_sources_audit:Saved?Saved.audit():null,original_execution_status:"UNKNOWN",old_executor_called:false,old_START_or_guard_modified:false};}
async function run(input,options){
 const pending=requirements(input);
 if(!options||options.execute_actual_continuation!==true)return pending;
 need(!invoked,"this continuation factory has already been invoked");invoked=true;
 let actual=null;
 try{
  stage="VALIDATE_NEW_GO_AND_START";pin(input.complete_GO);pin(input.execution_start);
  need(input.execution_start.blob_sha!==profile.fixed.old_START.blob_sha&&input.complete_GO.blob_sha!==profile.fixed.old_GO.blob_sha,"never reuse the original GO or START");
  const goRaw=await IO.read(input.complete_GO,"complete-new-GO"),go=decode(goRaw);
  need(eq(go,goValue(input,go.source_publication)),"every field of the new source-bound GO");
  const startRaw=await IO.read(input.execution_start,"complete-new-START"),start=decode(startRaw);
  need(eq(start,startValue(input)),"every field of the independently durable new START");
  const previous=await IO.claim(guard);need(previous===null,"new namespace may be claimed only once");
  retain("admitted-new-START",{complete_GO:input.complete_GO,complete_START:input.execution_start,complete_GO_raw:goRaw,complete_START_raw:startRaw,complete_old_START:context.model.original_start,complete_recovery:profile.fixed.readonly_recovery});
  const d=Plan.data(token),pw=d.plan.complete_windows[10];
  need(eq(pw,context.complete_source_plan_window)&&eq(pw.complete_part_ordinals.map(o=>d.plan.complete_parts[o]),context.model.parts),"complete original admitted Plan and every original window interval");
  need(eq(d.pins.plan,context.model.data_plan)&&eq(pw.file_ordinals,[840,841])&&eq(d.plan.complete_files[840].complete_parts,[context.model.parts[0]])&&d.plan.complete_files[840].complete_identity.bytes===354565,"exact original whole-file finish and no incoming carry");
  stage="READ_EXISTING_METADATA_AND_FROZEN_OFFICIALS";
  Saved=makeSaved(context.model,IO);await Saved.initialize();
  actual={window:10,complete_originals:{},complete_identities:{}};
  for(const name of ["run","jobs","artifacts","log"]){
   const p=context.original_official_pins[name];
   if(name==="log"){need(logReads===0,"one frozen log blob read in this independent continuation");logReads++;}
   actual.complete_originals[name]=await IO.read(p,"fixed-official/"+name);
   actual.complete_identities[name]=id(p);
  }
  const Window=makeWindow(Saved);stage="VERIFY_SAVED27_AND_DECODE_ONLY_REMAINING4";windowCalls++;
  const output=await Window.receiveWindow(token,actual,{
   publish:(raw,label)=>Saved.publish(raw,label),
   capturePart:async(receipt)=>{
    retain("last-complete-part",{complete_part:receipt});
    const existing=Saved.priorIndex(receipt);
    if(existing){partIndexes.push(existing);retain("complete-index-progress",{complete_part_indexes:partIndexes.slice(),prior_reused_unchanged:true});return;}
    need(receipt.ordinal===1019+partIndexes.filter(r=>r.ordinal>=1019).length&&receipt.ordinal<=1022,"only four new independent part indexes");
    const record={schema:"heptatorch.main3908.fixed1071.complete-part-index.v1",original_run:50555634386,complete_data_plan:d.pins.plan,complete_start:input.execution_start,complete_part:receipt,all_original_byte_hashes_and_roundtrip_verified:true,native_or_application_qualified:false,independent_continuation:{complete_GO:input.complete_GO,complete_old_START:context.model.original_start,complete_readonly_recovery:profile.fixed.readonly_recovery,original_execution_status:"UNKNOWN",original_executor_completed:false}};
    const p=await publishJSON("part-index-"+String(receipt.ordinal).padStart(4,"0"),record);
    partIndexes.push({ordinal:receipt.ordinal,file_ordinal:receipt.file_ordinal,part_index:receipt.part_index,complete_index:p});
    retain("complete-index-progress",{complete_part_indexes:partIndexes.slice(),prior_reused_unchanged:true});
   },
   captureFinal:value=>retain("complete-window-return",{complete_raw:JSON.stringify(value)+"\n",complete_identity:U.identity(JSON.stringify(value)+"\n")})
  });
  actual.complete_originals=null;
  const savedAudit=Saved.complete();
  need(eq(partIndexes.map(r=>r.ordinal),Array.from({length:31},(_,i)=>992+i)),"all31 durable indexes with independent provenance");
  const provenance={schema:"heptatorch.main3908.window10.bounded-continuation-provenance.v1",complete_new_GO:input.complete_GO,complete_new_START:input.execution_start,complete_old_START:context.model.original_start,complete_readonly_recovery:profile.fixed.readonly_recovery,original_execution_cell:"g9:260",original_execution_status:"UNKNOWN",old_executor_completed:false,old_executor_restarted:false,old_guard_modified:false,historical_readonly_recovery_stream_calls:30,historical_readonly_recovery_order:"two metadata,27 previously saved parts,then unsaved1019",current_log_blob_reads:logReads,current_original_job_log_API_calls:0,current_new_stream_ordinals:[1019,1020,1021,1022],current_saved_part_verification_count:27,current_metadata_inflate_calls:0,current_prior27_inflate_calls:0,complete_saved_sources_audit:savedAudit,original_CollectionJoin_compatibility:"unchanged byte-only terminal schema; this is a new completion, not the old executor terminal"};
  const windowValue={...output,complete_independent_continuation:provenance};
  retain("complete-window-with-provenance",{complete_raw:JSON.stringify(windowValue)+"\n",complete_identity:U.identity(JSON.stringify(windowValue)+"\n")});
  windowPin=await publishJSON("complete-original-window",windowValue);
  stage="FINALIZE_ONLY_COMPLETE_FILE840_FROM_SAVED_PART992";
  const complete=await Window.finalizeFile(token,840,[output.complete_parts[0]],{read:p=>IO.read(p,"whole-file840/saved-part992"),publish:async(raw,label)=>{const expected={blob_sha:git(raw),...U.identity(raw)};retain("pending/"+label,{complete_raw:raw,complete_expected:expected});const p=await IO.publish(label,raw,expected);retain("pending/"+label,{complete_raw:null,complete_saved:p});return p;}});
  wholeFiles.push({ordinal:840,path:complete.path,kind:complete.kind,complete_original_identity:complete.complete_original_identity,complete_receipt:complete.complete_receipt_blob});
  const carry=partIndexes.filter(r=>r.ordinal>=993);
  need(carry.length===30&&eq(carry.map(r=>r.ordinal),Array.from({length:30},(_,i)=>993+i)),"all30 complete saved outgoing indexes for W11");
  stage="PERSIST_NEW_PAYLOAD_IO_AND_BYTE_ONLY_TERMINAL";
  const payloadIO={schema:"heptatorch.main3908.window10.continuation-payload-IO.v1",window:10,complete_new_START:input.execution_start,complete_old_START:context.model.original_start,complete_readonly_recovery:profile.fixed.readonly_recovery,complete_IO:IO.audit(),complete_source_reads:C.complete_source_reads,complete_continuation_provenance:provenance,closing_metadata_publications_follow_this_capture:true,original_IO_reconstructed:false};
  const ioPin=await publishJSON("complete-payload-IO",payloadIO);
  const terminal={schema:"heptatorch.main3908.fixed1071.actual-window-terminal.v1",status:"PASS_COMPLETE_ORIGINAL_WINDOW_AND_FINISHED_FILE_BYTES_ONLY",window:10,complete_start:input.execution_start,complete_input_identity:pending.complete_input_identity,complete_official_originals:context.original_official_pins,complete_data_plan:d.pins.plan,complete_window_result:windowPin,complete_part_indexes:partIndexes,complete_finished_files:wholeFiles,complete_payload_IO:ioPin,original_part_count:31,finished_whole_file_count:1,complete_outgoing_part_indexes:carry,complete_independent_continuation:provenance,originalZIP_or_TAR_redecoded:false,native_or_Torch_executed:false,numerical_semantics_checked:false,full_application_qualified:false};
  const terminalPin=await publishJSON("complete-terminal",terminal);
  stage="PASS_NEW_BYTE_COMPLETION_ORIGINAL_EXECUTION_STILL_UNKNOWN";
  const result={schema:"heptatorch.main3908.window10.bounded-continuation-return.v1",status:stage,complete_terminal:terminalPin,complete_terminal_value:terminal,complete_closing_IO:IO.audit(),complete_source_reads:C.complete_source_reads,old_execution_status:"UNKNOWN",actual_stream_decodes_in_this_continuation:4,historical_readonly_stream_calls:30,original_log_API_calls:0,old_executor_called:false,old_START_or_IO_rewritten:false};
  retain("complete-return",{complete_raw:JSON.stringify(result)+"\n",complete_identity:U.identity(JSON.stringify(result)+"\n")});
  return result;
 }catch(error){
  if(actual)actual.complete_originals=null;
  const original={stage,complete_primary_error:describe(error)};
  retained.set("original-failure-before-capture",original);
  stage="STOP_NEW_CONTINUATION_NO_AUTOMATIC_RETRY";
  const failure={schema:"heptatorch.main3908.window10.bounded-continuation-failure.v1",status:stage,complete_original_failure:original,complete_input:input,complete_snapshot:snapshot(),old_execution_status:"UNKNOWN",old_executor_called:false,decoder_may_not_be_reinvoked:true,unknown_create_may_not_be_retried:true,additional_failure_Git_IO_attempted:false};
  retained.set("complete-failure-object",failure);
  try{const raw=JSON.stringify(failure)+"\n";retained.set("complete-failure-raw",{complete_raw:raw,complete_identity:U.identity(raw)});IO.capture("complete-failure-return",{complete_raw:raw,complete_identity:U.identity(raw)});}catch(secondary){captureFailures.push({label:"complete-failure-return",complete_original_failure:original,complete_secondary_error:describe(secondary)});}
  return{...failure,complete_secondary_capture_failures:captureFailures.slice()};
 }
}
return Object.freeze({run,bare,goValue,startValue,requirements,snapshot});
}
