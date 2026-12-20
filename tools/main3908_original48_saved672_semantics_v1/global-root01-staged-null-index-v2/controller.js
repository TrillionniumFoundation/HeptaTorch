function createMain3908GlobalSegmentController(E,sourceProfile,sourcePin,stages,anchor,dependencies,tools,state){
"use strict";
const {U,P,UTF8,git}=E,SP=dependencies.createState(U,P,UTF8,git),C=dependencies.captureCodec,cap=dependencies.createCapture(C,U,{maximum_events:4096,maximum_unique_string_bytes:268435456,large_string_threshold:4096});
const local=new Map();let used=false,phase="SOURCE_ONLY",last=null,workingState=null,originalReturned=false,originalReturn,originalThrown=false,originalThrow;
function need(v,m){if(!v)throw Error("global segment controller: "+m);}
function exact(raw,p,label){return SP.exact(raw,p,label);}
function clone(v){return P.parse(SP.stringify(v),"fresh complete typed value").value;}
const id=p=>({blob_sha:p.blob_sha,bytes:p.bytes,sha256:p.sha256});
function bindSavedPartIndexes(entry,indexPins){
 if(entry.saved_part_indexes===null)return;
 need(Array.isArray(entry.saved_part_indexes)&&Array.isArray(entry.complete_original.complete_parts)&&entry.saved_part_indexes.length===entry.complete_original.complete_parts.length,"complete optional saved-part index roster");
 for(let i=0;i<entry.saved_part_indexes.length;i++){
  const part=entry.complete_original.complete_parts[i],p=entry.saved_part_indexes[i];
  need(Number.isSafeInteger(part.ordinal)&&part.ordinal>=0&&!indexPins.has(part.ordinal),"unique original stage part ordinal");
  need(p&&/^[0-9a-f]{40}$/.test(p.blob_sha)&&Number.isSafeInteger(p.bytes)&&p.bytes>=0&&p.bytes<=1048576&&/^[0-9a-f]{64}$/.test(p.sha256),"complete bounded original part-index identity");
  indexPins.set(part.ordinal,p);
 }
}
need(sourceProfile.schema==="heptatorch.main3908.global1071.segmented-recovery-source-profile.v1"&&sourceProfile.execution_enabled===false,"new explicit disabled recovery source");
need(sourceProfile.original_failure_publication==="4b90b7f6f4ad5497867945c72243896ef4fc1c76"&&sourceProfile.original_failed_return.blob_sha===anchor.state.old_failed_return.blob_sha,"exact old failed scope");
need(stages.status==="SOURCE_ONLY_ALL_STAGES_PENDING"&&stages.stages===301&&stages.remaining_logical_originals===798&&stages.complete_stages.length===301,"whole fixed segmented source plan");
need(state&&typeof state.get==="function"&&typeof state.set==="function","Root runtime guard and capture interface");
function noteOriginalFailure(kind,value){try{cap.record(kind,value);}catch(secondary){local.set("capture-secondary:"+local.size,{kind,complete_value:value,complete_secondary_thrown_value:secondary});}}
function saveLocal(key,value){local.set(key,value);try{const result=state.set(key,value);need(!(result&&typeof result.then==="function"),"state capture remains synchronous");return result;}catch(e){noteOriginalFailure("external-state-callback-failure",{key,complete_value:value,original_thrown_value:e});throw e;}}
const st={get(key){return local.has(key)?local.get(key):state.get(key);},set:saveLocal};
const safeTools={};
for(const name of ["mcp__codex_apps__github_fetch_blob","mcp__codex_apps__github_create_blob"]){
 need(typeof tools[name]==="function","only explicit immutable Git tool API");
 safeTools[name]=async args=>{let timer;try{return await Promise.race([tools[name](args),new Promise((_,reject)=>{timer=setTimeout(()=>reject(Error("45 second immutable Git outcome unknown; no automatic retry")),45000);})]);}catch(e){noteOriginalFailure("original-tool-throw",{operation:name,complete_request:args,original_thrown_value:e});throw e;}finally{clearTimeout(timer);}};
}
let io=null;
function descriptor(input){
 need(input&&input.schema==="heptatorch.main3908.global1071.segment-input.v1"&&Number.isSafeInteger(input.stage_index)&&input.stage_index>=0&&input.stage_index<301,"one exact source stage");
 need(typeof input.execution_id==="string"&&/^[a-z0-9][a-z0-9._-]{0,63}$/.test(input.execution_id),"bounded distinct stage execution identity");
 need(P.valueEqual(input.source_profile,id(sourcePin))&&input.original_failure_publication===sourceProfile.original_failure_publication,"entire immutable current source and original failure binding");
 const row=stages.complete_stages[input.stage_index];need(row.index===input.stage_index,"fixed stage descriptor order");
 need(input.stage_index===0?input.previous_terminal===null:input.previous_terminal&&/^[0-9a-f]{40}$/.test(input.previous_terminal.blob_sha)&&Number.isSafeInteger(input.previous_terminal.bytes)&&input.previous_terminal.bytes>0&&input.previous_terminal.bytes<=16777216&&/^[0-9a-f]{64}$/.test(input.previous_terminal.sha256),"one complete prior terminal or original49 boundary");
 need(typeof input.permit_new_scope_read_of_old_timeout819==="boolean"&&(!input.permit_new_scope_read_of_old_timeout819||row.requires_prior_timeout_reaccess),"explicit isolated old-timeout metadata authorization, never automatic");
 return row;
}
function expectedGO(input){
 const row=descriptor(input);
 need(input.source_publication&&/^[0-9a-f]{40}$/.test(input.source_publication),"actual source publication, never invented");
 return {schema:"heptatorch.main3908.global1071.segment-Root-GO.v1",status:"GO_ONE_FIXED_SEMANTIC_SEGMENT_ONLY",source_profile:id(sourcePin),source_publication:input.source_publication,complete_bare_input:SP.pin(SP.stringify(input)),complete_stage:row,complete_previous_terminal:input.previous_terminal,old_failure_publication:sourceProfile.original_failure_publication,old_failed_return:sourceProfile.original_failed_return,original_readers_unchanged:true,old_executor_restart_allowed:false,old_root01_status_remains:"FAIL_COMPLETE_GLOBAL_RESULT_STORAGE",old_uncheckpointed37_claimed_complete:false,prior224_case_payload_reads_allowed:false,prior32_math_or_wire_reexecution_allowed:false,original_log_archive_native_or_Torch_allowed:false,old_failed_output_publication_probe_allowed:false,permit_new_scope_read_of_old_timeout819:input.permit_new_scope_read_of_old_timeout819,automatic_retry_allowed:false,global_qualification:"HOLD"};
}
function pending(input){const row=descriptor(input);need(input.execute_actual_saved_original_bytes===false,"pending SOURCE does not enter actual");
 return{schema:"heptatorch.main3908.global1071.segment-pending.v1",status:"HOLD_EXPLICIT_NEW_ROOT_GO_AND_START",complete_stage:row,complete_source_profile:sourcePin,source_publication:input.source_publication,previous_terminal:input.previous_terminal,actual_original_reads:0,actual_STARTs:0,old_scope_restarted:false,global_qualification:"HOLD"};}
async function execute(input,goPin){
 need(!used,"one controller invocation; no automatic retry after return or throw");used=true;
 return await cap.run(async()=>{
  try{
   phase="AUTHORIZATION";const row=descriptor(input);io=dependencies.createIO(U,git,safeTools,st,"global-segment:"+sourcePin.blob_sha+":"+input.execution_id+":"+input.stage_index);need(input.execute_actual_saved_original_bytes===true,"explicit new stage execution flag");
   const expected=expectedGO(input),rawGO=await io.read(goPin,"new-segment-Root-GO"),go=P.parse(rawGO,"new complete Root GO").value;
   need(SP.stringify(go)===SP.stringify(expected),"entire exact Root authorization");
   need(!row.requires_prior_timeout_reaccess||go.permit_new_scope_read_of_old_timeout819===true,"old819 timeout metadata requires a separate explicit new scope decision");
   const guard="main3908-global1071:segment-"+input.execution_id+"-"+input.stage_index;
   need(await io.claim(guard)===null,"single new explicit guard, old guard never cleared");
   const start={schema:"heptatorch.main3908.global1071.segment-START.v1",status:"STARTED",execution_id:input.execution_id,stage_index:input.stage_index,complete_Root_GO:goPin,complete_source_profile:sourcePin,complete_stage:row,complete_previous_terminal:input.previous_terminal,complete_bare_input:expected.complete_bare_input,old_scope_restarted:false,global_qualification:"HOLD"};
   const startRaw=SP.stringify(start);cap.required("complete-new-START-before-publication",{raw:startRaw,expected:SP.pin(startRaw)});phase="START";
   const startPin=await io.publish("segment-"+input.execution_id+"-"+input.stage_index+"-START",startRaw,SP.pin(startRaw));
   need(startPin.complete_remote_readback_verified===true&&startPin.existed_before===false&&startPin.creation_status==="CREATED_AND_VERIFIED","new whole-readback START, preexisting is refusal");
   phase="COMPLETE_INPUT_BEFORE_ORIGINAL_DATA";const actualInputRaw=SP.stringify(input);cap.required("complete-stage-input-before-publication",{complete_raw:actualInputRaw,expected:expected.complete_bare_input});
   const actualInputPin=await io.publish("segment-"+input.execution_id+"-"+input.stage_index+"-input",actualInputRaw,expected.complete_bare_input);need(actualInputPin.complete_remote_readback_verified===true,"whole actual stage input before saved original reads");
   phase="RESTORE_EXACT_PREVIOUS_STATE";
   let S,previousManifest=null,previous=null;
   if(input.stage_index===0)S=clone(anchor.state);
   else{
    const previousRaw=await io.read(input.previous_terminal,"previous-complete-segment-terminal");previous=P.parse(previousRaw,"complete previous terminal").value;
    need(previous.schema==="heptatorch.main3908.global1071.segment-completion.v1"&&previous.status==="PASS_COMPLETE_SEMANTIC_SEGMENT_ONLY"&&previous.stage_index===input.stage_index-1&&previous.next_stage_index===input.stage_index,"immediate complete predecessor, no skipped stage");
    need(P.valueEqual(previous.complete_source_profile,sourcePin)&&previous.old_failed_return.blob_sha===sourceProfile.original_failed_return.blob_sha&&previous.global_qualification==="HOLD","same full recovery source and failed original context");
    need(previous.complete_checkpoint_meta.stage_index===previous.stage_index&&P.valueEqual(previous.complete_checkpoint_meta.START,previous.START)&&P.valueEqual(previous.complete_checkpoint_meta.complete_actual_input,previous.complete_actual_input)&&previous.complete_actual_input?.complete_remote_readback_verified===true&&P.valueEqual(previous.complete_checkpoint_meta.complete_source_profile,sourcePin),"checkpoint bound to complete predecessor START/source");
    const restored=await SP.restore(previous.complete_state_storage,io,previous.complete_checkpoint_meta);S=restored.state;previousManifest=restored.manifest;
   }
   workingState=S;
   need(S.phase===row.phase&&S.readAt===row.first_original_read&&S.readReceipts.length===row.first_original_read,"exact resumed phase and entire logical read prefix");
   if(row.profile!==null)need(S.profile===row.profile,"same exact profile");
   if(row.side!==null)need(S.side===row.side,"same exact cold side");
   if(row.cursor!==null)need(S.cursor===row.cursor,"same exact process cursor");
   if(row.case_index!==null)need((S.group?.next_index||0)===row.case_index,"one next exact original case");
   const committed=S.readReceipts.map(r=>r.ordinal),fresh=[],bridge=[],permit={execute_actual_saved_original_bytes:true,complete_durable_START:startPin,complete_durable_START_readback_verified:true,previous_terminal:input.previous_terminal};
   const allowedOrdinals=new Set(row.complete_original_operations.map(x=>x.file_ordinal).concat(row.explicit_bridge_rereads.map(x=>x.ordinal))),entries=new Map(anchor.plan.complete_originals.map(x=>[x.complete_original.ordinal,x])),wholePins=new Map(),indexPins=new Map(),bytePins=new Map(),priorPins=new Map(),onceRead=new Set();
   for(const n of allowedOrdinals){const entry=entries.get(n);need(entry&&entry.saved_whole_receipt,"declared exact original whole receipt");wholePins.set(n,entry.saved_whole_receipt);bindSavedPartIndexes(entry,indexPins);}
   if(row.phase==="case"&&row.profile==="f32step16"){const c=anchor.plan.complete_cases.find(x=>x.side===row.side&&x.profile===row.profile&&x.case_index===row.case_index),p=anchor.plan.complete_prior_finite32.complete_case_results.find(x=>x.ordinal===c?.ordinal);need(p,"one precise original prior32 saved result");priorPins.set(p.ordinal,p.result);}
   let dataIOStopped=false;
   const guardedIO={async read(p,label){
    need(!dataIOStopped&&!io.audit().quarantined,"no further original read after failed or unknown IO");
    need(!["e7829f349ff1aa1c4ed24377e9afcbc27620d285","8f32be46bbfcb6ad42a15363959bf8fd1193297b"].includes(p.blob_sha),"old failed output mutation/probe never retried");
    if(p.blob_sha==="1fad490edb97c22e8ef2a64b1567a27fa24910b1")need(row.requires_prior_timeout_reaccess&&go.permit_new_scope_read_of_old_timeout819,"only separately authorized new metadata read");
    need(typeof label==="string"&&!onceRead.has(label),"one complete saved-data read per exact stage label");let target=null,kind=null,n=-1,m;
    if((m=/^whole-receipt\/([0-9]+)$/.exec(label))){kind="whole";n=Number(m[1]);target=wholePins.get(n);}
    else if((m=/^part-index\/([0-9]+)$/.exec(label))){kind="index";n=Number(m[1]);target=indexPins.get(n);}
    else if((m=/^original-byte-part\/([0-9]+)$/.exec(label))){kind="bytes";n=Number(m[1]);target=bytePins.get(n);}
    else if((m=/^prior-finite32-complete-case\/([0-9]+)$/.exec(label))){kind="prior";n=Number(m[1]);target=priorPins.get(n);}
    need(target&&P.valueEqual(id(p),id(target))&&p.bytes<=(kind==="bytes"?900000:kind==="prior"?16777216:1048576),"only declared saved whole/index/byte/prior pins with all original caps");
    onceRead.add(label);try{
     const raw=await io.read(p,label);
     if(kind==="whole"){const value=P.parse(raw,"complete whole receipt before granting stage byte pins").value,entry=entries.get(n);
      need(value.schema==="heptatorch.main3908.fixed1071.complete-file-byte-receipt.v1"&&value.ordinal===n&&Array.isArray(value.complete_parts)&&value.complete_parts.length===entry.complete_original.complete_parts.length,"same complete whole receipt before byte admission");
      for(let i=0;i<value.complete_parts.length;i++){const got=value.complete_parts[i],fixed=entry.complete_original.complete_parts[i],pin=got.complete_canonical_base64_blob;
       need(got.ordinal===fixed.ordinal&&P.valueEqual(got.raw_identity,fixed.raw_identity)&&pin&&pin.bytes===4*Math.ceil(fixed.raw_identity.bytes/3)&&pin.bytes<=900000,"same original part and canonical encoding bound");
       need(!bytePins.has(fixed.ordinal),"one exact original part mapping");bytePins.set(fixed.ordinal,pin);}
     }return raw;
    }catch(e){dataIOStopped=true;throw e;}
   }};

   const original=E.createFiles(U,r=>P.parse(r,"whole saved original metadata"),E.decodeBase64,git,E.SHA,anchor.plan,guardedIO,permit);
   const opened={
    async readOriginal(n,onRange=null){need(row.complete_original_operations[fresh.length]?.file_ordinal===n&&!committed.includes(n),"only next exact fresh logical original, no completed prefix payload");const v=await original.readOriginal(n,onRange);fresh.push(n);return v;},
    async readBridgeOriginal(n){need(input.stage_index===0&&row.explicit_bridge_rereads[bridge.length]?.ordinal===n&&[1001,935].includes(n),"only two explicitly declared original bridge rereads");const v=await original.readOriginal(n);bridge.push(n);return v;},
    read_roster:()=>original.read_roster(),
    restored_ordinals:()=>S.readReceipts.map(r=>r.ordinal)
   };
   phase="ONE_UNCHANGED_SEMANTIC_STAGE";
   const scopedIO={read:guardedIO.read,publish:(label,raw,pin)=>{need(!dataIOStopped&&!io.audit().quarantined&&phase==="ONE_UNCHANGED_SEMANTIC_STAGE","original reports only within this live authorized stage");return io.publish(label,raw,pin);},capture:io.capture};
   const result=await dependencies.advance({...E,plan:anchor.plan},scopedIO,opened,permit,S);cap.required("complete-original-stage-return",result);
   need(result.complete_state===S&&S.readAt===row.next_original_read&&P.valueEqual(fresh,row.complete_original_operations.map(x=>x.file_ordinal))&&P.valueEqual(bridge,row.explicit_bridge_rereads.map(x=>x.ordinal)),"entire declared stage, all original reads accounted");
   const next=stages.complete_stages[input.stage_index+1];
   need(next?S.phase===next.phase&&S.readAt===next.first_original_read:S.phase==="done"&&S.readAt===847,"exact next phase, no skipped remaining validation");
   phase="DURABLE_COMPLETE_PORTABLE_STATE";
   const meta={stage_index:input.stage_index,START:startPin,complete_actual_input:actualInputPin,complete_source_profile:sourcePin,complete_Root_GO:goPin,complete_previous_terminal:input.previous_terminal,complete_bare_input:expected.complete_bare_input,old_failed_return:sourceProfile.original_failed_return};
   const saved=await SP.save(S,meta,io,previousManifest);
   const terminal={schema:"heptatorch.main3908.global1071.segment-completion.v1",status:"PASS_COMPLETE_SEMANTIC_SEGMENT_ONLY",stage_index:input.stage_index,next_stage_index:next?input.stage_index+1:null,phase_completed:row.phase,next_phase:S.phase,START:startPin,complete_actual_input:actualInputPin,complete_source_profile:sourcePin,complete_Root_GO:goPin,complete_previous_terminal:input.previous_terminal,complete_checkpoint_meta:meta,complete_state_storage:saved.complete_storage_pin,complete_new_publications:result.complete_new_publications,complete_original_read_roster:original.read_roster(),complete_fresh_original_ordinals:fresh,complete_bridge_rereads:bridge,logical_complete_originals:S.readReceipts.length,borrowed_native_context_originals:49,logical_new_originals:S.readReceipts.length-49,old_uncheckpointed37_not_claimed_semantic:true,old_failed_return:sourceProfile.original_failed_return,old_scope_status:"FAIL_COMPLETE_GLOBAL_RESULT_STORAGE",old_executor_restarted:false,complete_scoped_result:S.final_result_pin,native_Python_or_Torch_executed:false,global_qualification:"HOLD"};
   const terminalRaw=SP.stringify(terminal);need(U.identity(terminalRaw).bytes<=16777216,"whole original report bound");cap.required("complete-stage-terminal-before-publication",{complete_raw:terminalRaw,expected:SP.pin(terminalRaw)});phase="COMPLETE_TERMINAL_READBACK";
   const terminalPin=await io.publish("segment-"+input.stage_index+"-complete-terminal",terminalRaw,SP.pin(terminalRaw));need(terminalPin.complete_remote_readback_verified===true,"whole terminal before another stage");
   last={terminal,terminalPin,complete_state_storage:saved.complete_storage_pin};phase="DONE";workingState=null;originalReturned=true;originalReturn={schema:"heptatorch.main3908.global1071.segment-return.v1",status:terminal.status,complete_terminal:terminalPin,complete_terminal_body:terminal,complete_IO:io?io.audit():null,next_stage_requires_new_Root_GO:true,global_qualification:"HOLD"};return originalReturn;
  }catch(e){originalThrown=true;originalThrow=e;noteOriginalFailure("complete-original-segment-throw",{phase,original_thrown_value:e,complete_uncommitted_state:workingState,complete_IO:io?io.audit():null,complete_local_state:[...local.entries()],old_scope_restarted:false,automatic_retry_allowed:false});throw e;}
 },snapshot=>{saveLocal("global-segment:complete-last-capture",snapshot);});
}
return Object.freeze({pending,expectedGO,execute,snapshot:()=>({phase,used,last_complete_terminal:last,complete_uncommitted_state:workingState,complete_capture:cap.snapshot(),complete_IO:io?io.audit():null,complete_local_state:[...local.entries()],original_return_present:originalReturned,original_throw_present:originalThrown,global_qualification:"HOLD"}),originalThrown:()=>({present:originalThrown,value:originalThrow}),originalReturned:()=>({present:originalReturned,value:originalReturn})});
}