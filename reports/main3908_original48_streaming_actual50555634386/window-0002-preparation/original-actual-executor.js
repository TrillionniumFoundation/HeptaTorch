function createMain3908Fixed1071ActualExecutor(U,parseJSON,Plan,Window,publication,load,store){
"use strict";
const eq=Plan.equal,guardPrefix="FIXED1071_ACTUAL_WINDOW:";
function need(v,s){if(!v)throw Error("fixed1071 actual executor: "+s);}
function bare(input){return{window:input.window,complete_official_pins:input.complete_official_pins,prior_part_receipt_pins:input.prior_part_receipt_pins||{},complete_host_profile:input.complete_host_profile};}
async function runWindow(token,input,options){
 const d=Plan.data(token),n=input.window;
 need(Number.isSafeInteger(n)&&n>=0&&n<16,"one fixed actual window");
 need(eq(Object.keys(input.complete_official_pins).sort(),["artifacts","jobs","log","run"]),"all four complete official inputs");
 const expectedInput=U.identity(JSON.stringify(bare(input))+"\n");
 const pw=d.plan.complete_windows[n],finishing=pw.file_ordinals.filter(o=>Math.max(...d.plan.complete_files[o].complete_parts.map(p=>p.window))===n);
 const priorNeeded=[...new Set(finishing.flatMap(o=>d.plan.complete_files[o].complete_parts.filter(p=>p.window<n).map(p=>p.ordinal)))].sort((a,b)=>a-b);
 if(!options||options.execute_actual_window_bytes!==true){
  return{schema:"heptatorch.main3908.fixed1071.actual-window-executor.pending.v1",status:"HOLD_EXPLICIT_ACTUAL_WINDOW_EXECUTION_REQUIRED",window:n,complete_input_identity:expectedInput,complete_plan_admission:token.proof,expected_original_part_count:pw.complete_part_ordinals.length,expected_finishing_file_ordinals:finishing,required_prior_part_ordinals:priorNeeded,original_log_reads:0,original_stream_decodes:0,original_byte_publications:0,actual_START_created:false,originalZIP_reads:0,native_or_Torch_executed:false};
 }
 need(input.execution_start&&input.execution_start.blob_sha,"durable complete START is required, not created automatically");
 need(eq(Object.keys(input.prior_part_receipt_pins||{}).map(Number).sort((a,b)=>a-b),priorNeeded),"exact complete earlier parts required by finishing whole files");
 need(!load(guardPrefix+n),"window already started or stopped; no automatic replay or unknown mutation retry");
 const startRaw=await publication.read(input.execution_start),start=parseJSON(startRaw).value;
 need(start.schema==="heptatorch.main3908.fixed1071.actual-window-START.v1"&&start.status==="START"&&start.window===n&&start.actual_run===50555634386&&eq(start.complete_input_identity,expectedInput)&&eq(start.complete_host_profile,input.complete_host_profile)&&start.one_original_decoding_attempt_only===true&&start.originalZIP_received_again===false&&start.native_or_Torch_executed===false,"entire durable START binds source, original window and single attempt");
 store(guardPrefix+n,{status:"STARTED",complete_start:input.execution_start,complete_input_identity:expectedInput,completed_part_indexes:[],complete_raw_result:null});
 const partIndexes=[],wholeFiles=[],prior=new Map(),actual={window:n,complete_originals:{},complete_identities:{}};
 let windowResultPin=null;
 try{
  for(const ordinal of priorNeeded){
   const pin=input.prior_part_receipt_pins[String(ordinal)],raw=await publication.read(pin),record=parseJSON(raw).value;
   need(record.schema==="heptatorch.main3908.fixed1071.complete-part-index.v1"&&record.original_run===50555634386&&record.complete_part.ordinal===ordinal&&record.complete_part.window<n&&eq(record.complete_data_plan,d.pins.plan),"complete exact previous part index without reinflating");
   prior.set(ordinal,record.complete_part);
  }
  const entries=Object.entries(input.complete_official_pins);
  const reads=await Promise.allSettled(entries.map(async([name,pin])=>({name,pin,raw:await publication.read(pin)})));
  for(let i=0;i<reads.length;i++){
   const r=reads[i];if(r.status!=="fulfilled")throw r.reason;
   actual.complete_originals[r.value.name]=r.value.raw;
   actual.complete_identities[r.value.name]={bytes:r.value.pin.bytes,sha256:r.value.pin.sha256};
  }
  const output=await Window.receiveWindow(token,actual,{
   publish:publication.publish,
   capturePart:async(receipt)=>{
    const record={schema:"heptatorch.main3908.fixed1071.complete-part-index.v1",original_run:50555634386,complete_data_plan:d.pins.plan,complete_start:input.execution_start,complete_part:receipt,all_original_byte_hashes_and_roundtrip_verified:true,native_or_application_qualified:false};
    const raw=JSON.stringify(record)+"\n";
    store("R1071:PART_INDEX_PENDING:"+receipt.ordinal,{complete_raw:raw,complete_identity:U.identity(raw)});
    const pin=await publication.publish(raw,"window-"+n+"/part-index-"+String(receipt.ordinal).padStart(4,"0")+".json");
    partIndexes.push({ordinal:receipt.ordinal,file_ordinal:receipt.file_ordinal,part_index:receipt.part_index,complete_index:pin});
    store("R1071:PART:"+receipt.ordinal,{complete_index:pin});
    store("R1071:PART_INDEX_PENDING:"+receipt.ordinal,null);
    const g=load(guardPrefix+n);store(guardPrefix+n,{...g,completed_part_indexes:partIndexes.slice()});
   },
   captureFinal:(output)=>{
    const raw=JSON.stringify(output)+"\n";
    store("R1071:WINDOW_RESULT_PENDING:"+n,{complete_raw:raw,complete_identity:U.identity(raw)});
   }
  });
  const rawOutput=JSON.stringify(output)+"\n";
  windowResultPin=await publication.publish(rawOutput,"window-"+n+"/complete-original-window.json");
  store("R1071:WINDOW_RESULT_PENDING:"+n,{complete_result:windowResultPin,complete_raw:null});
  const parts=new Map(output.complete_parts.map(p=>[p.ordinal,p]));
  for(const [ordinal,row]of prior)parts.set(ordinal,row);
  for(const ordinal of finishing){
   const expected=d.plan.complete_files[ordinal],rows=expected.complete_parts.map(p=>parts.get(p.ordinal));
   need(rows.every(Boolean),"all whole-file intervals already persisted, no fabricated missing byte");
   const complete=await Window.finalizeFile(token,ordinal,rows,{read:publication.read,publish:publication.publish});
   wholeFiles.push({ordinal,path:complete.path,kind:complete.kind,complete_original_identity:complete.complete_original_identity,complete_receipt:complete.complete_receipt_blob});
   store("R1071:WHOLE_FILE:"+ordinal,{complete_receipt:complete.complete_receipt_blob});
  }
  actual.complete_originals=null;
  const ioRaw=JSON.stringify({schema:"heptatorch.main3908.fixed1071.complete-window-payload-IO.v1",window:n,complete_events:publication.snapshot(),all_payload_reads_and_publications_included:true,closing_metadata_publications_follow_this_capture:true})+"\n";
  store("R1071:WINDOW_IO_PENDING:"+n,{complete_raw:ioRaw,complete_identity:U.identity(ioRaw)});
  const ioPin=await publication.publish(ioRaw,"window-"+n+"/complete-payload-IO.json");
  store("R1071:WINDOW_IO_PENDING:"+n,{complete_IO:ioPin,complete_raw:null});
  const terminal={schema:"heptatorch.main3908.fixed1071.actual-window-terminal.v1",status:"PASS_COMPLETE_ORIGINAL_WINDOW_AND_FINISHED_FILE_BYTES_ONLY",window:n,complete_start:input.execution_start,complete_input_identity:expectedInput,complete_official_originals:input.complete_official_pins,complete_data_plan:d.pins.plan,complete_window_result:windowResultPin,complete_part_indexes:partIndexes,complete_finished_files:wholeFiles,complete_payload_IO:ioPin,original_part_count:partIndexes.length,finished_whole_file_count:wholeFiles.length,originalZIP_or_TAR_redecoded:false,native_or_Torch_executed:false,numerical_semantics_checked:false,full_application_qualified:false};
  const raw=JSON.stringify(terminal)+"\n";store("R1071:WINDOW_TERMINAL_PENDING:"+n,{complete_raw:raw,complete_identity:U.identity(raw)});
  const pin=await publication.publish(raw,"window-"+n+"/complete-terminal.json");
  store("R1071:WINDOW_TERMINAL_PENDING:"+n,{complete_terminal:pin,complete_raw:null});
  store(guardPrefix+n,{status:terminal.status,complete_start:input.execution_start,complete_terminal:pin});
  return{...terminal,complete_terminal:pin};
 }catch(error){
  actual.complete_originals=null;
  const failure={schema:"heptatorch.main3908.fixed1071.actual-window-failure.v1",status:"FAIL_ORIGINAL_WINDOW_RECEPTION_STOPPED",window:n,complete_start:input.execution_start,complete_input_identity:expectedInput,complete_official_originals:input.complete_official_pins,error:{name:error&&error.name||null,message:String(error),stack:error&&error.stack||null},completed_part_indexes:partIndexes,completed_whole_files:wholeFiles,complete_window_result:windowResultPin,complete_IO_before_failure_export:publication.snapshot(),unknown_create_outcomes_require_read_only_probe:true,no_decoder_or_mutation_retried:true,originalZIP_or_TAR_redecoded:false,native_or_Torch_executed:false};
  const raw=JSON.stringify(failure)+"\n";store("R1071:WINDOW_FAILURE_PENDING:"+n,{complete_raw:raw,complete_identity:U.identity(raw)});
  store(guardPrefix+n,{status:failure.status,complete_failure_identity:U.identity(raw),complete_start:input.execution_start});
  try{
   const pin=await publication.publish(raw,"window-"+n+"/complete-failure.json");
   store("R1071:WINDOW_FAILURE_PENDING:"+n,{complete_failure:pin,complete_raw:null});
   store(guardPrefix+n,{status:failure.status,complete_failure:pin,complete_start:input.execution_start});
   return{...failure,complete_failure:pin};
  }catch(saveError){
   store("R1071:WINDOW_FAILURE_EXPORT_ERROR:"+n,{original_error:String(error),complete_failure_raw:raw,complete_failure_identity:U.identity(raw),save_error:String(saveError)});
   throw error;
  }
 }
}
return{runWindow,bare};
}
