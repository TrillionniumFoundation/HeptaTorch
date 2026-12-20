function createDptrMetadataDurableIO(S,U,git,Capture,BaseFactory,tools,state,config) {
 "use strict";
 const need=(value,message)=>{if(!value)throw Error("dptr durable IO: "+message);};
 const pin=raw=>({blob_sha:git(raw),...U.identity(raw)});
 const same=(a,b)=>a.bytes===b.bytes&&a.sha256===b.sha256;
 const captures=[],captureRaws=new Map(),fallback=new Map(),stateFailures=[],failures=[],readEvents=[],published=new Map(),sourceCache=new Map(),originalIOFailures=[];
 let stopped=false,admitted=false,claimSpent=false,logReads=0,cursor=0,writeBusy=false,binaryCaptureBytes=0,savedCaptureStorage=null;
 const releasedCaptures=new Map(),toolThrowRecords=[],rawToolThrows=[];
 need(config&&config.schema==="heptatorch.main3908.dptr-inline.durable-io-configuration.v1","explicit fixed IO configuration");
 need(typeof config.namespace==="string"&&/^[A-Za-z0-9:._/-]{1,180}$/.test(config.namespace),"one explicit capture namespace");
 need(state&&typeof state.get==="function"&&typeof state.set==="function","synchronous session capture state");
 need(Array.isArray(config.source_read_roster)&&Array.isArray(config.publication_plan),"complete ordered source and original publication rosters");
 need(config.maximum_raw_part_bytes===675000&&config.maximum_encoded_blob_bytes===1048576&&config.maximum_whole_file_bytes===2687657,"unchanged original binary storage bounds");
 const ns=config.namespace,clone=v=>Capture.unpack(Capture.pack(v));
 function error(e){return {name:String(e&&e.name||"Error"),message:String(e&&e.message||e),complete_stack:typeof e?.stack==="string"?e.stack:null};}
 function retainOriginalIOFailure(key,value,packed) {
  if(!key.startsWith(ns+":git:"))return;
  const exact404=r=>r?.isError===true&&r.structuredContent?.error_code==="NOT_FOUND"&&String(r.structuredContent?.error_data?.status)==="404";
  const response=value?.complete_response??value?.complete_tool_response;
  const rows=Array.isArray(value)?value:[value];
  const failure=!!value?.complete_error||!!value?.complete_exception
   ||(response?.isError===true&&!exact404(response))
   ||rows.some(row=>row&&(["THROWN_READ","UNKNOWN_CREATE_OUTCOME"].includes(row.status)||row.complete_exception));
  if(failure)originalIOFailures.push({key,ordinal:originalIOFailures.length,complete_reversible_original_IO_value:packed});
 }
 function set(key,value) {
  const packed=Capture.pack(value);fallback.set(key,packed);
  retainOriginalIOFailure(key,value,packed);
  try{const r=state.set(key,packed);need(!(r&&typeof r.then==="function"),"state capture is synchronous");}
  catch(e){stopped=true;stateFailures.push({key,complete_pending_value:packed,complete_error:error(e)});throw e;}
 }
 function get(key) {
  const packed=fallback.has(key)?fallback.get(key):state.get(key);
  return packed===undefined||packed===null?packed:Capture.unpack(packed);
 }
 function describeThrown(value) {
  if(value instanceof Error){
   const properties=Object.create(null),stackDescriptor=Object.getOwnPropertyDescriptor(value,"stack"),completeError=error(value);
   for(const [key,d] of Object.entries(Object.getOwnPropertyDescriptors(value))){
    if(key==="stack"&&!Object.hasOwn(d,"value")){properties[key]=completeError.complete_stack;continue;}
    need(Object.hasOwn(d,"value"),"thrown Error other own properties must be data");
    properties[key]=d.value;
   }
   return {kind:"Error",complete_error:completeError,complete_own_value_properties:Capture.pack(properties),
    native_stack_accessor_observed:!!stackDescriptor&&!Object.hasOwn(stackDescriptor,"value")};
  }
  return {kind:value===null?"null":typeof value,complete_reversible_value:Capture.pack(value)};
 }
 async function guardedTool(name,request) {
  const completeRequest=clone(request);
  try{return await tools[name](request);}
  catch(original){
   const ordinal=rawToolThrows.length,key=ns+":tool-throw:"+ordinal;
   const rawRecord={ordinal,operation:name,complete_request:completeRequest,complete_original_thrown_value:original};
   rawToolThrows.push(rawRecord);
   let record;
   try{
    record={ordinal,operation:name,complete_request:completeRequest,complete_original_throw:describeThrown(original),
     normalization:"DISTINCT_ERROR_WRAPPER_FOR_UNCHANGED_BASE_ONLY",original_thrown_value_replaced:false,
     complete_secondary_capture_exception:null};
    toolThrowRecords.push(record);
    const packed=Capture.pack(record);fallback.set(key,packed);
    try{set(key,record);}
    catch(secondary){
     record.complete_secondary_capture_exception=describeThrown(secondary);
     fallback.set(key,Capture.pack(record));
    }
   }catch(encodingFailure){
    stopped=true;
    const e=Error("original tool throw retained locally; complete descriptor capture failed");
    e.complete_original_tool_throw=rawRecord;e.complete_descriptor_failure=encodingFailure;
    throw e;
   }
   const wrapped=Error("tool threw "+record.complete_original_throw.kind+"; complete original retained at "+key);
   wrapped.name="DptrRecordedToolThrow";
   wrapped.complete_original_tool_throw=record;
   wrapped.complete_original_tool_throw_is_distinct_from_wrapper=true;
   throw wrapped;
  }
 }
 const boundedTools={
  mcp__codex_apps__github_fetch_blob:request=>guardedTool("mcp__codex_apps__github_fetch_blob",request),
  mcp__codex_apps__github_create_blob:request=>guardedTool("mcp__codex_apps__github_create_blob",request)
 };
 const base=BaseFactory(U,git,boundedTools,{get,set},ns+":git");
 const sourcePins=new Map(config.source_read_roster.map(row=>[row.blob_sha,row]));
 need(sourcePins.size===config.source_read_roster.length,"unique immutable source rows");
 function live(){need(!stopped&&!base.audit().quarantined,"attempt stopped; no automatic continuation");}
 function failed(e,operation) {
  stopped=true;
  const row={operation,complete_error:error(e),complete_tool_response:e?.complete_tool_response??null,complete_detail:e?.detail??null,complete_primary_IO_failure:originalIOFailures[0]??null,secondary_capture_errors_do_not_replace_original_IO_evidence:true};
  failures.push(clone(row));
  try{set(ns+":failure:"+failures.length,row);}catch(secondary){stateFailures.push({operation:"capture-adapter-failure",complete_error:error(secondary),original_error_retained:true});}
  return e;
 }
 function capture(record) {
  const envelope=Capture.pack(record),raw=Capture.render(envelope),identity=U.identity(raw);
  need(identity.bytes<=16777216,"one complete captured record at most16MiB");
  need(captures.length<256,"bounded fixed host callback population");
  const added=envelope.binary_fields.reduce((n,r)=>n+r.identity.bytes,0);
  need(binaryCaptureBytes+added<=config.maximum_total_captured_binary_bytes,"complete fixed binary capture population");
  const key=ns+":host-capture:"+String(captures.length).padStart(4,"0");
  const row={ordinal:captures.length,key,identity,binary_fields:envelope.binary_fields.length,binary_bytes:added,kind:typeof record?.kind==="string"?record.kind:null};
  captureRaws.set(key,raw);captures.push(row);binaryCaptureBytes+=added;
  try{const r=state.set(key,envelope);need(!(r&&typeof r.then==="function"),"complete host capture is synchronous");}
  catch(e){stopped=true;stateFailures.push({key,complete_pending_value:envelope,complete_error:error(e)});throw e;}
  return true;
 }
 async function readBlobRaw(expected) {
  try{
   live();need(expected&&/^[0-9a-f]{40}$/.test(expected.blob_sha),"exact immutable read locator");
   const source=sourcePins.get(expected.blob_sha);
   if(source){
    S.same({blob_sha:expected.blob_sha,bytes:expected.bytes,sha256:expected.sha256},{blob_sha:source.blob_sha,bytes:source.bytes,sha256:source.sha256},"source read has full frozen identity");
    need(expected.path===undefined||expected.path===source.path,"source path agrees with fixed read roster");
    const cached=sourceCache.get(expected.blob_sha);
    if(cached!==undefined){readEvents.push({role:"SOURCE_VERIFIED_CACHE",pin:clone(source)});return cached;}
    const raw=await base.read(source,"fixed-source/"+source.role);
    sourceCache.set(source.blob_sha,raw);readEvents.push({role:"SOURCE_COMPLETE_REMOTE",pin:clone(source)});return raw;
   }
   for(const role of ["host_start","root_authorization","runner_start"]){
    const p=config.control_pins?.[role];
    if(p&&p.blob_sha===expected.blob_sha){need(claimSpent,"control read requires this attempt's claimed local guard");S.same(expected,p,"exact complete control locator");const key="control/"+role;if(sourceCache.has(key))return sourceCache.get(key);const raw=await base.read(p,key);sourceCache.set(key,raw);readEvents.push({role:"CONTROL_COMPLETE_REMOTE",control:role,pin:clone(p)});return raw;}
   }
   S.same(expected,config.frozen_log,"only the exact original frozen log is permitted outside the source/control roster");
   need(admitted&&logReads===0,"original frozen log only once after all complete START/GO readbacks");
   logReads++;set(ns+":log-read",{count:logReads,phase:"DISPATCHED_ONCE",pin:config.frozen_log});
   const raw=await base.read(config.frozen_log,"fixed-original-log-after-durable-START");
   readEvents.push({role:"ORIGINAL_LOG_COMPLETE_REMOTE",pin:clone(config.frozen_log)});
   set(ns+":log-read",{count:logReads,phase:"WHOLE_VERIFIED",pin:config.frozen_log});
   return raw;
  }catch(e){throw failed(e,"readBlobRaw");}
 }
 async function admit() {
  try{
   live();need(!claimSpent,"one admission per adapter");claimSpent=true;
   need(get(ns+":actual-guard")===undefined||get(ns+":actual-guard")===null,"old START/guard is retained and cannot be restarted");
   need(config.source_read_roster.every(row=>sourceCache.has(row.blob_sha)),"all fixed source inputs were completely read before actual admission");
   set(ns+":actual-guard",{schema:"heptatorch.main3908.dptr-inline.local-attempt-guard.v1",status:"CLAIMED_BEFORE_CONTROL_READS",namespace:ns,source_manifest:config.source_manifest,control_pins:config.control_pins,cross_runtime_restart_permitted:false});
   for(const role of ["host_start","root_authorization","runner_start"]){
    need(config.control_pins?.[role]&&config.expected_controls?.[role],"complete independently durable control pin and expected value");
    const raw=await readBlobRaw(config.control_pins[role]);
    S.same(S.parse(raw,"durable "+role).value,config.expected_controls[role],"all exact source-bound "+role+" fields");
   }
   admitted=true;
   set(ns+":actual-guard",{schema:"heptatorch.main3908.dptr-inline.local-attempt-guard.v1",status:"ALL_CONTROL_BYTES_VERIFIED_BEFORE_LOG",namespace:ns,source_manifest:config.source_manifest,control_pins:config.control_pins,cross_runtime_restart_permitted:false});
   return {complete_control_pins:clone(config.control_pins),complete_source_inputs:config.source_read_roster.length,original_log_reads:logReads,actual_receiver_called:false};
  }catch(e){throw failed(e,"admit");}
 }
 function equalPin(a,b){return a&&b&&a.blob_sha===b.blob_sha&&same(a,b);}
 function verifyExpected(next,path,bytes,details){
  need(next&&next.path===path&&next.kind===details.kind,"exact inventory/part/whole-file publication order");
  S.relative(path,"original publication path");need(bytes instanceof Uint8Array&&bytes.length===next.bytes,"complete expected original binary size");
  const identity=U.identity(bytes);
  if(next.identity)need(same(identity,next.identity),"complete expected original binary SHA");
  if(details.kind==="complete-original-raw-part"){
   need(details.file_ordinal===next.file_ordinal&&details.file_path===next.file_path,"raw part file binding");
   S.same(details.part,next.part,"all original part identity, interval, member and chunk fields");
  }else if(details.kind==="complete-original-file"){
   need(details.original_inventory_file.ordinal===next.file_ordinal&&details.original_inventory_file.path===path,"whole file inventory binding");
   need(same(details.original_inventory_file.complete_identity,identity),"whole original inventory identity");
  }else need(details.kind==="complete-original-inventory","one original inventory");
  return identity;
 }
 async function readPublished(receipt) {
  try{
   live();const saved=published.get(receipt?.path);
   need(saved&&S.canonical(saved.receipt)===S.canonical(receipt),"only an exact completed publication receipt may be read");
   const indexRaw=await base.read(receipt.index,"complete-original-index/"+receipt.ordinal);
   const core=S.parse(indexRaw,"complete durable original index").value;
   need(indexRaw===S.canonical(core)+"\n"&&S.canonical(core)===S.canonical(saved.core),"whole index bytes and all exact original metadata fields");
   let bytes;
   if(core.storage.kind==="base64-raw"){
    const encoded=await base.read(core.storage.blob,"complete-original-base64/"+receipt.ordinal);
    need(U.identity(encoded).bytes<=1048576,"bounded whole encoded Git object");
    bytes=Capture.decodeBase64(encoded,core.identity);
   }else{
    need(core.storage.kind==="complete-saved-original-parts","one strict saved-parts wholefile index");
    bytes=new Uint8Array(core.identity.bytes);let at=0;
    for(let i=0;i<core.storage.parts.length;i++){
     const p=core.storage.parts[i];
     need(p.index===i&&p.start===at&&p.end===p.start+p.identity.bytes,"wholefile exact contiguous original ranges");
     const part=await readPublished(p.publication);
     need(same(U.identity(part),p.identity)&&part.length===p.end-p.start,"entire immutable stored original part");
     bytes.set(part,p.start);at=p.end;
    }
    need(at===bytes.length,"wholefile final total EOF");
   }
   need(same(U.identity(bytes),core.identity)&&same(core.identity,receipt.identity),"entire whole original identity after real remote readback");
   return bytes;
  }catch(e){throw failed(e,"readPublished");}
 }
 async function publishOriginal(path,bytes,details) {
  let owns=false;
  try{
   live();need(admitted&&logReads===1,"only an admitted actual host may publish original bytes");need(!writeBusy,"single sequential original writer");
   writeBusy=true;owns=true;
   const next=config.publication_plan[cursor],original=bytes.slice(),identity=verifyExpected(next,path,original,details),fullDetails=clone(details);
   const ordinal=cursor;let storage;
   if(details.kind==="complete-original-file"){
    need(Array.isArray(details.complete_saved_parts)&&details.complete_saved_parts.length===next.parts.length,"all already saved original file parts");
    const parts=[];let at=0;const assembled=new Uint8Array(identity.bytes);
    for(let i=0;i<details.complete_saved_parts.length;i++){
     const p=details.complete_saved_parts[i],expected=next.parts[i],prior=published.get(expected.storage_path);
     S.keys(p,["file_ordinal","file_path","index","start","end","identity","receipt"],"whole original saved-part row");
     need(prior&&p.file_ordinal===next.file_ordinal&&p.file_path===path&&p.index===i&&p.start===at&&p.start===expected.start&&p.end===expected.end&&same(p.identity,expected.identity),"wholefile original part binding and order");
     need(p.receipt.path===expected.storage_path&&same(p.receipt.identity,p.identity)&&p.receipt.full_remote_byte_readback_verified===true,"host's complete saved-part receipt");
     S.same(p.receipt.complete_publication,prior.receipt,"wholefile only reuses the exact earlier publication");
     const raw=await readPublished(prior.receipt);assembled.set(raw,p.start);at=p.end;
     parts.push({index:i,start:p.start,end:p.end,identity:clone(p.identity),publication:clone(prior.receipt)});
    }
    need(at===original.length&&same(U.identity(assembled),identity),"entire saved parts reproduce the supplied original wholefile through EOF");
    storage={kind:"complete-saved-original-parts",parts,large_whole_blob_created:false};
   }else{
    need(original.length<=675000,"raw original inventory/part storage at most675000 bytes");
    const encoded=Capture.encodeBase64(original),encodedPin=pin(encoded);
    need(encodedPin.bytes<=1048576&&same(U.identity(Capture.decodeBase64(encoded,identity)),identity),"bounded canonical raw-base64 complete round trip");
    const saved=await base.publish("original-"+String(ordinal).padStart(4,"0")+"-base64",encoded,encodedPin);
    need(equalPin(saved,encodedPin)&&saved.complete_remote_readback_verified===true,"encoded immutable Git object fully read back");
    storage={kind:"base64-raw",blob:encodedPin,canonical_base64:true,raw_bytes:original.length,empty_binary_original:original.length===0};
   }
   const core={schema:"heptatorch.main3908.dptr-inline.durable-original-index.v1",ordinal,path,kind:details.kind,identity,storage,complete_original_details:fullDetails,original_ZIP_or_TAR_decoded_here:false,native_or_Torch_executed_here:false};
   const indexRaw=S.canonical(core)+"\n",index=pin(indexRaw);
   need(index.bytes<=1048576,"complete index within original Git object storage cap");
   const returned=await base.publish("original-"+String(ordinal).padStart(4,"0")+"-index",indexRaw,index);
   need(equalPin(returned,index)&&returned.complete_remote_readback_verified===true,"complete index durably read back");
   const receipt={schema:"heptatorch.main3908.dptr-inline.durable-original-receipt.v1",ordinal,path,kind:details.kind,identity,index,storage_kind:storage.kind,complete_remote_readback_verified:true};
   published.set(path,{receipt,core});cursor++;
   set(ns+":published:"+String(ordinal).padStart(4,"0"),{receipt,complete_original_index:core});
   return clone(receipt);
  }catch(e){throw failed(e,"publishOriginal");}
  finally{if(owns)writeBusy=false;}
 }
 function snapshot() {
  return clone({schema:"heptatorch.main3908.dptr-inline.durable-IO-snapshot.v1",namespace:ns,source_manifest:config.source_manifest,
   admitted,claim_spent:claimSpent,stopped:stopped||base.audit().quarantined,original_log_read_attempts:logReads,
   next_original_publication:cursor,expected_original_publications:config.publication_plan.length,
   complete_published_receipts:[...published.values()].map(x=>x.receipt),complete_input_read_events:readEvents,
   complete_capture_roster:captures,total_captured_binary_bytes:binaryCaptureBytes,
   complete_released_capture_references:[...releasedCaptures.values()],resident_complete_capture_records:captureRaws.size,
   complete_state_write_failures:stateFailures,complete_adapter_failures:failures,
   complete_primary_IO_failure:originalIOFailures[0]??null,complete_original_IO_failure_evidence:originalIOFailures,
   complete_original_tool_throw_evidence:toolThrowRecords,
   complete_raw_tool_throws_retained_locally:rawToolThrows.length,
   all_tool_throws_are_normalized_only_after_complete_local_capture:true,
   secondary_capture_errors_do_not_replace_original_IO_evidence:true,
   complete_base_IO:base.audit(),automatic_retry:false,cross_runtime_resume_permitted:false,
   all_capture_values_are_reversible_plain_envelopes:true,source_or_log_ref_writes:false});
 }
 function captureRaw(key){need(captureRaws.has(key),"one resident complete captured record; released records have explicit immutable references");return captureRaws.get(key);}
 function captureValue(key) {
  need(captureRaws.has(key)||releasedCaptures.has(key),"one complete capture or verified immutable storage reference");
  return captureRaws.has(key)?{complete_capture_raw:captureRaws.get(key),complete_remote_storage:null}
   :{complete_capture_raw:null,complete_remote_storage:clone(releasedCaptures.get(key))};
 }
 function releaseCapturedCopies(storage) {
  try{
   live();need(savedCaptureStorage!==null,"complete capture index was durably read back");
   S.same(storage,savedCaptureStorage,"exact completed capture-storage result before release");
   let released=0,bytes=0;
   for(const row of storage.complete_records){
    if(releasedCaptures.has(row.key))continue;
    const raw=captureRaw(row.key);need(same(U.identity(raw),row.identity),"complete capture unchanged before releasing duplicates");
    const descriptor={schema:"heptatorch.main3908.dptr-inline.released-capture-reference.v1",key:row.key,
     identity:clone(row.identity),complete_parts:clone(row.parts),complete_capture_index:clone(storage.index),
     all_parts_whole_remote_readback_verified:true,complete_raw_recoverable:true};
    const packed=Capture.pack(descriptor);
    releasedCaptures.set(row.key,descriptor);fallback.set(row.key,packed);captureRaws.delete(row.key);
    released++;bytes+=row.identity.bytes;
    try{const r=state.set(row.key,packed);need(!(r&&typeof r.then==="function"),"capture release is synchronous");}
    catch(e){stateFailures.push({key:row.key,complete_pending_value:packed,complete_error:error(e)});throw e;}
   }
   return {released_record_count:released,released_serialized_bytes:bytes,all_released_records_have_complete_immutable_parts:true};
  }catch(e){throw failed(e,"releaseCapturedCopies");}
 }
 function stateRows(){return [...fallback.entries()].map(([key,value])=>({key,complete_plain_envelope:value}));}
 async function persistCaptured() {
  try{
   live();need(admitted,"actual control admission before persisting captures");
   const queue=captures.slice(),saved=[];
   for(const row of queue){
    const raw=captureRaw(row.key);need(same(U.identity(raw),row.identity),"complete captured record unchanged");
    const parts=[];
    for(let offset=0,index=0;offset<raw.length;offset+=675000,index++){
     const body=raw.slice(offset,offset+675000);need(!/[^\x00-\x7f]/.test(body),"capture serializer is lossless ASCII");
     const p=pin(body);await base.publish("capture-"+row.ordinal+"-part-"+index,body,p);parts.push({index,byte_offset:offset,character_offset:offset,...p});
    }
    need(parts.reduce((n,p)=>n+p.bytes,0)===row.identity.bytes,"entire captured record stored through EOF");
    saved.push({...row,parts,whole_blob_created:false});
   }
   const index={schema:"heptatorch.main3908.dptr-inline.complete-captured-records.v1",namespace:ns,source_manifest:config.source_manifest,complete_records:saved,record_count:saved.length,all_captured_records_preserved:true,source_original_binary_lexemes_not_reparsed:true};
   const raw=S.canonical(index)+"\n",p=pin(raw);need(p.bytes<=1048576,"complete capture index cap");
   await base.publish("complete-captured-records-index",raw,p);
   savedCaptureStorage={index:p,record_count:saved.length,complete_records:saved};
   return clone(savedCaptureStorage);
  }catch(e){throw failed(e,"persistCaptured");}
 }
 return Object.freeze({readBlobRaw,capture,publishOriginal,readPublished,snapshot,admit,captureRaw,captureValue,stateRows,persistCaptured,releaseCapturedCopies,originalToolThrows:()=>rawToolThrows.slice()});
}