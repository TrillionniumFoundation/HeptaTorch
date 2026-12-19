async function resumeMain3870Original840Predecode(input,readCached,io,session,mode,authorization,U){
 "use strict";
 function need(ok,label){if(!ok)throw Error("fixed840 explicit predecode recovery: "+label);}
 function canon(x){if(x===null||typeof x!=="object")return JSON.stringify(x);if(Array.isArray(x))return "["+x.map(canon).join(",")+"]";return "{"+Object.keys(x).sort().map(k=>JSON.stringify(k)+":"+canon(x[k])).join(",")+"}";}
 function whole(raw,pin,label){need(typeof raw==="string","whole cached string "+label);const got=U.identity(raw);need(got.bytes===pin.bytes&&got.sha256===pin.sha256,"complete exact bytes "+label);}
 need(input.schema==="heptatorch.main3870.original840.explicit-predecode-resume-inputs.v1","fixed recovery source input");
 need(mode==="decode-and-persist"||mode==="persist-captured-only","explicit single decode or captured storage continuation");
 need(authorization==="ROOT_REVIEWED_FIXED840_PREDECODE_RESUME_V1","explicit root approval for this preserved predecode boundary");
 const NS="reports/main3870_actual48_8_archive_receipt_v1/actual-50504367476-host-v1/",OLD="wide3870-original840-v1:"+NS,NEW="wide3870-original840-predecode-resume-v1:"+NS;
 need(input.old_session_prefix===OLD&&input.fresh_session_prefix===NEW,"distinct exact original and resume session namespaces");
 whole(input.complete_predecode_failure.raw,input.complete_predecode_failure.pin,"complete original Transport closed boundary");
 whole(input.complete_read_only_recovery.raw,input.complete_read_only_recovery.pin,"complete independent nine-log recovery");
 const failed=JSON.parse(input.complete_predecode_failure.raw),recovered=JSON.parse(input.complete_read_only_recovery.raw);
 need(failed.decoder_calls===0&&failed.callback_count===0&&failed.complete_capture_state.phase==="READING_FIXED_INPUTS"&&failed.complete_capture_state.receiver_calls===0&&failed.complete_capture_state.events.length===0,"original decoder never entered");
 need(failed.complete_IO_rows.length===8&&failed.complete_IO_rows.every(x=>x.operation==="READ"),"all original eight IO operations were reads; no actual create");
 need(failed.complete_IO_rows[7].state==="MISSING_RAW_FULL_RESPONSE_CAPTURED"&&failed.complete_IO_rows[7].complete_response.isError===true&&failed.complete_IO_rows[7].complete_response.content[0].text.includes("Transport closed"),"full original actual transport error kept");
 need(canon(session.load(OLD+"START"))===canon(failed.complete_original_START)&&canon(session.load(OLD+"capture-state"))===canon(failed.complete_capture_state),"whole old START and zero-decoder state remain untouched");
 need(!session.load(OLD+"complete-start-raw")&&!session.load(OLD+"FINAL"),"original execution stopped before any actual output write or complete result");
 need(recovered.status==="PASS_ALL_NINE_COMPLETE_ORIGINAL_LOGS_RECOVERED_ONLY"&&recovered.complete_original_rows.length===9&&recovered.complete_original_bytes===11849467&&recovered.decoder_calls===0,"all nine original full log bytes recovered, never decoded");
 need(input.complete_verified_input_pins.length===13&&new Set(input.complete_verified_input_pins.map(x=>x.blob_sha)).size===13,"four frozen sources plus nine original complete logs");
 const cache=new Map();
 for(const pin of input.complete_verified_input_pins){const raw=await readCached(pin.blob_sha);whole(raw,pin,pin.role);cache.set(pin.blob_sha,raw);}
 const ready=JSON.parse(cache.get(input.source_ready.blob_sha));
 need(ready.minimal_actual_execution_inputs.entry.blob_sha===input.original_actual_entry.blob_sha&&ready.minimal_actual_execution_inputs.executor.blob_sha===input.original_executor.blob_sha&&ready.minimal_actual_execution_inputs.execution_inputs.blob_sha===input.original_execution_inputs.blob_sha,"unchanged original5fdb entry, baf82 executor and ff6 input");
 const logPins=new Map(recovered.complete_original_rows.map(x=>[x.blob_sha,x]));
 need([...logPins.keys()].every(sha=>cache.has(sha)),"all recovered log originals are present in whole verified cache");
 for(const row of recovered.complete_original_rows)whole(cache.get(row.blob_sha),row,"recovered complete log");
 const guard=NEW+"SINGLE_EXPLICIT_RESUME";
 if(mode==="decode-and-persist"){
  need(!session.load(guard)&&!session.load(NEW+"START")&&!session.load(NEW+"capture-state"),"fresh explicit resume guard; never clear or reuse the old guard");
  session.store(guard,{schema:"heptatorch.main3870.original840.explicit-predecode-resume-start.v1",original_failure:input.complete_predecode_failure.pin,complete_log_recovery:input.complete_read_only_recovery.pin,source_ready:input.source_ready,original_actual_entry:input.original_actual_entry,original_executor:input.original_executor,original_execution_inputs:input.original_execution_inputs,complete_verified_input_pins:input.complete_verified_input_pins,old_state_preserved:true,old_decoder_calls:0,new_decoder_calls_expected:1,mode});
 }else{
  const state=session.load(NEW+"capture-state");need(session.load(guard)&&state&&state.receiver_calls===1&&state.phase==="CAPTURED_COMPLETE_RESULT"&&state.complete_result_event!==null,"storage-only recovery has the already captured one complete result");
 }
 function mapped(key){need(typeof key==="string"&&key.startsWith(OLD),"original executor uses only its fixed session namespace");return NEW+key.slice(OLD.length);}
 const delegated={load:key=>session.load(mapped(key)),store:(key,value)=>session.store(mapped(key),value),progress:value=>{if(typeof session.progress==="function")session.progress(value);}};
 const created=new Set();
 const exactIO={
  readBlobRaw:async sha=>{
   const state=session.load(NEW+"capture-state");
   if(!created.has(sha)&&state&&state.phase==="READING_FIXED_INPUTS"&&logPins.has(sha)){const raw=cache.get(sha);whole(raw,logPins.get(sha),"whole preloaded original log");return raw;}
   return await io.readBlobRaw(sha);
  },
  createBlobUTF8:async raw=>{const sha=await io.createBlobUTF8(raw);created.add(sha);return sha;}
 };
 const originalReader=async sha=>{need(cache.has(sha),"only complete fixed source input read through cache");return cache.get(sha);};
 const entryRaw=cache.get(input.original_actual_entry.blob_sha);
 whole(entryRaw,input.original_actual_entry,"whole unchanged original actual entry");
 const entry=new Function(entryRaw+"\nreturn executeMain3870Original840Reviewed;")();
 try{
  const result=await entry(ready,originalReader,exactIO,delegated,mode,"ROOT_REVIEWED_FIXED840_SINGLE_RECEIVE_V1",U);
  need(canon(session.load(OLD+"START"))===canon(failed.complete_original_START)&&canon(session.load(OLD+"capture-state"))===canon(failed.complete_capture_state),"old complete failure state remains byte-value identical after recovery");
  session.store(NEW+"complete-resume-terminal",{original_failure:input.complete_predecode_failure.pin,result,old_decoder_calls:0,new_decoder_calls:session.load(NEW+"capture-state")?.receiver_calls,old_guard_preserved:true,all_output_readbacks_used_remote_IO:true});
  return result;
 }catch(error){
  session.store(NEW+"complete-resume-interruption",{complete_error:String(error),complete_stack:error&&error.stack||null,original_failure:input.complete_predecode_failure.pin,old_guard_preserved:true,new_capture_state:session.load(NEW+"capture-state")||null,automatic_retry:false});
  throw error;
 }
}