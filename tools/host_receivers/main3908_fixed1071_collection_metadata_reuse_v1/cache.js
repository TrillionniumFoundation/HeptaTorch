function createFixed1071SavedMetadataReuse(U,T,G,C,J,fixed){
"use strict";
const REPO="TrillionniumFoundation/HeptaTorch",MAX=16777216,MAX_RECORDS=4096,MAX_CACHE_BYTES=67108864;
const AUTH="ROOT_REVIEWED_FIXED1071_REUSE_DURABLE_METADATA_V1",DENIED="c9524ed3a622ea546ef6f0f1388fa8bdac17e171";
const bare=p=>({blob_sha:p.blob_sha,bytes:p.bytes,sha256:p.sha256});
const same=(a,b)=>!!a&&!!b&&a.blob_sha===b.blob_sha&&a.bytes===b.bytes&&a.sha256===b.sha256;
const eq=(a,b)=>C.render(C.pack(a))===C.render(C.pack(b));
function need(v,s){if(!v)throw Error("fixed1071 saved metadata reuse: "+s);}
function pin(p){need(p&&/^[0-9a-f]{40}$/.test(p.blob_sha)&&Number.isSafeInteger(p.bytes)&&p.bytes>=0&&p.bytes<=MAX&&/^[0-9a-f]{64}$/.test(p.sha256),"complete bounded metadata pin");return bare(p);}
function capturePin(p){need(p&&/^[0-9a-f]{40}$/.test(p.blob_sha)&&Number.isSafeInteger(p.bytes)&&p.bytes>0&&p.bytes<=268435456&&/^[0-9a-f]{64}$/.test(p.sha256),"original bounded journal capture identity, never an original metadata GET");return bare(p);}
function identity(raw){return{blob_sha:G.gitBlob(T.encode(raw)),...U.identity(raw)};}
function verifyCapture(raw,p){need(typeof raw==="string"&&same(identity(raw),capturePin(p)),"whole original journal capture bytes SHA Git");return raw;}
function verify(raw,p){need(typeof raw==="string"&&same(identity(raw),pin(p)),"entire original metadata UTF8 bytes SHA Git");return raw;}
function parse(raw){const r=J(raw);need(r.stats.complete_parse&&r.stats.duplicate_keys_rejected&&r.stats.all_unsafe_numeric_lexemes_preserved,"complete lossless JSON");return r.value;}
function own(o,k){return o!==null&&typeof o==="object"&&Object.hasOwn(o,k);}
function restoreCapture(raw){
 const snapshot=C.parse(raw);
 need(snapshot&&snapshot.schema==="heptatorch.public.tensor3908.independent-batch-local-capture.v1"&&snapshot.remote_persistence_performed===false,"original Error-aware snapshot after exactly one outer parse");
 need(Array.isArray(snapshot.complete_events)&&snapshot.complete_events.length===1&&snapshot.original_fallback_ordinals.length===0&&snapshot.complete_secondary_errors.length===0,"one complete original event and no lost capture");
 const event=snapshot.complete_events[0],p=event.complete_value,vault=snapshot.complete_string_vault;
 need(event.ordinal===0&&event.capture_failed===false&&event.complete_capture_error===null&&p?.schema==="heptatorch.public.tensor3908.independent-batch-captured-value.v1","complete original portable event");
 need(Array.isArray(vault)&&Array.isArray(p.complete_string_references)&&Array.isArray(p.complete_numeric_bit_paths)&&Array.isArray(p.complete_reference_paths)&&Array.isArray(p.complete_Error_objects),"all original portable restoration tables");
 for(let i=0;i<vault.length;i++){const v=vault[i];need(v.index===i&&typeof v.complete_text==="string"&&eq(U.identity(v.complete_text),v.identity),"complete exact original string vault "+i);}
 let value=C.unpack(p.complete_value);
 const written=new Set();
 function locate(path){let x=value;for(const k of path){need(own(x,k),"existing captured reference path");x=x[k];}return x;}
 function assign(path,v,kind){
  need(Array.isArray(path)&&path.every(k=>typeof k==="string"||Number.isSafeInteger(k)&&k>=0),"typed original captured path");
  const key=JSON.stringify(path);need(!written.has(key),"one restoration per original placeholder");written.add(key);
  if(path.length===0){need(value===null,"whole original null placeholder");value=v;return;}
  const parent=locate(path.slice(0,-1)),last=path[path.length-1];need(own(parent,last)&&parent[last]===null,"exact existing null placeholder "+kind);
  Object.defineProperty(parent,last,{value:v,writable:true,enumerable:true,configurable:true});
 }
 for(const r of p.complete_string_references){need(Number.isSafeInteger(r.vault_index)&&r.vault_index>=0&&r.vault_index<vault.length,"bounded complete string vault reference");assign(r.path,vault[r.vault_index].complete_text,"string");}
 for(const r of p.complete_numeric_bit_paths){need(typeof r.binary64_bits==="string"&&/^[0-9a-f]{16}$/.test(r.binary64_bits),"complete binary64 captured word");const a=new Uint8Array(8);for(let i=0;i<8;i++)a[i]=parseInt(r.binary64_bits.slice(2*i,2*i+2),16);assign(r.path,new DataView(a.buffer).getFloat64(0,false),"number");}
 for(const r of p.complete_reference_paths)assign(r.path,locate(r.target),"reference");
 return{kind:event.kind,value,complete_original_Error_descriptions:p.complete_Error_objects,complete_original_intrinsic_stack_reads:snapshot.complete_Root_intrinsic_stack_reads};
}
need(fixed&&fixed.schema==="heptatorch.Root.fixed1071.saved-metadata-cache-input.v1","exact fixed cache input");
const roster=parse(verify(fixed.complete_root03_roster_raw,fixed.complete_root03_roster)),assessment=parse(verify(fixed.complete_root03_assessment_raw,fixed.complete_root03_assessment));
const original=parse(verify(fixed.complete_original_profile_raw,fixed.complete_original_profile));
need(roster.all_original_journal_parts_whole_readback_verified===true&&roster.complete_files.length===183&&roster.complete_durable_batch_receipts.length===85,"all fixed Root03 durable files and batches");
need(assessment.status==="ORIGINAL_COLLECTION_FAILED_COMPLETE_FAILURE_CAPTURE_DURABLE"&&assessment.original_metadata_tool_calls===644&&assessment.original_part_indices_successfully_checked===530&&assessment.original_whole_receipts_successfully_checked===0&&assessment.actual_original_Join_calls===0,"original Root03 failure counters unchanged");
need(assessment.original_failure_reclassified===false&&assessment.complete_error_response_replaced===false&&assessment.specific_original_error_cause==="NOT_PROVIDED_BY_CONNECTOR","original UNKNOWN cause and response preserved");
need(original.schema==="heptatorch.main3908.fixed1071.collection-convergence-profile.v1"&&original.complete_terminal_pins.length===16&&original.expected.original_files===1071&&original.expected.recovery_proof_files===15&&original.expected.total_parts===1333,"unchanged fixed complete collection profile");
const files=new Map(),cache=new Map(),required=new Map(),denied=new Set([DENIED]),receipts=roster.complete_durable_batch_receipts;
for(const r of roster.complete_files){const q=pin(r);const before=files.get(q.blob_sha);need(!before||same(before,q),"one complete identity per saved journal blob");files.set(q.blob_sha,q);}
for(let i=0;i<receipts.length;i++){const r=receipts[i];need(r.ordinal===i&&same(files.get(r.complete_manifest.blob_sha),r.complete_manifest)&&eq(r.complete_previous_manifest,i===0?null:receipts[i-1].complete_manifest),"full85 manifest identity chain "+i);need(r.kind===(i===0?"authorization":i===84?"final-outcome":"metadata"),"original complete batch kind "+i);}
let imported=false,prefetched=false,sealed=false,uniqueBytes=0,successfulEvents=0,excludedEvents=0,diagnosticEvents=0,nextEvent=0;
const importRows=[],excluded=[],validationRows=[],requirementsRows=[],freshOrigins=[],supplementalRows=[],supplementalFailures=[],supplementalScopes=new Set();let supplementalEntered=false;
function add(p,raw,origin){
 const q=pin(p);need(!denied.has(q.blob_sha),"no payload/log/unresolved receipt in metadata cache");verify(raw,q);
 const old=cache.get(q.blob_sha);
 if(old){need(same(old.pin,q)&&old.raw===raw,"repeated cached metadata whole bytes and identity identical");old.complete_origins.push(origin);return old;}
 need(cache.size<MAX_RECORDS&&uniqueBytes+q.bytes<=MAX_CACHE_BYTES,"independent bounded metadata cache without lifting original limits");
 const row={pin:q,raw,complete_origins:[origin]};cache.set(q.blob_sha,row);uniqueBytes+=q.bytes;return row;
}
function resultBody(event){
 need(event.returned===true&&event.thrown===false&&event.whole_identity_verified===true&&event.validation_throw_present!==true,"original successful complete event");
 need(event.complete_request?.repository_full_name===REPO&&event.complete_request.blob_sha===event.pin.blob_sha,"entire original exact SDK request");
 const response=event.complete_original_return;need(response&&response.isError!==true&&typeof response.structuredContent?.content==="string","original successful SDK body at unchanged field");
 return verify(response.structuredContent.content,event.pin);
}
async function importJournal(authorization,readSaved,checkpoint){
 need(authorization===AUTH&&!imported&&typeof readSaved==="function"&&typeof checkpoint==="function","one explicitly authorized saved-journal import");imported=true;
 let nextRange=0;
 for(let i=0;i<receipts.length;i++){
  const expected=receipts[i],manifestRaw=verify(await readSaved(pin(expected.complete_manifest),"Root03/manifest/"+i),expected.complete_manifest),m=parse(manifestRaw);
  need(m.schema==="heptatorch.Root.fixed1071.durable-metadata-batch.v1"&&m.execution_id===assessment.scope.execution_id&&m.ordinal===i&&m.kind===expected.kind,"original manifest scope and ordinal");
  need(same(m.complete_GO,assessment.scope.complete_GO)&&same(m.complete_START,assessment.scope.complete_START)&&m.source_publication===assessment.scope.source_publication&&m.batch_source_publication===assessment.scope.batch_source_publication,"original manifest complete authorization identities");
  need(eq(m.complete_previous_manifest,expected.complete_previous_manifest)&&same(m.complete_capture,expected.complete_capture)&&eq(m.metadata_range,expected.metadata_range),"original full chain capture and metadata interval");
  need(m.all_capture_parts_whole_readback_verified===true&&m.original_metadata_complete_tool_responses_preserved===true&&m.journal_successful_readbacks_claimed_as_full_original_tool_envelopes===false&&m.actual_payload_or_log_reads===0&&m.actual_decoders===0&&m.numerical_or_native_qualification===false,"original capture custody and scope");
  capturePin(m.complete_capture);need(Array.isArray(m.complete_parts)&&m.complete_parts.length>0,"all complete capture pieces");
  let at=0,raw="";const partPins=[];
  for(let j=0;j<m.complete_parts.length;j++){const r=m.complete_parts[j],q=pin(r.complete_piece);need(r.ordinal===j&&r.start===at&&r.end_exclusive===at+q.bytes&&q.bytes<=600000&&same(files.get(q.blob_sha),q),"all contiguous original600k durable pieces");const piece=verify(await readSaved(q,"Root03/capture/"+i+"/"+j),q);need(piece.length===q.bytes&&/^[\x00-\x7f]*$/.test(piece),"original complete ASCII capture piece");raw+=piece;at=r.end_exclusive;partPins.push(q);}
  need(at===m.complete_capture.bytes,"whole original capture EOF");verifyCapture(raw,m.complete_capture);
  const restored=restoreCapture(raw),packet=restored.value;
  need(restored.kind==="Root.fixed1071."+m.kind&&eq(packet.scope,assessment.scope),"full original packet and unchanged execution scope");
  if(m.kind==="metadata"){
   need(packet.schema==="heptatorch.Root.fixed1071.complete-original-metadata-batch.v1"&&Array.isArray(packet.complete_original_events),"original complete metadata event packet");
   const range=m.metadata_range,events=packet.complete_original_events;need(range.first===nextRange&&range.last===range.first+events.length-1&&range.count===events.length&&events.length>0&&events.length<=8,"all644 original contiguous event positions");
   need(range.declared_metadata_bytes===events.reduce((s,e)=>s+pin(e.pin).bytes,0),"whole declared batch metadata population");
   for(const e of events){need(e.ordinal===nextEvent++&&typeof e.role==="string","original event order and role");
    if(e.returned===true&&e.thrown===false&&e.whole_identity_verified===true&&e.validation_throw_present!==true&&e.complete_original_return?.isError!==true){
     const body=resultBody(e);add(e.pin,body,{kind:"BORROWED_ROOT03_VERIFIED_SDK_RESPONSE",complete_original_publication:fixed.original_Root03_publication,complete_manifest:pin(expected.complete_manifest),complete_capture:capturePin(m.complete_capture),original_batch_ordinal:i,original_tool_event_ordinal:e.ordinal,original_role:e.role,original_request:e.complete_request,original_tool_return_relabelled_as_fresh:false});successfulEvents++;
    }else{need(e.ordinal===643&&e.role==="part-index/530"&&same(e.pin,assessment.complete_original_failing_tool_event.pin)&&eq(e,assessment.complete_original_failing_tool_event),"only exact complete saved Root03 failure excluded");excluded.push({complete_manifest:pin(expected.complete_manifest),complete_capture:capturePin(m.complete_capture),complete_original_event:e});excludedEvents++;}
   }
   nextRange+=events.length;
  }else if(m.kind==="authorization"){need(packet.schema==="heptatorch.Root.fixed1071.durable-authorization-originals.v1"&&packet.complete_original_prepared_source.original_Plan_admit_calls===0&&packet.complete_original_prepared_source.original_CollectionJoin_calls===0,"original authorization precedes original validation");}
  else{need(packet.schema==="heptatorch.Root.fixed1071.complete-original-outcome-with-durable-batches.v1"&&packet.metadata_tool_calls===644&&packet.actual_original_calls===1&&packet.complete_original_return.present===false&&packet.complete_original_throw.present===true,"entire original failed invocation outcome");need(eq(packet.complete_wrapper_snapshot.terminal,assessment.complete_original_collection_terminal)&&packet.old_Root01_status==="UNKNOWN"&&packet.old_Root02_status==="FAIL_OR_UNKNOWN_READONLY_COLLECTION_STOPPED"&&packet.old_Root02_capture_reconstructed===false,"original collection failure and older histories retained");}
  const row={ordinal:i,complete_manifest:pin(expected.complete_manifest),complete_capture:capturePin(m.complete_capture),complete_parts:partPins,restoration_complete:true,original_tool_responses_not_claimed_as_current_calls:true};importRows.push(row);
  const ack=await checkpoint(row);need(ack&&ack.status==="ACK_VERIFIED_ORIGINAL_DURABLE_BATCH"&&same(ack.complete_manifest,row.complete_manifest),"verify existing durable batch before continuing import");
 }
 need(nextEvent===644&&successfulEvents===643&&excludedEvents===1&&importRows.length===85,"entire original Root03 event census");
 const dp=fixed.complete_separate_diagnostic,dr=verify(await readSaved(pin(dp),"separate-original-diagnostic"),dp),d=parse(dr);
 need(d.schema==="heptatorch.Root.fixed1071.single-readonly-metadata-diagnostic.v1"&&d.status==="EXACT_FIXED_METADATA_AVAILABLE_IN_NEW_DIAGNOSTIC"&&d.diagnostic_reads===1&&d.complete_body_verified===true&&d.original_Root03_status==="FAIL_OR_UNKNOWN_READONLY_COLLECTION_STOPPED"&&d.original_Root03_cause_inferred===false&&d.original_receiver_repeated===false&&d.old_original_error_replaced===false,"separate successful diagnostic does not replace original failure");
 need(same(d.expected,assessment.complete_original_failing_tool_event.pin)&&same(d.complete_actual_identity,d.expected)&&d.complete_request.repository_full_name===REPO&&d.complete_request.blob_sha===d.expected.blob_sha,"separate original diagnostic full request identity");
 const response=d.complete_original_response;need(response?.isError!==true&&typeof response?.structuredContent?.content==="string","whole separate original diagnostic SDK response");
 add(d.expected,response.structuredContent.content,{kind:"BORROWED_SEPARATE_SAVED_DIAGNOSTIC",complete_original_publication:fixed.original_Root03_publication,complete_diagnostic:pin(dp),original_failure_reclassified:false,original_tool_return_relabelled_as_fresh:false});diagnosticEvents++;
 return importSummary();
}
async function importSupplemental(authorization,descriptors,readSaved,checkpoint,binding){
 need(authorization===AUTH&&imported&&successfulEvents===643&&excludedEvents===1&&diagnosticEvents===1&&!prefetched&&!sealed&&!supplementalEntered,"one explicit additional saved-journal import after Root03");supplementalEntered=true;
 need(Array.isArray(descriptors)&&descriptors.length<=16&&typeof readSaved==="function"&&typeof checkpoint==="function"&&binding,"bounded exact future saved metadata ledgers");
 for(let n=0;n<descriptors.length;n++){
  const descriptor=descriptors[n];need(descriptor&&/^[0-9a-f]{40}$/.test(descriptor.original_publication)&&descriptor.original_publication!==fixed.original_Root03_publication,"separate published prior reuse scope, not Root03 replay");
  const ledgerPin=pin(descriptor.complete_ledger),ledger=parse(verify(await readSaved(ledgerPin,"prior-reuse/"+n+"/ledger"),ledgerPin));
  need(ledger.schema==="heptatorch.Root.fixed1071.published-reuse-journal-ledger.v1"&&ledger.original_publication===descriptor.original_publication&&ledger.old_invocation_restarted===false&&ledger.original_outcome_preserved===true,"published explicit prior scope history");
  const scope=ledger.complete_original_scope;
  need(scope?.schema==="heptatorch.Root.fixed1071.durable-metadata-reuse-invocation.v1"&&/^fixed1071-reused-metadata-[a-z0-9-]+$/.test(scope.execution_id)&&typeof binding.current_execution_id==="string"&&scope.execution_id!==binding.current_execution_id&&!supplementalScopes.has(scope.execution_id)&&scope.authorization===AUTH,"unique earlier reuse execution, never the current scope");
  need(scope.source_publication==="2c5d49c28c0bcc4c9dec1bcd26bbb8fb0a801617"&&scope.original_Root03_publication===fixed.original_Root03_publication&&scope.original_Root03_status==="FAIL_OR_UNKNOWN_READONLY_COLLECTION_STOPPED"&&scope.old_Root03_restarted===false,"same unchanged original collection and immutable Root03 failure");
  for(const key of ["complete_program","complete_cache_program","complete_saved_cache_input"])need(same(scope[key],binding[key]),"exact previously reviewed reuse implementation "+key);
  need(same(scope.complete_profile,fixed.complete_original_profile)&&ledger.original_outcome!==null&&typeof ledger.original_outcome==="string"&&Array.isArray(ledger.complete_batches)&&ledger.complete_batches.length>0&&ledger.complete_batches.length<=4096,"entire explicit saved batch prefix and recorded outcome");
  const published=new Map();need(Array.isArray(ledger.complete_published_files)&&ledger.complete_published_files.length<=16384,"complete bounded saved journal file list");
  for(const row of ledger.complete_published_files){const q=pin(row),old=published.get(q.blob_sha);need(!old||same(old,q),"each prior journal object has one whole identity");published.set(q.blob_sha,q);}
  let previous=null,logical=0,freshOrdinal=0,successes=0,failures=0,borrowed=0;const importedBatches=[];
  for(let i=0;i<ledger.complete_batches.length;i++){
   const row=ledger.complete_batches[i],mp=pin(row.complete_manifest);
   need(row.ordinal===i&&same(published.get(mp.blob_sha),mp)&&eq(row.complete_previous_manifest,previous),"entire prior durable chain prefix");
   const m=parse(verify(await readSaved(mp,"prior-reuse/"+n+"/manifest/"+i),mp));
   need(m.schema==="heptatorch.Root.fixed1071.durable-metadata-reuse-batch.v1"&&m.execution_id===scope.execution_id&&m.ordinal===i&&m.kind===row.kind&&eq(m.complete_previous_manifest,previous)&&same(m.complete_capture,row.complete_capture)&&eq(m.logical_delivery_range,row.logical_delivery_range),"entire prior reuse manifest and range");
   need(same(m.complete_GO,scope.complete_GO)&&same(m.complete_START,scope.complete_START)&&m.source_publication===scope.source_publication&&m.batch_source_publication===scope.batch_source_publication,"original prior scope exact authorization tuple");
   need(m.all_capture_parts_whole_readback_verified===true&&m.fresh_metadata_complete_tool_responses_preserved===true&&m.borrowed_original_responses_preserved_by_exact_prior_capture===true&&m.borrowed_responses_claimed_as_fresh===false&&m.old_Root03_status==="FAIL_OR_UNKNOWN_READONLY_COLLECTION_STOPPED"&&m.actual_payload_or_log_reads===0&&m.actual_decoders===0&&m.numerical_or_native_qualification===false,"all original response and scope boundaries");
   const cp=capturePin(m.complete_capture);need(Array.isArray(m.complete_parts)&&m.complete_parts.length>0,"complete prior capture pieces");let at=0,raw="";const pieces=[];
   for(let j=0;j<m.complete_parts.length;j++){const r=m.complete_parts[j],q=pin(r.complete_piece);need(r.ordinal===j&&r.start===at&&r.end_exclusive===at+q.bytes&&q.bytes<=600000&&same(published.get(q.blob_sha),q),"every prior capture piece in complete published file list");const piece=verify(await readSaved(q,"prior-reuse/"+n+"/capture/"+i+"/"+j),q);need(piece.length===q.bytes&&/^[\x00-\x7f]*$/.test(piece),"complete prior ASCII capture");raw+=piece;at=r.end_exclusive;pieces.push(q);}
   need(at===cp.bytes,"entire prior capture EOF");verifyCapture(raw,cp);const restored=restoreCapture(raw),packet=restored.value;
   need(restored.kind==="Root.fixed1071."+m.kind&&eq(packet.scope,scope),"entire original prior packet scope");
   if(m.kind==="metadata"){
    need(failures===0,"no later metadata batch after original prior failure");
    const events=packet.complete_logical_events,range=m.logical_delivery_range;
    need(packet.schema==="heptatorch.Root.fixed1071.complete-provenance-metadata-batch.v1"&&packet.fresh_responses_explicit===true&&packet.borrowed_original_responses_are_prior_durable_records===true&&Array.isArray(events)&&events.length>0&&events.length<=8,"exact prior mixed provenance batch");
    need(range.first===logical&&range.last===logical+events.length-1&&range.count===events.length&&range.declared_metadata_bytes===events.reduce((s,e)=>s+pin(e.pin).bytes,0),"whole prior contiguous logical metadata range");
    for(const e of events){
     need(e.ordinal===logical++&&typeof e.role==="string","original logical delivery order");pin(e.pin);
     if(e.origin==="BORROWED_PRIOR_DURABLE_METADATA"){
      need(e.fresh_SDK_call===false&&e.returned===true&&e.thrown===false&&e.whole_identity_verified===true&&e.original_tool_response_relabelled_as_fresh===false&&Array.isArray(e.complete_original_response_origins),"saved borrowed response was never a new SDK event");
      const existing=lookup(e.pin);need(existing&&e.complete_original_response_origins.length>0&&e.complete_original_response_origins.every(o=>existing.complete_origins.some(p=>eq(o,p))),"every borrowed origin already restored from earlier exact journal");borrowed++;
     }else{
      need(e.origin==="CURRENT_SCOPE_FRESH_SDK_RESPONSE"&&e.fresh_SDK_call===true&&e.actual_fresh_SDK_ordinal===freshOrdinal++,"exact original fresh SDK event order");
      if(e.returned===true&&e.thrown===false&&e.whole_identity_verified===true&&e.validation_throw_present!==true&&e.complete_original_return?.isError!==true){
       add(e.pin,resultBody(e),{kind:"BORROWED_PRIOR_REUSE_VERIFIED_SDK_RESPONSE",complete_original_publication:descriptor.original_publication,complete_ledger:ledgerPin,complete_manifest:mp,complete_capture:cp,original_execution_id:scope.execution_id,original_batch_ordinal:i,original_tool_event_ordinal:e.actual_fresh_SDK_ordinal,original_logical_delivery_ordinal:e.ordinal,original_role:e.role,original_request:e.complete_request,original_tool_return_relabelled_as_fresh:false});successes++;
      }else{supplementalFailures.push({complete_ledger:ledgerPin,complete_manifest:mp,complete_capture:cp,original_execution_id:scope.execution_id,complete_original_event:e});failures++;}
     }
    }
   }else{
    need(["authorization","saved-input-custody","metadata-cache-ready","final-outcome"].includes(m.kind)&&m.logical_delivery_range===null,"bounded known original prior nonmetadata packet");
    if(m.kind==="authorization")need(i===0&&packet.schema==="heptatorch.Root.fixed1071.durable-reuse-authorization-originals.v1","original first authorization packet");
    if(m.kind==="saved-input-custody")need(i===1&&packet.schema==="heptatorch.Root.fixed1071.complete-borrowed-input-custody.v1","original saved-input custody packet");
    if(m.kind==="metadata-cache-ready")need(failures===0&&packet.schema==="heptatorch.Root.fixed1071.complete-ready-metadata-custody.v1"&&packet.actual_original_calls===0,"whole metadata ready precedes original validator");
    if(m.kind==="final-outcome")need(i===ledger.complete_batches.length-1&&packet.schema==="heptatorch.Root.fixed1071.complete-original-outcome-with-durable-reuse-batches.v1","complete final outcome remains final and unmodified");
   }
   previous=mp;const checked={ordinal:i,complete_manifest:mp,complete_capture:cp,complete_parts:pieces};importedBatches.push(checked);
   const ack=await checkpoint({prior_scope:n,...checked});need(ack&&ack.status==="ACK_VERIFIED_ORIGINAL_DURABLE_BATCH"&&same(ack.complete_manifest,mp),"whole prior published batch verified before continuing");
  }
  need(logical<=4096&&freshOrdinal<=4096&&failures<=1,"bounded original prior scope never silently retried failed metadata");
  supplementalScopes.add(scope.execution_id);supplementalRows.push({original_publication:descriptor.original_publication,complete_ledger:ledgerPin,original_execution_id:scope.execution_id,original_outcome:ledger.original_outcome,complete_original_batches:importedBatches,successful_fresh_SDK_responses_now_borrowed:successes,original_failed_events_excluded:failures,earlier_borrowed_deliveries_not_relabelled:borrowed,old_invocation_restarted:false,original_outcome_reclassified:false});
 }
 return{schema:"heptatorch.Root.fixed1071.additional-saved-reuse-journal-import.v1",complete_prior_scopes:supplementalRows.slice(),complete_prior_failures:supplementalFailures.slice(),actual_original_metadata_SDK_calls:0};
}

function importSummary(){return{schema:"heptatorch.Root.fixed1071.saved-metadata-import.v1",complete_original_roster:pin(fixed.complete_root03_roster),complete_original_assessment:pin(fixed.complete_root03_assessment),complete_original_batches:importRows.slice(),original_successful_events:successfulEvents,original_failed_events_excluded:excludedEvents,complete_original_failures:excluded.slice(),separate_prior_diagnostic_events:diagnosticEvents,cached_unique_metadata:cache.size,cached_unique_bytes:uniqueBytes,actual_original_metadata_SDK_calls:0,old_Root03_restarted:false,original_Root03_failure_reclassified:false,original_error_cause:"UNKNOWN_NOT_INFERRED",original_Join_calls:0,payload_or_log_reads:0,numerical_qualification:false};}
function lookup(p){const q=pin(p),row=cache.get(q.blob_sha);need(!row||same(row.pin,q),"complete pin on every cache lookup");return row?{raw:row.raw,pin:row.pin,complete_origins:row.complete_origins.slice()}:null;}
function acceptFresh(p,raw,origin){need(imported&&!sealed&&origin?.kind==="CURRENT_SCOPE_FRESH_SDK_RESPONSE"&&origin.original_tool_return_relabelled_as_fresh===false,"new actual response explicitly distinguished from borrowed");const q=pin(p);add(q,raw,origin);freshOrigins.push({pin:q,origin});}
function markFreshDurable(logicalOrdinal,manifest){
 const q=pin(manifest),matches=freshOrigins.filter(r=>r.origin.logical_delivery_ordinal===logicalOrdinal);
 need(matches.length===1&&!matches[0].origin.complete_durable_manifest,"one exact fresh response receives its real durable manifest after readback");
 matches[0].origin.complete_durable_manifest=q;
}
async function prefetch(authorization,readMetadata){
 need(authorization===AUTH&&imported&&supplementalEntered&&successfulEvents===643&&excludedEvents===1&&diagnosticEvents===1&&!prefetched&&!sealed&&typeof readMetadata==="function","one complete metadata preload after verified original import");prefetched=true;
 const windows=[],terminals=[],partRows=[],wholeRows=new Map();
 async function get(p,role){const q=pin(p);need(!denied.has(q.blob_sha),"no payload/log/unresolved receipt prefetch "+role);const old=required.get(q.blob_sha);need(!old||same(old.pin,q),"same required full identity");
  if(old){old.roles.push(role);return parse(lookup(q).raw);}
  need(required.size<MAX_RECORDS,"original4096 metadata identity limit");required.set(q.blob_sha,{pin:q,roles:[role]});
  const raw=await readMetadata(q,role);verify(raw,q);need(lookup(q)?.raw===raw,"every returned metadata byte cached with explicit source");requirementsRows.push({ordinal:requirementsRows.length,role,pin:q});return parse(raw);}
 for(const[name,p]of Object.entries(original.complete_plan_inputs))await get(p,"original-plan/"+name);
 for(let n=0;n<16;n++){
  const t=await get(original.complete_terminal_pins[n],"terminal/"+n);terminals.push(t);
  need(t.schema==="heptatorch.main3908.fixed1071.actual-window-terminal.v1"&&t.window===n&&Array.isArray(t.complete_part_indexes)&&Array.isArray(t.complete_finished_files),"fixed actual terminal used only to discover declared metadata");
  const o=t.complete_official_originals;need(o&&Object.keys(o).sort().join(",")==="artifacts,jobs,log,run","complete original official tuple, log never read");denied.add(pin(o.log).blob_sha);
  const w=await get(t.complete_window_result,"window/"+n);windows.push(w);need(Array.isArray(w.complete_parts),"complete original window metadata");
  for(const r of w.complete_parts){const q=pin(r.complete_canonical_base64_blob);need(!required.has(q.blob_sha),"metadata never aliases original byte payload");denied.add(q.blob_sha);}
  await get(t.complete_start,"window-START/"+n);
  for(const r of t.complete_part_indexes){need(Number.isSafeInteger(r.ordinal)&&r.ordinal>=0&&r.ordinal<1333,"bounded complete part ordinal");partRows.push(r);}
  for(const r of t.complete_finished_files){need(Number.isSafeInteger(r.ordinal)&&r.ordinal>=0&&r.ordinal<1086&&!wholeRows.has(r.ordinal),"each original whole-file metadata ordinal once");wholeRows.set(r.ordinal,r);}
 }
 for(const[name,items]of Object.entries(original.histories))for(const[role,p]of Object.entries(items))await get(p,"preserved/"+name+"/"+role);
 for(let n=0;n<16;n++)for(const role of ["run","jobs","artifacts"])await get(terminals[n].complete_official_originals[role],"official/"+n+"/"+role);
 need(partRows.length===1333&&partRows.every((r,i)=>r.ordinal===i)&&wholeRows.size===1086,"all1333 indexes and1086 whole receipts declared before validation");
 for(const r of partRows)await get(r.complete_index,"part-index/"+r.ordinal);
 for(let i=0;i<1086;i++){const r=wholeRows.get(i);need(r,"all whole receipt ordinals contiguous");await get(r.complete_receipt,"whole-file-receipt/"+i);}
 for(const[k,row]of required){const value=lookup(row.pin);need(!denied.has(k)&&value,"entire metadata input ready, no payload/log alias");}
 sealed=true;
 return{schema:"heptatorch.Root.fixed1071.complete-metadata-cache-ready.v1",status:"ALL_REQUIRED_METADATA_BYTES_AVAILABLE_BEFORE_UNCHANGED_VALIDATION",unique_required_metadata:required.size,complete_required_metadata:[...required.values()].map(r=>({pin:r.pin,roles:r.roles.slice()})),complete_preload_order:requirementsRows.slice(),cached_unique_metadata:cache.size,cached_unique_bytes:uniqueBytes,part_index_population:1333,whole_receipt_population:1086,original_terminal_population:16,original_Join_calls:0,original_Plan_admit_calls:0,no_original_payload_or_log_reads:true,actual_numerical_or_native_qualification:false};
}
function readForValidation(p,role){
 need(sealed&&typeof role==="string"&&validationRows.length<MAX_RECORDS,"complete sealed metadata before unchanged validation callback");
 const q=pin(p),declared=required.get(q.blob_sha),row=lookup(q);need(declared&&same(declared.pin,q)&&row&&!denied.has(q.blob_sha),"unchanged validator reads only complete predeclared cached metadata");for(const origin of row.complete_origins)if(origin.kind==="CURRENT_SCOPE_FRESH_SDK_RESPONSE")need(origin.complete_durable_manifest,"every fresh response durably recorded before unchanged validation");
 validationRows.push({ordinal:validationRows.length,role,pin:q,complete_origins:row.complete_origins,fresh_SDK_call:false,cache_delivery_only:true});return row.raw;
}
function summary(){return{...importSummary(),prefetch_started:prefetched,all_required_metadata_ready:sealed,required_unique_metadata:required.size,complete_prior_reuse_scopes:supplementalRows.slice(),complete_prior_reuse_failures:supplementalFailures.slice(),complete_current_fresh_origins:freshOrigins.slice(),complete_validation_cache_deliveries:validationRows.slice(),actual_validation_network_calls:0,original_sources_modified:false,whole_project_status:"HOLD"};}
return Object.freeze({restoreCapture,importJournal,importSupplemental,importSummary,lookup,acceptFresh,markFreshDurable,prefetch,readForValidation,summary});
}
