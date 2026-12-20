function createMain3908GlobalRootRunner(E,Base,Capture,manifest,manifestPin,tools,state,bootstrap) {
 "use strict";
 const {U,P,git}=E,canon=value=>P.canonical(value)+"\n",equal=P.valueEqual;
 const need=(v,m)=>{if(!v)throw Error("main3908 global Root wrapper: "+m);};
 const identity=p=>({blob_sha:p.blob_sha,bytes:p.bytes,sha256:p.sha256});
 const local=new Map(),stateFailures=[],captureSlots=new Map(),publicationPins=new Map(),rawExceptions=[];
 let base=null,spent=false,executorCalls=0,phase="SOURCE_PREPARED",completeReturn=null,completeReturnRaw=null,outerTerminal=null,terminalStorage=null,stopped=false;
 need(manifest.schema==="heptatorch.main3908.complete-global.durable-source-manifest.v1"&&manifest.actual_START===null&&manifest.actual_GO===null,"source-only exact manifest with no actual controls");
 need(equal(identity(manifest.source_profile),identity(E.sourceProfilePin))&&equal(manifest.complete_global_plan,E.planPin),"source-owned profile and complete plan match environment");
 need(state&&typeof state.get==="function"&&typeof state.set==="function","explicit synchronous Root capture state");
 need(tools&&typeof tools.mcp__codex_apps__github_fetch_blob==="function"&&typeof tools.mcp__codex_apps__github_create_blob==="function","only immutable Git read/create capabilities");
 function err(e){
  if(e===null||e===undefined)return {name:"NonErrorThrow",message:String(e),complete_stack:null,complete_thrown_value:e===null?{type:"null",value:null}:{type:"undefined"}};
  return {name:String(e.name||"Error"),message:String(e.message||e),complete_stack:typeof e.stack==="string"?e.stack:null,
   complete_tool_response:e.complete_tool_response===undefined?null:e.complete_tool_response,complete_detail:e.detail===undefined?null:e.detail};
 }
 function put(key,value){
  local.set(key,value);
  try{const returned=state.set(key,value);need(!(returned&&typeof returned.then==="function"),"capture and state writes are synchronous");}
  catch(e){const record={key,complete_pending_value:Capture.pack(value),complete_original_exception:err(e)};
   stateFailures.push(record);stopped=true;throw e;}
 }
 function get(key){return local.has(key)?local.get(key):state.get(key);}
 function capture(label,value){
  need(typeof label==="string"&&label.length<=200,"bounded complete capture label");
  const envelope=Capture.pack(value);captureSlots.set(label,envelope);
  put(manifest.namespace+":capture:"+label,envelope);return true;
 }
 function toolset(){
  async function call(method,args){
   let timer;
   try{return await Promise.race([tools[method](args),new Promise((_,reject)=>{timer=setTimeout(()=>reject(Error("45 second immutable Git outcome unknown; no automatic retry")),45000);})]);}
   catch(original){rawExceptions.push({operation:method,complete_request:args,complete_original_thrown_value:original});throw original;}
   finally{clearTimeout(timer);}
  }
  return {mcp__codex_apps__github_fetch_blob:a=>call("mcp__codex_apps__github_fetch_blob",a),
   mcp__codex_apps__github_create_blob:a=>call("mcp__codex_apps__github_create_blob",a)};
 }
 function sourceInput(){return P.parse(manifest.complete_pending_input_raw,"complete frozen pending input").value;}
 function pendingFor(input){
  need(input&&input.schema==="heptatorch.main3908.original48.complete-global-execution-input.v1"&&equal(input.source_profile,{bytes:E.sourceProfilePin.bytes,sha256:E.sourceProfilePin.sha256}),"exact source-owned input profile");
  need(input.execution_start===null&&input.prior_global_execution===null,"no prior START or implicit resume");
  const added=input.complete_added_saved_whole_receipts;
  need(Array.isArray(added)&&added.length<=243,"bounded exact missing243 additions");
  for(let i=0;i<added.length;i++){const r=added[i],p=r?.whole_receipt;
   need(r&&Object.keys(r).sort().join(",")==="ordinal,whole_receipt"&&r.ordinal===828+i&&E.plan.complete_originals[r.ordinal].saved_whole_receipt===null,"ordered missing suffix; no known828 replacement");
   need(p&&/^[0-9a-f]{40}$/.test(p.blob_sha)&&Number.isSafeInteger(p.bytes)&&p.bytes>0&&p.bytes<=1048576&&/^[0-9a-f]{64}$/.test(p.sha256),"whole bounded future receipt identity");}
  return {complete_known_whole_receipts:828+added.length,missing_whole_receipts:243-added.length,pending_ordinals:Array.from({length:243-added.length},(_,i)=>828+added.length+i)};
 }
 function expectedAuthorization(input){
  const pending=pendingFor(input);
  need(input.execute_actual_saved_original_bytes===true&&typeof input.execution_id==="string"&&/^[a-z0-9][a-z0-9._-]{0,95}$/.test(input.execution_id),"explicit future actual bare input");
  need(pending.missing_whole_receipts===0,"all243 receipts required before any prospective execution authorization");
  return {schema:"heptatorch.main3908.complete-global-root-authorization.v1",status:"GO_COMPLETE_GLOBAL96_SAVED1071_REPORTS_ONLY",
   source_profile:{bytes:E.sourceProfilePin.bytes,sha256:E.sourceProfilePin.sha256},complete_actual_bare_input_identity:U.identity(canon(input)),complete_global_plan:E.planPin,
   native_Python_or_Torch_execution_allowed:false,original_job_log_or_archive_read_allowed:false,original_compressed_stream_redecode_allowed:false,
   prior224_case_original_rereads_allowed:false,prior32_numeric_or_wire_reexecution_allowed:false,full14_or_full_rewrite_qualification_allowed:false,
   finite_context_original_rereads_for_global_context:[815,713,775],
   durable_wrapper:{schema:"heptatorch.main3908.complete-global.durable-root-binding.v1",complete_manifest:manifestPin,complete_programs:manifest.programs,
    complete_source_read_roster:manifest.complete_source_read_roster,namespace:manifest.namespace,
    actual_executor:"root",one_original_executor_call:true,one_new_original_START_before_payload_reads:true,
    complete_return_captured_before_storage:true,unknown_create_at_most_one_readonly_probe_then_stop:true,automatic_retry_or_resume:false}};
 }
 async function sourceOnly(){
  need(!spent,"SOURCE inspection cannot follow an actual attempt");
  const input=sourceInput(),p=pendingFor(input);
  need(input.execute_actual_saved_original_bytes===false&&input.execution_id===null&&p.missing_whole_receipts===243,"fixed original pending suffix and zero execution grant");
  const forbidden=()=>{throw Error("SOURCE_PENDING_EXECUTOR_MUST_PERFORM_ZERO_IO");};
  const pending=await E.execute(input,null,{claim:forbidden,read:forbidden,publish:forbidden,capture:forbidden},E);
  need(pending.status==="HOLD_MISSING_COMPLETE_ORIGINAL_RECEIPTS"&&pending.actual_STARTs===0&&pending.actual_original_reads===0&&pending.actual_case_comparisons===0,"unchanged original executor holds before all IO");
  return {schema:"heptatorch.main3908.complete-global.durable-SOURCE-result.v1",status:"HOLD_MISSING243_AND_SEPARATE_ROOT_GO",
   complete_manifest:manifestPin,complete_source_preparation:E.preparation,complete_original_pending:pending,complete_bootstrap:bootstrap,
   original_executor_actual_calls:0,actual_STARTs:0,original_or_prior_case_result_reads:0,native_or_Torch_executed:false,global_qualification:"HOLD"};
 }
 function snapshot(){
  return {schema:"heptatorch.main3908.complete-global.durable-local-snapshot.v1",phase,spent,original_executor_actual_calls:executorCalls,stopped:stopped||!!base?.audit().quarantined,
   complete_manifest:manifestPin,complete_base_IO:base?base.audit():null,
   complete_capture_slots:[...captureSlots].map(([label,envelope])=>({label,complete_reversible_envelope:envelope})),
   complete_state_write_failures:stateFailures,complete_verified_publications:[...publicationPins.values()],
   complete_return_captured:completeReturnRaw!==null,complete_return_identity:completeReturnRaw===null?null:U.identity(completeReturnRaw),
   actual_JS_heap_peak_measured:false,all1071_original_bytes_accumulated:false,automatic_retry_or_resume:false,
   complete_raw_tool_exception_count:rawExceptions.length,global_qualification:"HOLD"};
 }
 function releasePublished(p){
  for(const [label,envelope]of captureSlots){
   const value=Capture.unpack(envelope);
   if(value&&typeof value.complete_raw==="string"&&value.expected&&equal(identity(value.expected),identity(p))){
    need(equal(U.identity(value.complete_raw),{bytes:p.bytes,sha256:p.sha256})&&git(value.complete_raw)===p.blob_sha,"whole pending capture matches verified publication before release");
    const replacement={...value,complete_raw:null,complete_raw_immutable_reference:identity(p),complete_remote_readback_verified:true,complete_original_metadata_retained:true};
    const packed=Capture.pack(replacement);captureSlots.set(label,packed);put(manifest.namespace+":capture:"+label,packed);
   }
  }
 }

 async function execute(input,authorizationPin){
  need(!spent,"one explicit actual wrapper attempt; no retry or implicit resume");
  const pending=pendingFor(input);
  need(pending.missing_whole_receipts===0,"missing243 receipt suffix blocks execution before any guard, GO read or START");
  const expectedGrant=expectedAuthorization(input);
  need(authorizationPin&&/^[0-9a-f]{40}$/.test(authorizationPin.blob_sha)&&Number.isSafeInteger(authorizationPin.bytes)&&authorizationPin.bytes>0&&authorizationPin.bytes<=1048576&&/^[0-9a-f]{64}$/.test(authorizationPin.sha256),"complete independently published Root GO pin");
  spent=true;phase="ROOT_GO_READBACK";base=Base(U,git,toolset(),{get,set:put},manifest.namespace+":git");
  let start=null,actualInput=null,authorization=null,outerFailure=null,sourceClaimed=false;
  const onceRead=new Set(),originalEntries=new Map(E.plan.complete_originals.map(r=>[r.complete_original.ordinal,r]));
  const wholePins=new Map(E.plan.complete_originals.filter(r=>r.saved_whole_receipt).map(r=>[r.complete_original.ordinal,r.saved_whole_receipt]));
  for(const r of input.complete_added_saved_whole_receipts)wholePins.set(r.ordinal,r.whole_receipt);
  const allowedOrdinals=new Set(E.readSchedule.complete_operations.map(r=>r.file_ordinal));
  const indexPins=new Map(),bytePins=new Map(),priorPins=new Map(E.plan.complete_prior_finite32.complete_case_results.map(r=>[r.ordinal,r.result]));
  for(const r of originalEntries.values())if(allowedOrdinals.has(r.complete_original.ordinal)&&r.saved_part_indexes)
   for(let i=0;i<r.saved_part_indexes.length;i++)indexPins.set(r.complete_original.complete_parts[i].ordinal,r.saved_part_indexes[i]);
  const io={
   claim:async name=>{
    need(!stopped&&!base.audit().quarantined,"stopped IO cannot claim");
    need(authorization!==null&&!sourceClaimed&&name==="main3908-global1071:"+input.execution_id,"exact one original executor claim after complete GO");
    sourceClaimed=true;return base.claim(name);
   },
   capture,
   publish:async(label,raw,expected)=>{
    need(!stopped&&!base.audit().quarantined,"no further publication or probe after unknown IO or failed capture");
    need(authorization!==null&&sourceClaimed,"report publication only after source-bound authorization and original claim");
    need(typeof raw==="string"&&U.identity(raw).bytes<=16777216&&git(raw)===expected.blob_sha&&equal(U.identity(raw),{bytes:expected.bytes,sha256:expected.sha256}),"unchanged complete report identity and16MiB bound");
    if(start===null)need(label==="START","original durable START must be first publication");
    else if(actualInput===null)need(label==="complete-actual-input"||label==="complete-executor-failure","actual input follows complete START or complete failure");
    const returned=await base.publish(label,raw,expected);
    publicationPins.set(label,{label,...returned});
    if(label==="START"){
     need(start===null&&returned.existed_before===false&&returned.creation_status==="CREATED_AND_VERIFIED"&&returned.complete_remote_readback_verified===true,"new original START created and fully read back; old START never reused");
     const value=P.parse(raw,"complete original START").value;
     need(value.schema==="heptatorch.main3908.original48.complete-global-durable-START.v1"&&equal(value.complete_authorization,authorization)&&equal(value.complete_actual_bare_input_identity,U.identity(canon(input)))&&value.actual_original_reads_before_START===0,"complete original START binds exact GO/input and zero earlier reads");
     start=returned;phase="ORIGINAL_START_VERIFIED";
    }else if(label==="complete-actual-input"){
     const value=P.parse(raw,"complete original actual input").value;
     need(start!==null&&equal(value,{...input,execution_start:start})&&returned.complete_remote_readback_verified===true,"complete original actual input readback");
     actualInput=returned;phase="ORIGINAL_DATA_ADMITTED";
    }
    releasePublished(returned);return returned;
   },
   read:async(p,label)=>{
    need(!stopped&&!base.audit().quarantined,"no further original read after unknown IO or failed capture");
    need(start!==null&&actualInput!==null&&start.creation_status==="CREATED_AND_VERIFIED","no original or prior case-result read before both complete durable records");
    need(typeof label==="string"&&!onceRead.has(label),"one complete saved-data read per exact label");
    let target=null,kind=null,n=-1,m;
    if((m=/^whole-receipt\/([0-9]+)$/.exec(label))){kind="whole";n=Number(m[1]);need(allowedOrdinals.has(n),"inherited224 case originals forbidden");target=wholePins.get(n);}
    else if((m=/^part-index\/([0-9]+)$/.exec(label))){kind="index";n=Number(m[1]);target=indexPins.get(n);}
    else if((m=/^original-byte-part\/([0-9]+)$/.exec(label))){kind="bytes";n=Number(m[1]);target=bytePins.get(n);}
    else if((m=/^prior-finite32-complete-case\/([0-9]+)$/.exec(label))){kind="prior";n=Number(m[1]);target=priorPins.get(n);}
    need(target&&equal(identity(p),identity(target))&&p.bytes<=(kind==="bytes"?900000:kind==="prior"?16777216:1048576),"only exact saved original/part/prior-result pins and original caps");
    onceRead.add(label);const raw=await base.read(p,label);
    if(kind==="whole"){
     const value=P.parse(raw,"complete whole-file receipt for wrapper permit").value,entry=originalEntries.get(n);
     need(value.schema==="heptatorch.main3908.fixed1071.complete-file-byte-receipt.v1"&&value.ordinal===n&&Array.isArray(value.complete_parts)&&value.complete_parts.length===entry.complete_original.complete_parts.length,"same exact whole receipt before granting saved-byte pins");
     for(let i=0;i<value.complete_parts.length;i++){
      const got=value.complete_parts[i],fixed=entry.complete_original.complete_parts[i],pin=got.complete_canonical_base64_blob;
      need(got.ordinal===fixed.ordinal&&equal(got.raw_identity,fixed.raw_identity)&&pin&&pin.bytes===4*Math.ceil(fixed.raw_identity.bytes/3)&&pin.bytes<=900000,"same original raw part and canonical encoding bound");
      need(!bytePins.has(fixed.ordinal),"one declared original part mapping");bytePins.set(fixed.ordinal,pin);
     }
    }
    return raw;
   }
  };
  try{
   const goRaw=await base.read(authorizationPin,"complete-source-bound-root-GO");
   authorization=P.parse(goRaw,"complete source-bound Root authorization").value;
   need(canon(authorization)===canon(expectedGrant),"entire source/input/plan/wrapper authorization fields and JSON scalar kinds");
   capture("complete-source-bound-GO-readback",{complete_raw:goRaw,expected:identity(authorizationPin),complete_remote_readback_verified:true});
   phase="SINGLE_ORIGINAL_EXECUTOR";executorCalls++;
   completeReturn=await E.execute(input,authorization,io,E);
   completeReturnRaw=canon(completeReturn);
   capture("complete-original-executor-return-before-wrapper-storage",{complete_raw:completeReturnRaw,expected:{blob_sha:git(completeReturnRaw),...U.identity(completeReturnRaw)}});
   phase="EXECUTOR_RETURN_CAPTURED";
  }catch(original){
   rawExceptions.push({operation:"ROOT_WRAPPER",complete_original_thrown_value:original});
   outerFailure=err(original);stopped=true;phase="FAILED_WITH_COMPLETE_LOCAL_EVIDENCE";
  }
  outerTerminal={schema:"heptatorch.main3908.complete-global.durable-root-return.v1",
   status:outerFailure?"FAIL_COMPLETE_ROOT_WRAPPER_NO_AUTOMATIC_RETRY":"COMPLETE_ORIGINAL_EXECUTOR_RETURN_CAPTURED_SCOPE_UNCHANGED",
   complete_manifest:manifestPin,complete_authorization_pin:authorizationPin,complete_original_START:start,complete_actual_input:actualInput,
   complete_original_executor_return_raw:completeReturnRaw,complete_original_executor_return:completeReturn,
   complete_outer_failure:outerFailure,complete_IO_and_capture:snapshot(),complete_source_bootstrap:bootstrap,
   original_executor_actual_calls:executorCalls,all_original_case_statuses_unchanged:true,
   automatic_retry_or_resume:false,original_job_log_or_archive_read:false,old_compressed_stream_redecoded:false,
   native_Python_or_Torch_executed:false,actual_ELF_binary_bytes_received:false,private_Owner_memory_qualified:false,full14_qualified:false,global_qualification:"HOLD"};
  const envelope=Capture.pack(outerTerminal);
  local.set(manifest.namespace+":complete-outer-return",envelope);
  try{put(manifest.namespace+":complete-outer-return",envelope);}
  catch(secondary){
   outerTerminal.complete_outer_return_capture_failure=err(secondary);
   local.set(manifest.namespace+":complete-outer-return",Capture.pack(outerTerminal));
  }
  return outerTerminal;
 }

 async function persistCapturedOnly(){
  need(spent&&outerTerminal!==null&&completeReturnRaw!==null,"a complete original executor return was already captured; decoder will never be called here");
  need(base&&!base.audit().quarantined&&!stopped&&stateFailures.length===0,"any unknown mutation or capture failure requires separate Root read-only recovery");
  need(terminalStorage===null,"one terminal persistence attempt, never retry unknown writes");
  terminalStorage={status:"DISPATCHED_ONCE"};phase="PERSIST_CAPTURED_RETURN_ONLY";
  const envelope=local.get(manifest.namespace+":complete-outer-return"),raw=Capture.render(envelope),whole={blob_sha:git(raw),...U.identity(raw)},parts=[];
  need(whole.bytes<=16777216,"complete outer capture remains16MiB; no original/report cap raised");
  try{
   for(let offset=0,index=0;offset<raw.length;offset+=675000,index++){
    const piece=raw.slice(offset,offset+675000),expected={blob_sha:git(piece),...U.identity(piece)};
    need(!/[^\x00-\x7f]/.test(piece)&&expected.bytes<=675000,"lossless ASCII custody fragment within675000 bytes");
    const received=await base.publish("wrapper-terminal-part/"+index,piece,expected);
    parts.push({index,byte_offset:offset,character_offset:offset,...received});
   }
   need(parts.reduce((n,p)=>n+p.bytes,0)===whole.bytes,"complete terminal capture EOF");
   const indexValue={schema:"heptatorch.main3908.complete-global.durable-terminal-storage.v1",complete_manifest:manifestPin,whole,parts,all_parts_full_remote_readback_verified:true,
    whole_blob_created:false,original_executor_not_called_by_persistence:true,global_qualification:"HOLD"};
   const indexRaw=canon(indexValue),expected={blob_sha:git(indexRaw),...U.identity(indexRaw)};
   need(expected.bytes<=1048576,"complete terminal index at most1MiB");
   const received=await base.publish("wrapper-terminal-index",indexRaw,expected);
   terminalStorage={status:"PASS_COMPLETE_CAPTURED_ROOT_RETURN_STORAGE_ONLY",index:received,whole,parts,complete_final_IO:base.audit(),
    original_executor_actual_calls:executorCalls,original_executor_called_again:false,global_qualification:"HOLD"};
   put(manifest.namespace+":complete-terminal-storage",terminalStorage);phase="CAPTURED_RETURN_DURABLY_STORED";return terminalStorage;
  }catch(e){stopped=true;terminalStorage={status:"FAIL_COMPLETE_CAPTURED_TERMINAL_STORAGE",whole,complete_parts:parts,complete_error:err(e),complete_IO:base.audit(),
   automatic_retry:false,original_executor_called_again:false};local.set(manifest.namespace+":terminal-storage-failure",terminalStorage);throw e;}
 }
 return Object.freeze({sourceOnly,expectedAuthorization,execute,persistCapturedOnly,snapshot,
  completeCapturedReturn:()=>outerTerminal,completeRawToolExceptions:()=>rawExceptions.slice(),
  completeLocalFallback:()=>[...local].map(([key,complete_value])=>({key,complete_value}))});
}
