function createMain3870Original840DurableExecutor(input,U){
 "use strict";
 function require(ok,label){if(!ok)throw Error("fixed840 durable executor: "+label);}
 const NS="reports/main3870_actual48_8_archive_receipt_v1/actual-50504367476-host-v1",KEY="wide3870-original840-v1:"+NS+"/";
 require(input.schema==="heptatorch.main3870.original840.durable-execution-inputs.v1"&&input.output_namespace===NS,"one fixed independent receiving namespace");
 function bound(raw,pin,label){require(typeof raw==="string","whole source string "+label);const x=U.identity(raw);require(x.bytes===pin.bytes&&x.sha256===pin.sha256,"whole source bytes/SHA "+label);}
 for(const [name,row]of Object.entries(input.complete_sources))bound(row.raw,row.pin,name);
 bound(input.complete_source_bundle.raw,input.complete_source_bundle.pin,"source bundle");
 const b=JSON.parse(input.complete_source_bundle.raw),S=new Function(input.complete_sources.support.raw+"\nreturn createMain3870Original840Support;")()(U,b);
 const makeReceiver=new Function(input.complete_sources.receiver.raw+"\nreturn createMain3870Original840Receiver;")();
 const Git=new Function("return ("+input.complete_sources.git_identity.raw+");")()(S.UTF8);
 const MAX=675000,IO_MS=45000;
 const CAPTURE_LIMITS=Object.freeze({maximum_serialized_callback_bytes:201326592,maximum_one_serialized_callback_bytes:67108864,maximum_events:1812,maximum_original_encoded_characters:10441084,maximum_metadata_raw_bytes:67108864,maximum_index_raw_bytes:9437184,expected_kinds:Object.freeze({start:1,original_stream:930,complete_metadata_index:1,complete_metadata_file:22,prepared_metadata_admission:1,complete_window_index:8,complete_original_file:840,complete_window:8,complete_result:1})});
 function accountCapture(prior,event){
  const allowed=CAPTURE_LIMITS.expected_kinds;
  require(event&&Object.prototype.hasOwnProperty.call(allowed,event.kind),"one fixed original callback category");
  const budget={events:prior?prior.events:0,serialized_callback_bytes:prior?prior.serialized_callback_bytes:0,original_encoded_characters:prior?prior.original_encoded_characters:0,metadata_raw_bytes:prior?prior.metadata_raw_bytes:0,index_raw_bytes:prior?prior.index_raw_bytes:0,kinds:{...(prior?prior.kinds:{})}};
  const bytes=U.identity(JSON.stringify(event)).bytes;
  require(bytes<=CAPTURE_LIMITS.maximum_one_serialized_callback_bytes,"one complete callback serialized content fits64MiB host capture bound");
  budget.events++;budget.serialized_callback_bytes+=bytes;budget.kinds[event.kind]=(budget.kinds[event.kind]||0)+1;
  if(event.kind==="original_stream"){require(typeof event.encoded==="string","whole original encoded callback");budget.original_encoded_characters+=event.encoded.length;}
  if(event.kind==="complete_metadata_file"){require(typeof event.raw==="string","complete original metadata text");budget.metadata_raw_bytes+=U.identity(event.raw).bytes;}
  if(event.kind==="complete_metadata_index"||event.kind==="complete_window_index"){require(typeof event.raw==="string","complete original index text");budget.index_raw_bytes+=U.identity(event.raw).bytes;}
  require(budget.events<=CAPTURE_LIMITS.maximum_events&&budget.kinds[event.kind]<=allowed[event.kind],"all fixed callback counts bounded");
  require(budget.serialized_callback_bytes<=CAPTURE_LIMITS.maximum_serialized_callback_bytes,"all serialized callback content fits192MiB host capture bound");
  require(budget.original_encoded_characters<=CAPTURE_LIMITS.maximum_original_encoded_characters&&budget.metadata_raw_bytes<=CAPTURE_LIMITS.maximum_metadata_raw_bytes&&budget.index_raw_bytes<=CAPTURE_LIMITS.maximum_index_raw_bytes,"separate original encoded, metadata, and index capture bounds");
  return budget;
 }
 function pin(raw){return {blob_sha:Git.gitBlob(U.utf8(raw)),...U.identity(raw)};}
 function encode(v){return JSON.stringify(v,null,2)+"\n";}
 function splitUTF8(raw){
  const bytes=S.UTF8.encode(raw),pieces=[];let at=0;
  if(bytes.length===0)return [{index:0,start:0,end_exclusive:0,raw:"",identity:U.identity("")}];
  while(at<bytes.length){let end=Math.min(bytes.length,at+MAX);while(end<bytes.length&&(bytes[end]&192)===128)end--;
   require(end>at,"one bounded complete UTF8 interval");const piece=S.UTF8.decode(bytes.slice(at,end));
   require(U.identity(piece).bytes===end-at,"UTF8 interval bytes preserved");pieces.push({index:pieces.length,start:at,end_exclusive:end,raw:piece,identity:U.identity(piece)});at=end;
  }
  require(pieces.map(x=>x.raw).join("")===raw,"whole UTF8 positive readback");return pieces;
 }
 function planStorage(state,session){
  require(state.phase==="CAPTURED_COMPLETE_RESULT"&&state.complete_result_event!==null,"whole result captured before planning any output");
  const output=[],eventRows=state.events;
  function eventAt(row){const event=session.load(KEY+"events/"+row.ordinal);require(event&&event.kind===row.kind,"complete synchronous callback remains captured");return event;}
  const result=eventAt(eventRows[state.complete_result_event]).result,resultRaw=encode(result),resultPin=U.identity(resultRaw);
  require(result.complete_files.length===840&&result.complete_stream_receipts.length===930&&result.complete_encoded_characters===10441084,"whole fixed actual result, never partial");
  function add(name,raw){require(typeof raw==="string"&&!output.some(x=>x.name===name),"one complete fresh output name");const row={name,path:NS+"/"+name,raw,pin:pin(raw)};output.push(row);return row;}
  function whole(name,raw){
   const pieces=splitUTF8(raw).map(p=>{const row=add(name+"/part-"+String(p.index).padStart(4,"0")+".txt",p.raw);return {index:p.index,start:p.start,end_exclusive:p.end_exclusive,...row.pin,path:row.path};});
   const index={schema:"heptatorch.fixed840.complete-UTF8-parts.v1",whole:U.identity(raw),maximum_part_bytes:MAX,parts:pieces,complete_UTF8_roundtrip:true};
   const row=add(name+"/index.json",encode(index));return {whole:index.whole,index:row.pin,index_path:row.path,parts:pieces};
  }
  const resultParts=whole("complete-original840-result",resultRaw);
  const streams=eventRows.filter(x=>x.kind==="original_stream");
  require(streams.length===930&&new Set(streams.map(x=>x.member)).size===930,"all captured original encoded streams once");
  let text="",at=0;const streamRows=[];
  for(let n=0;n<streams.length;n++){
   const e=eventAt(streams[n]),r=result.complete_stream_receipts[n];
   require(e.member===r.member&&S.canonical(e.receipt)===S.canonical(r),"captured exact original stream receipt order");
   const got=U.identity(e.encoded);require(got.bytes===r.encoded_characters&&got.sha256===r.encoded_identity.sha256&&/^[A-Za-z0-9+/=]*$/.test(e.encoded),"whole captured original encoded bytes");
   streamRows.push({member:e.member,role:r.role,start:at,end_exclusive:at+e.encoded.length,complete_identity:r.complete_identity,compressed_identity:r.compressed_identity,encoded_identity:r.encoded_identity,chunk_count:r.chunk_count});
   text+=e.encoded;at+=e.encoded.length;
  }
  require(at===10441084,"all original10441084 Base64 characters retained without re-encoding");
  const payloadParts=[];
  for(let start=0;start<text.length;start+=MAX){const end=Math.min(text.length,start+MAX),row=add("original-encoded-payloads/part-"+String(payloadParts.length).padStart(4,"0")+".txt",text.slice(start,end));payloadParts.push({index:payloadParts.length,start,end_exclusive:end,...row.pin,path:row.path});}
  const payloadIndex={schema:"heptatorch.main3870.original840.lossless-original-encoded-storage.v1",receiving_run:50504367476,original_artifact:17311350463,original_encoded_characters:10441084,original_encoded_streams:930,storage_part_maximum_bytes:MAX,complete_original_result:resultPin,whole_original_encoded_text:U.identity(text),parts:payloadParts,complete_streams:streamRows,archive_reencoded:false,original_payload_byte_hashes_verified_before_storage:true,complete_original_logs:S.fixed.logs,qualification:"TRANSPORT_STORAGE_ONLY"};
  const payloadRow=add("original-encoded-payloads/index.json",encode(payloadIndex));
  const rawOriginals=[];
  for(const row of eventRows){
   if(!["complete_metadata_index","complete_metadata_file","complete_window_index"].includes(row.kind))continue;
   const e=eventAt(row);
   if(e.kind==="complete_metadata_index")rawOriginals.push({kind:e.kind,path:e.path,storage:whole("metadata/index",e.raw)});
   if(e.kind==="complete_metadata_file")rawOriginals.push({kind:e.kind,ordinal:e.ordinal,path:e.path,storage:whole("metadata/file-"+String(e.ordinal).padStart(4,"0"),e.raw)});
   if(e.kind==="complete_window_index")rawOriginals.push({kind:e.kind,index:e.index,storage:whole("window-index/window-"+String(e.index).padStart(2,"0"),e.raw)});
  }
  require(rawOriginals.length===31,"22 complete metadata, one metadata index, eight complete window indexes stored separately");
  const originalRows=add("complete-metadata-storage.json",encode({schema:"heptatorch.main3870.original840.complete-metadata-storage.v1",complete_originals:rawOriginals,all_original_raw_UTF8_bytes_preserved:true,original_reports_reserialized:false}));
  const callbackRows=eventRows.map((row,ordinal)=>{
   const e=eventAt(row),value={ordinal,kind:e.kind};
   for(const key of ["member","path","index","identity"])if(e[key]!==undefined)value[key]=e[key];
   if(e.kind==="original_stream")value.complete_receipt=e.receipt;
   if(e.kind==="complete_original_file"||e.kind==="complete_window")value.complete_receipt=e.receipt;
   if(e.kind==="complete_metadata_file")value.complete_original_file=e.complete_original_file;
   if(e.raw!==undefined)value.complete_original_raw=U.identity(e.raw);
   if(e.encoded!==undefined)value.complete_original_encoded=U.identity(e.encoded);
   if(e.kind==="complete_result")value.complete_original_result=resultPin;
   return value;
  });
  const callbacks=whole("complete-callback-metadata",encode(callbackRows));
  const summary={schema:"heptatorch.main3870.original840.captured-storage-plan.v1",status:"COMPLETE_ORIGINAL_RESULT_CAPTURED_STORAGE_PENDING",source_inputs:input.complete_source_bundle.pin,output_namespace:NS,complete_original_result:resultParts,complete_original_encoded_payload_index:payloadRow.pin,complete_metadata_storage:originalRows.pin,complete_callback_metadata:callbacks,callback_count:eventRows.length,complete_capture_content_budget:state.capture_budget,capture_content_limits:CAPTURE_LIMITS,V8_heap_usage_not_measured:true,whole_original_files:840,whole_original_bytes:112578843,complete_original_streams:930,complete_original_chunks:1336,complete_metadata_and_window_originals:31,per_saved_text_part_limit:MAX,original_receiving_run_conclusion:"failure",original_window2_finalization_failure_preserved:true,host_independently_read_original_ZIP_TAR:false,original_numeric_qualification:"HOLD",all_complete_result_and_callback_values_captured_before_storage:true};
  add("storage-plan.json",encode(summary));
  require(output.every(x=>x.pin.bytes<=MAX),"every persisted output, including complete indexes, is bounded to675000 UTF8 bytes");
  return {schema:"heptatorch.main3870.original840.complete-persistence-plan.v1",summary,output};
 }
 async function execute(mode,io,session,authorization){
  require(mode==="decode-and-persist"||mode==="persist-captured-only","two explicit stages only");
  require(authorization==="ROOT_REVIEWED_FIXED840_SINGLE_RECEIVE_V1","explicit root-reviewed fixed-source execution");
  require(io&&typeof io.readBlobRaw==="function"&&typeof io.createBlobUTF8==="function"&&session&&typeof session.load==="function"&&typeof session.store==="function","exact immutable IO and synchronous session capture API");
  let state=session.load(KEY+"capture-state"),phase=mode;
  function progress(value){session.store(KEY+"progress",value);if(typeof session.progress==="function")session.progress(value);}
  async function bounded(operation,label){
   let timer;const value=await Promise.race([Promise.resolve().then(operation),new Promise((_,reject)=>{timer=setTimeout(()=>reject(Error("45-second immutable IO deadline; outcome may be unknown: "+label)),IO_MS);})]).finally(()=>clearTimeout(timer));return value;
  }
  async function save(row){
   const k=KEY+"persistence/"+row.pin.blob_sha,prior=session.load(k);
   if(prior){
    require(prior.expected.bytes===row.pin.bytes&&prior.expected.sha256===row.pin.sha256,"same immutable intended content on explicit storage continuation");
    const got=await bounded(()=>io.readBlobRaw(row.pin.blob_sha),"read-only probe "+row.pin.blob_sha);
    require(got===row.raw,"prior complete/unknown write independently recovered in full; never blindly recreate");
    const done={state:"COMPLETE_READBACK",path:row.path,expected:row.pin,read_only_recovery:true};session.store(k,done);return done;
   }
   session.store(k,{state:"CREATE_PENDING_UNKNOWN_UNTIL_RESPONSE",path:row.path,expected:row.pin,complete_raw:row.raw});
   const made=await bounded(()=>io.createBlobUTF8(row.raw),"create "+row.pin.blob_sha);
   require(made===row.pin.blob_sha,"one exact expected Git blob SHA from create");
   session.store(k,{state:"CREATE_CONFIRMED_READBACK_PENDING",path:row.path,expected:row.pin,complete_raw:row.raw});
   const got=await bounded(()=>io.readBlobRaw(row.pin.blob_sha),"full readback "+row.pin.blob_sha);
   require(got===row.raw,"complete immutable whole-byte readback after create");
   const done={state:"COMPLETE_READBACK",path:row.path,expected:row.pin,read_only_recovery:false};session.store(k,done);return done;
  }
  try{
   if(mode==="decode-and-persist"){
    require(!state&&!session.load(KEY+"START"),"fresh explicit namespace guard: existing execution never silently re-decodes");
    const start={schema:"heptatorch.main3870.original840.explicit-host-start.v1",output_namespace:NS,receiving_run:S.fixed.receiving,original:S.fixed.original,source_bundle:input.complete_source_bundle.pin,complete_source_files:Object.fromEntries(Object.entries(input.complete_sources).map(([k,v])=>[k,v.pin])),mode,archive_decoder_called:false,created_UTC:new Date().toISOString()};
    session.store(KEY+"START",start);
    state={schema:"heptatorch.main3870.original840.session-capture-state.v1",phase:"READING_FIXED_INPUTS",events:[],complete_result_event:null,receiver_calls:0,capture_budget:null,complete_fixed_input_reads:[]};session.store(KEY+"capture-state",state);
    for(const row of S.fixed.logs){
     const raw=await bounded(()=>io.readBlobRaw(row.whole_log.blob),"fixed whole log "+row.job_id);bound(raw,row.whole_log,"fixed complete log "+row.job_id);
     session.store(KEY+"whole-log/"+row.whole_log.blob,raw);state.complete_fixed_input_reads.push(row.whole_log);session.store(KEY+"capture-state",state);
    }
    const startRaw=encode({...start,complete_fixed_input_reads:state.complete_fixed_input_reads,complete_whole_logs_preloaded_and_hash_bound:true});
    session.store(KEY+"complete-start-raw",startRaw);await save({path:NS+"/START.json",raw:startRaw,pin:pin(startRaw)});
    state.phase="DECODING";state.receiver_calls=1;session.store(KEY+"capture-state",state);phase="DECODING";
    function capture(event){
     const nextBudget=accountCapture(state.capture_budget,event);
     const ordinal=state.events.length;session.store(KEY+"events/"+ordinal,event);state.capture_budget=nextBudget;
     state.events.push({ordinal,kind:event.kind,member:event.member===undefined?null:event.member,path:event.path===undefined?null:event.path});
     if(event.kind==="complete_result"){state.complete_result_event=ordinal;state.phase="CAPTURED_COMPLETE_RESULT";}
     session.store(KEY+"capture-state",state);
     if(event.kind==="complete_original_file"&&(event.receipt.ordinal%50===49||event.receipt.ordinal===839))progress({phase:"DECODING",complete_original_files:event.receipt.ordinal+1,last_complete_original:event.receipt.path,all_callback_values_captured:true,remote_writes_during_decode:0});
    }
    const receiver=makeReceiver(S);
    const result=await receiver.receive(async record=>{
     const raw=session.load(KEY+"whole-log/"+record.blob);bound(raw,record,"preloaded exact log bytes");return raw;
    },capture);
    require(state.phase==="CAPTURED_COMPLETE_RESULT"&&state.complete_result_event!==null,"whole receiver result synchronously captured before return");
    require(state.capture_budget.events===1812&&state.capture_budget.original_encoded_characters===10441084&&S.canonical(state.capture_budget.kinds)===S.canonical(CAPTURE_LIMITS.expected_kinds),"all1812 original callback events captured exactly once within measured content bounds");
    const captured=session.load(KEY+"events/"+state.complete_result_event).result;
    require(S.canonical(captured)===S.canonical(result),"complete returned result equals already-captured result");
    session.store(KEY+"returned-result-identity",U.identity(encode(result)));
    for(const row of S.fixed.logs)session.store(KEY+"whole-log/"+row.whole_log.blob,null);
   }else{
    require(state&&state.receiver_calls===1&&state.phase==="CAPTURED_COMPLETE_RESULT"&&state.complete_result_event!==null,"explicit persistence-only continuation requires existing whole captured result");
   }
   phase="PLANNING_STORAGE";
   let plan=session.load(KEY+"complete-persistence-plan");
   if(!plan){plan=planStorage(state,session);session.store(KEY+"complete-persistence-plan",plan);}
   require(plan.schema==="heptatorch.main3870.original840.complete-persistence-plan.v1","full deterministic captured storage plan");
   phase="PERSISTING";const complete=[];
   for(let n=0;n<plan.output.length;n++){
    const row=plan.output[n];await save(row);complete.push({path:row.path,...row.pin});
    session.store(KEY+"complete-persistence-readbacks",complete);
    progress({phase:"PERSISTING",complete_files:n+1,expected_files:plan.output.length,last:row.path,complete_original_result_captured:true,archive_decoder_reexecuted:false});
   }
   const terminal={schema:"heptatorch.main3870.original840.complete-durable-terminal.v1",status:"PASS_COMPLETE_FIXED840_CAPTURED_RESULT_AND_LOSSLESS_STORAGE_ONLY",output_namespace:NS,complete_original_result:plan.summary.complete_original_result,complete_original_encoded_payload_index:plan.summary.complete_original_encoded_payload_index,complete_metadata_storage:plan.summary.complete_metadata_storage,complete_callback_metadata:plan.summary.complete_callback_metadata,complete_stored_files:complete,complete_stored_file_count:complete.length,complete_stored_bytes:complete.reduce((n,x)=>n+x.bytes,0),receiver_calls:state.receiver_calls,explicit_execution_mode:"decode-and-persist",original_receiving_run_status:"completed",original_receiving_run_conclusion:"failure",window2_finalization_failure_preserved:true,complete_original_files_received:840,complete_original_bytes_received:112578843,complete_original_case_files:784,complete_original_context_files:56,original_12_field_streams:930,original_chunks:1336,original_encoded_characters:10441084,maximum_saved_text_part_bytes:MAX,maximum_IO_wait_ms:IO_MS,complete_capture_content_budget:state.capture_budget,capture_content_limits:CAPTURE_LIMITS,V8_heap_usage_not_measured:true,complete_result_captured_before_remote_IO:true,all_callback_bodies_captured_before_remote_IO:true,remote_IO_during_decode:false,blind_mutating_retries:0,native_reexecuted:false,Torch_reexecuted:false,original_ZIP_TAR_reexecuted:false,qualification:"HOLD_COMPLETE_ORIGINAL_APPLICATION_SEMANTIC_REVIEW"};
   const terminalRaw=encode(terminal);session.store(KEY+"complete-terminal-raw",terminalRaw);session.store(KEY+"complete-terminal-value",terminal);
   const terminalRow={path:NS+"/complete-durable-terminal.json",raw:terminalRaw,pin:pin(terminalRaw)};
   await save(terminalRow);session.store(KEY+"FINAL",{status:terminal.status,terminal:{path:terminalRow.path,...terminalRow.pin},outputs:complete});
   return {status:terminal.status,terminal:{path:terminalRow.path,...terminalRow.pin},complete_stored_file_count:complete.length,complete_original_file_count:840,complete_original_bytes:112578843,qualification:terminal.qualification};
  }catch(error){
   const failure={schema:"heptatorch.main3870.original840.host-stage-interruption.v1",status:"HOST_STAGE_FAILURE_OR_UNKNOWN_STORAGE_OUTCOME",phase,mode,complete_error:String(error),complete_stack:error&&error.stack||null,capture_state:state,complete_result_captured:!!(state&&state.complete_result_event!==null),resume_instruction:state&&state.complete_result_event!==null?"explicit persist-captured-only; do not decode again":"stop for root review; preserve any in-flight IO boundary",automatic_mutating_retry:false,original_failure_records_changed:false};
   session.store(KEY+"complete-interruption",failure);throw error;
  }
 }
 return Object.freeze({execute,planStorage,splitUTF8,accountCapture,captureLimits:CAPTURE_LIMITS,outputNamespace:NS,sessionPrefix:KEY});
}