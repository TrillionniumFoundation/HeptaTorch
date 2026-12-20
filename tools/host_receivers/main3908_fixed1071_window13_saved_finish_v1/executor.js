function createMain3908Window13SavedFinishExecutor(C,IO){
"use strict";
const {U,parseJSON,git,Capture,context,profile,profile_pin,Context}=C,eq=C.equal;
const namespace="main3908-fixed1071:window13-saved-finish-v1",guard="main3908-global1071:window13-saved-finish-v1",authorization="ROOT_REVIEWED_FIXED1071_WINDOW13_SAVED_FINISH_V1";
const retained=new Map(),captureFailures=[],sourceReads=C.complete_source_reads||[],metadataReads=[],rawReads=[],newFiles=[];
let invoked=false,stage="SOURCE_READY",admitted=null,terminalPin=null,rawPrimaryThrow,primaryThrown=false;
function need(v,m){if(!v)throw Error("W13 saved finish: "+m);}
function id(p){return{bytes:p.bytes,sha256:p.sha256};}
function pin(p){need(p&&/^[0-9a-f]{40}$/.test(p.blob_sha)&&Number.isSafeInteger(p.bytes)&&p.bytes>=0&&/^[0-9a-f]{64}$/.test(p.sha256),"complete immutable pin");return p;}
function decode(raw){const p=parseJSON(raw);need(p.stats.complete_parse&&p.stats.duplicate_keys_rejected&&p.stats.all_unsafe_numeric_lexemes_preserved,"complete lossless metadata");return p.value;}
function describe(value){
 if(value===undefined)return{type:"undefined"};
 if(value===null)return{type:"null",complete_value:null};
 if(typeof value!=="object")return{type:typeof value,complete_value:typeof value==="bigint"?value.toString():value};
 const own={};for(const key of Object.getOwnPropertyNames(value)){const d=Object.getOwnPropertyDescriptor(value,key);own[key]=Object.hasOwn(d,"value")?{kind:"data",complete_value:d.value}:{kind:"accessor",get_present:typeof d.get==="function",set_present:typeof d.set==="function"};}
 return{type:"object",complete_own_properties:own};
}
function retain(label,value){
 let packed;
 try{packed=Capture.pack(value);}catch(error){retained.set(label,{complete_original_unencoded_value:value});captureFailures.push({label,stage:"LOCAL_ENCODING",complete_original_exception:describe(error)});throw error;}
 retained.set(label,packed);
 try{IO.capture(label,Capture.unpack(packed));}catch(error){captureFailures.push({label,stage:"EXTERNAL_CAPTURE",complete_original_exception:describe(error),complete_value_envelope:packed});throw error;}
}
function snapshot(){return{schema:"heptatorch.main3908.window13.saved-finish-capture.v1",stage,invoked,complete_local_capture_envelopes:Object.fromEntries(retained),complete_capture_failures:captureFailures.slice(),complete_IO:IO.audit(),complete_owned_state:typeof IO.capturedState==="function"?IO.capturedState():null,complete_source_reads:sourceReads,complete_metadata_reads:metadataReads.slice(),complete_saved_raw_reads:rawReads.slice(),complete_new_finished_files:newFiles.slice(),complete_terminal:terminalPin,primary_throw_observed:primaryThrown,complete_primary_throw:primaryThrown?describe(rawPrimaryThrow):null,original_execution_status:"FAIL_ORIGINAL_WINDOW_RECEPTION_STOPPED",old_guard_or_START_modified:false,old_window_executor_called:false,compressed_stream_decodes:0,original_log_reads:0,original_log_API_calls:0};}
function bare(input){return{schema:"heptatorch.main3908.window13.saved-finish-input.v1",complete_profile:input.complete_profile,namespace:input.namespace};}
function requirements(input){
 need(input&&input.schema==="heptatorch.main3908.window13.saved-finish-input.v1"&&eq(input.complete_profile,profile_pin)&&input.namespace===namespace,"fixed profile and new namespace");
 return{schema:"heptatorch.main3908.window13.saved-finish-pending.v1",status:"HOLD_NEW_PUBLISHED_GO_AND_DURABLE_START_REQUIRED",authorization,namespace,guard,complete_input_identity:U.identity(JSON.stringify(bare(input))+"\n"),original_failure_publication:profile.original_failure_publication,original_execution_status:context.original_execution_status,original_unknown_receipt:profile.forbidden_original_unknown_receipt,reuse_saved_part_indexes:108,reuse_saved_whole_files:70,remaining_file_ordinals:context.remaining_file_ordinals,required_saved_raw_part_ordinals:context.required_raw_part_ordinals,outgoing_part_ordinals:[1144],actual_START_created:false,old_executor_called:false,stream_inflate_calls:0,actual_payload_reads:0};
}
function goValue(input,sourcePublication){
 requirements(input);need(typeof sourcePublication==="string"&&/^[0-9a-f]{40}$/.test(sourcePublication),"real new SOURCE publication");
 return{schema:"heptatorch.main3908.window13.saved-finish-GO.v1",status:"AUTHORIZE_ONE_NEW_SAVED_PARTS_FINISH",authorization,source_publication:sourcePublication,complete_source_profile:input.complete_profile,complete_input_identity:U.identity(JSON.stringify(bare(input))+"\n"),namespace,complete_old_START:profile.fixed.old_start,complete_old_failure:profile.fixed.original_failure,complete_original_invocation_capture:profile.fixed.original_capture,complete_original_window_result:profile.fixed.window_result,complete_readonly404:profile.fixed.probe404,original_failure_publication:profile.original_failure_publication,original_execution_cell:"g16:203",original_execution_status:"FAIL_ORIGINAL_WINDOW_RECEPTION_STOPPED",forbidden_original_unknown_receipt:profile.forbidden_original_unknown_receipt,reuse_only_part_indexes:Array.from({length:108},(_,i)=>1037+i),reuse_only_whole_files:Array.from({length:70},(_,i)=>843+i),remaining_whole_files:context.remaining_file_ordinals,permitted_saved_raw_parts:context.required_raw_part_ordinals,new_continuation_invocations:1,original_executor_restart_authorized:false,original_unknown_CREATE_retry_authorized:false,compressed_stream_decodes_authorized:0,original_log_reads_authorized:0,original_job_log_API_calls_authorized:0,ZIP_or_TAR_reads_authorized:0,native_or_Torch_executions_authorized:0,unknown_new_CREATE_requires_stop:true};
}
function startValue(input){
 pin(input.complete_GO);
 return{schema:"heptatorch.main3908.window13.saved-finish-START.v1",status:"START_NEW_SAVED_PARTS_FINISH",authorization,window:13,complete_GO:input.complete_GO,complete_input_identity:U.identity(JSON.stringify(bare(input))+"\n"),complete_source_profile:input.complete_profile,namespace,complete_old_START:profile.fixed.old_start,complete_old_failure:profile.fixed.original_failure,complete_readonly404:profile.fixed.probe404,original_execution_status:"FAIL_ORIGINAL_WINDOW_RECEPTION_STOPPED",old_executor_restarted:false,old_unknown_CREATE_retried:false,remaining_whole_files:context.remaining_file_ordinals,one_new_continuation_only:true};
}
async function publishRaw(label,raw){
 const expected={blob_sha:git(raw),...U.identity(raw)};
 need(expected.blob_sha!==profile.forbidden_original_unknown_receipt.blob_sha&&expected.bytes<=16777216,"never publish old unknown receipt; metadata bound");
 retain("pending/"+label,{complete_raw:raw,complete_expected:expected});
 const p=await IO.publish(label,raw,expected);
 need(p.blob_sha===expected.blob_sha&&eq(id(p),id(expected))&&p.complete_remote_readback_verified===true,"full new publication readback");
 retain("pending/"+label,{complete_raw:null,complete_saved:p});return p;
}
async function publishJSON(label,value){return publishRaw(label,JSON.stringify(value)+"\n");}
async function readMetadata(p,label){pin(p);const raw=await IO.read(p,label);need(eq(U.identity(raw),id(p))&&git(raw)===p.blob_sha,"entire original metadata readback");metadataReads.push({label,complete_pin:p});return decode(raw);}
function provenance(input,originalBasePin){
 return{schema:"heptatorch.main3908.window13.saved-finish-provenance.v1",complete_new_GO:input.complete_GO,complete_new_START:input.execution_start,complete_source_profile:profile_pin,original_failure_publication:profile.original_failure_publication,complete_old_START:profile.fixed.old_start,complete_original_failure:profile.fixed.original_failure,complete_original_return:profile.fixed.original_return,complete_original_invocation_capture:profile.fixed.original_capture,complete_original_window_result:profile.fixed.window_result,complete_readonly404:profile.fixed.probe404,original_execution_cell:"g16:203",original_execution_status:"FAIL_ORIGINAL_WINDOW_RECEPTION_STOPPED",original_unknown_receipt:profile.forbidden_original_unknown_receipt,original_unknown_CREATE_retried:false,original_guard_or_START_modified:false,original_executor_completed:false,original_Window_receiveWindow_called:false,current_stream_inflate_calls:0,current_original_log_reads:0,original_finalizeFile_source:profile.original_sources.window,unchanged_CollectionJoin_source:profile.original_sources.collection_join,original_complete_receipt_logical_identity:originalBasePin,original_complete_receipt_created_by_this_continuation:false,new_provenance_is_appended_without_rewriting_original_fields:true,numerical_semantics_checked:false,native_or_application_qualified:false};
}
async function run(input,options){
 const pending=requirements(input);
 if(!options||options.execute_actual_saved_finish!==true)return pending;
 need(options.authorization===authorization&&!invoked,"explicit new one-attempt authorization");invoked=true;
 try{
  stage="VALIDATE_NEW_GO_AND_START";pin(input.complete_GO);pin(input.execution_start);
  need(input.complete_GO.blob_sha!==profile.fixed.old_GO.blob_sha&&input.execution_start.blob_sha!==profile.fixed.old_start.blob_sha,"new GO and START identities");
  const go=await readMetadata(input.complete_GO,"new-GO");need(eq(go,goValue(input,go.source_publication)),"every new GO field");
  const start=await readMetadata(input.execution_start,"new-START");need(eq(start,startValue(input)),"every new START field");
  need(await IO.claim(guard)===null,"separate guard claimed once");
  retain("admitted-new-START",{complete_GO:input.complete_GO,complete_START:input.execution_start,complete_old_START:profile.fixed.old_start,complete_original_failure:profile.fixed.original_failure});
  stage="ADMIT_UNCHANGED_ORIGINAL_PLAN";
  const originalRaw={},originalIds={};
  for(const[name,p]of Object.entries(context.plan_inputs)){originalRaw[name]=await IO.read(p,"original-Plan/"+name);need(eq(U.identity(originalRaw[name]),id(p))&&git(originalRaw[name])===p.blob_sha,"entire original Plan input");originalIds[name]=id(p);}
  const token=C.Plan.admit({complete_raw:originalRaw,complete_identities:originalIds}),d=C.Plan.data(token);admitted=token.proof;
  need(eq(d.plan,context.plan)&&eq(d.pins.plan,id(profile.fixed.plan)),"new admission is exactly the fixed original Plan");
  for(const name of Object.keys(originalRaw))delete originalRaw[name];
  const pw=d.plan.complete_windows[13],finish=pw.file_ordinals.filter(o=>Math.max(...d.plan.complete_files[o].complete_parts.map(p=>p.window))===13);
  need(eq(finish,Array.from({length:91},(_,i)=>843+i))&&eq(pw.complete_part_ordinals,context.original_part_indexes.map(x=>x.ordinal)),"all original finish and part predicates retained");
  stage="VERIFY108_SAVED_INDEXES_AND5_ORIGINAL_PRIORS";
  const parts=new Map();
  for(const row of context.original_part_indexes){
   const record=await readMetadata(row.complete_index,"original-part-index/"+row.ordinal),p=d.plan.complete_parts[row.ordinal],expected=context.original_parts.find(x=>x.ordinal===row.ordinal);
   parts.set(row.ordinal,Context.index(record,p,d.pins.plan,context.original_start,expected));
  }
  for(const[ordinal,pinValue]of Object.entries(context.original_prior_indexes)){
   const o=Number(ordinal),record=await readMetadata(pinValue,"original-prior-index/"+ordinal),p=d.plan.complete_parts[o];
   need(p.window<13,"only earlier immutable prior metadata");parts.set(o,Context.index(record,p,d.pins.plan,null,null));
  }
  need(parts.size===113,"all saved108 plus five original prior metadata");
  stage="VERIFY70_COMPLETE_EXISTING_WHOLE_RECEIPTS";
  for(const binding of context.original_whole_files){
   const f=d.plan.complete_files[binding.ordinal],rows=f.complete_parts.map(p=>parts.get(p.ordinal));need(rows.every(Boolean),"all old whole-file part metadata");
   const record=await readMetadata(binding.complete_receipt,"original-whole-file/"+binding.ordinal);
   Context.whole(record,f,rows);
  }
  retain("original-metadata-verified",{original_part_index_count:108,original_prior_index_count:5,original_whole_receipt_count:70,complete_metadata_reads:metadataReads.slice(),old_whole_bytes_not_rehashed_here:true,old_receipts_preserved_unchanged:true});
  stage="FINALIZE_ONLY21_FROM24_SAVED_RAW_PARTS";
  const Window=C.makeWindow(),priorFiles=context.original_whole_files.slice();
  for(const ordinal of context.remaining_file_ordinals){
   const f=d.plan.complete_files[ordinal],rows=f.complete_parts.map(p=>parts.get(p.ordinal));need(rows.every(Boolean),"all new whole-file intervals already saved");
   let readPosition=0,published=null,decoratedRaw=null;
   const complete=await Window.finalizeFile(token,ordinal,rows,{
    read:async p=>{
     const expected=rows[readPosition];need(expected&&eq(p,expected.complete_canonical_base64_blob)&&context.required_raw_part_ordinals.includes(expected.ordinal),"only the next permitted saved raw interval");
     const record={ordinal:expected.ordinal,file_ordinal:ordinal,complete_saved_blob:p,stage:"READ_DISPATCHED"};rawReads.push(record);readPosition++;
     retain("current-saved-raw-read",record);
     const raw=await IO.read(p,"saved-whole/"+ordinal+"/part/"+expected.ordinal);
     need(eq(U.identity(raw),id(p))&&git(raw)===p.blob_sha&&raw.length<=900000,"entire saved canonical raw read");
     record.stage="COMPLETE_RAW_READ_VERIFIED";return raw;
    },
    publish:async(raw,label)=>{
     need(readPosition===rows.length&&published===null&&label==="whole-files/"+String(ordinal).padStart(4,"0")+".json","unchanged finalizeFile publishes exactly after all intervals");
     const base=Context.baseReceipt(f,rows),basePin={blob_sha:git(raw),...U.identity(raw)};
     if(ordinal===913)need(raw===context.original_unknown_wanted_raw&&eq(basePin,profile.forbidden_original_unknown_receipt),"same entire original wanted receipt before independent provenance");
     decoratedRaw=Context.decorate(raw,base,provenance(input,basePin),profile.forbidden_original_unknown_receipt);
     retain("completed-file-before-publication",{ordinal,complete_original_finalizer_output:raw,complete_original_logical_identity:basePin,complete_new_receipt_raw:decoratedRaw,old_unknown_not_retried:true});
     published=await publishRaw("new-whole-files/"+String(ordinal).padStart(4,"0"),decoratedRaw);
     return published;
    }
   });
   need(published&&readPosition===rows.length&&eq(complete.complete_receipt_blob,published),"original finalizer returned its independently persisted receipt");
   const withoutPin={...complete};delete withoutPin.complete_receipt_blob;Context.whole(withoutPin,f,rows);
   const stored=decode(decoratedRaw);need(eq(stored.complete_independent_continuation,provenance(input,{blob_sha:git(JSON.stringify(withoutPin)+"\n"),...U.identity(JSON.stringify(withoutPin)+"\n")})),"new complete receipt provenance");
   newFiles.push({ordinal,path:complete.path,kind:complete.kind,complete_original_identity:complete.complete_original_identity,complete_receipt:published});
   retain("complete-new-whole-progress",{complete_finished_files:newFiles.slice(),complete_saved_raw_reads:rawReads.slice()});
   retain("completed-file-before-publication",{ordinal,complete_saved:published,complete_raw:null});
  }
  need(newFiles.length===21&&eq(newFiles.map(x=>x.ordinal),context.remaining_file_ordinals)&&eq(rawReads.map(x=>x.ordinal),context.required_raw_part_ordinals)&&rawReads.every(x=>x.stage==="COMPLETE_RAW_READ_VERIFIED"),"all21 new whole hashes and24 complete saved raw reads");
  const allFiles=[...priorFiles,...newFiles],carry=context.original_part_indexes.filter(x=>x.ordinal===1144),completionProvenance=provenance(input,null);
  need(eq(allFiles.map(x=>x.ordinal),finish)&&carry.length===1&&carry[0].complete_index.blob_sha==="96f40542157b6a7b8816a93e459543d79343a9ee","exact91 file completion and original1144 outgoing index");
  stage="CAPTURE_AND_PERSIST_NEW_IO_AND_BYTE_ONLY_TERMINAL";
  const payloadIO={schema:"heptatorch.main3908.window13.saved-finish-payload-IO.v1",window:13,complete_new_START:input.execution_start,complete_original_failure:profile.fixed.original_failure,complete_original_invocation_capture:profile.fixed.original_capture,complete_IO:IO.audit(),complete_source_reads:sourceReads,complete_metadata_reads:metadataReads,complete_saved_raw_reads:rawReads,complete_new_finished_files:newFiles,old70_whole_bodies_not_rehashed:true,old_IO_not_reconstructed:true,closing_metadata_publications_follow_this_capture:true};
  const ioPin=await publishJSON("complete-new-payload-IO",payloadIO);
  const terminal={schema:"heptatorch.main3908.fixed1071.actual-window-terminal.v1",status:"PASS_COMPLETE_ORIGINAL_WINDOW_AND_FINISHED_FILE_BYTES_ONLY",window:13,complete_start:input.execution_start,complete_input_identity:pending.complete_input_identity,complete_official_originals:context.original_official_pins,complete_data_plan:d.pins.plan,complete_window_result:context.complete_window_result,complete_part_indexes:context.original_part_indexes,complete_finished_files:allFiles,complete_payload_IO:ioPin,original_part_count:108,finished_whole_file_count:91,complete_outgoing_part_indexes:carry,complete_independent_continuation:completionProvenance,reused_old_whole_receipts:70,new_whole_hashes_completed:21,old_execution_still_failed:true,original_unknown_CREATE_still_not_retried:true,originalZIP_or_TAR_redecoded:false,native_or_Torch_executed:false,numerical_semantics_checked:false,full_application_qualified:false};
  terminalPin=await publishJSON("complete-new-terminal",terminal);
  stage="PASS_NEW_SAVED_PARTS_COMPLETION_ORIGINAL_EXECUTION_STILL_FAILED";
  const result={schema:"heptatorch.main3908.window13.saved-finish-return.v1",status:stage,complete_terminal:terminalPin,complete_terminal_value:terminal,complete_original_Plan_admission:admitted,complete_closing_IO:IO.audit(),complete_source_reads:sourceReads,complete_metadata_reads:metadataReads,complete_saved_raw_reads:rawReads,old_execution_status:"FAIL_ORIGINAL_WINDOW_RECEPTION_STOPPED",old_unknown_CREATE_retried:false,actual_stream_decodes:0,original_Window_receiveWindow_calls:0,original_job_log_API_calls:0,original_log_blob_reads:0,original_ZIP_or_TAR_reads:0,old_guard_or_START_modified:false};
  retain("complete-return-before-external-persistence",result);return result;
 }catch(error){
  rawPrimaryThrow=error;primaryThrown=true;
  retained.set("original-primary-throw-before-capture",{complete_primary_throw:describe(error),failed_stage:stage});
  const failedStage=stage;stage="STOP_NEW_SAVED_FINISH_NO_AUTOMATIC_RETRY";
  const failure={schema:"heptatorch.main3908.window13.saved-finish-failure.v1",status:stage,failed_stage:failedStage,complete_original_error:describe(error),complete_input:input,complete_snapshot:snapshot(),original_execution_status:"FAIL_ORIGINAL_WINDOW_RECEPTION_STOPPED",old_unknown_CREATE_retried:false,new_invocation_may_not_restart:true,unknown_new_CREATE_may_not_retry:true,additional_failure_Git_IO_attempted:false};
  try{retain("complete-failure-before-external-persistence",failure);}catch(secondary){captureFailures.push({label:"complete-failure",complete_secondary_error:describe(secondary),complete_original_error:describe(error)});}
  return{...failure,complete_secondary_capture_failures:captureFailures.slice()};
 }
}
return Object.freeze({run,bare,goValue,startValue,requirements,snapshot});
}
