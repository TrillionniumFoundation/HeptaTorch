function createFixed1071DurableMetadataReuseInvoker(U,T,G,C,CaptureFactory,sourceBinding,CacheFactory,fixedCacheInput){
"use strict";
const REPO="TrillionniumFoundation/HeptaTorch",OLD_SOURCE="2c5d49c28c0bcc4c9dec1bcd26bbb8fb0a801617";
const OLD_PROFILE={blob_sha:"4adfbccd11e60a59e72475abe8172ded96253d59",bytes:11281,sha256:"bbe448f1909d87e49c11f8e36e1103764e7dd990733b40bfd47e6874be95df32"};
const OLD_OBSERVATION={blob_sha:"f6f8694d34d4c44fbc0b2069c89ae1fd75b73812",bytes:5067,sha256:"f954d6f8dca4d530d5dd000e01cae570b9a876c0a972bd9645700bac0dc43a35"};
const OLD_AUTH="ROOT_REVIEWED_FIXED1071_PRESERVED_COLLECTION_BYTES_ONLY_V1",AUTH="ROOT_REVIEWED_FIXED1071_REUSE_DURABLE_METADATA_V1";
const BATCH_EVENTS=8,BATCH_BYTES=2097152,PART_BYTES=600000,MAX_METADATA=16777216,MAX_EVENTS=4096;
let entered=false,local=null;
const bare=p=>({blob_sha:p.blob_sha,bytes:p.bytes,sha256:p.sha256});
const same=(a,b)=>!!a&&!!b&&a.blob_sha===b.blob_sha&&a.bytes===b.bytes&&a.sha256===b.sha256;
function need(v,s){if(!v)throw Error("fixed1071 durable metadata batch: "+s);}
function pin(p){need(p&&/^[0-9a-f]{40}$/.test(p.blob_sha)&&p.blob_sha!=="c9524ed3a622ea546ef6f0f1388fa8bdac17e171"&&Number.isSafeInteger(p.bytes)&&p.bytes>=0&&p.bytes<=MAX_METADATA&&/^[0-9a-f]{64}$/.test(p.sha256),"bounded full immutable pin");return bare(p);}
function identity(raw){return{blob_sha:G.gitBlob(T.encode(raw)),...U.identity(raw)};}
function verify(raw,p){need(typeof raw==="string"&&same(identity(raw),p),"whole bytes SHA and Git identity");return raw;}
function requirements(){return{schema:"heptatorch.Root.fixed1071.durable-metadata-reuse-requirements.v1",status:"HOLD_NEW_PUBLISHED_SOURCE_GO_START_AND_ROOT_EXECUTION",authorization:AUTH,original_authorization:OLD_AUTH,original_source_publication:OLD_SOURCE,complete_original_profile:OLD_PROFILE,complete_original_Root02_observation:OLD_OBSERVATION,complete_program:sourceBinding.complete_program,complete_saved_cache_input:sourceBinding.complete_saved_cache_input,complete_cache_program:sourceBinding.complete_cache_program,complete_prior_reuse_journals:[],maximum_prior_reuse_scopes:16,batch_events:BATCH_EVENTS,batch_declared_bytes:BATCH_BYTES,largest_original_metadata_bytes:MAX_METADATA,maximum_original_metadata_calls:MAX_EVENTS,maximum_logical_preload_deliveries:MAX_EVENTS,maximum_validation_cache_deliveries:MAX_EVENTS,cache_unique_byte_limit:67108864,capture_ascii_part_bytes:PART_BYTES,old_Root01_status:"UNKNOWN",old_Root02_status:"FAIL_OR_UNKNOWN_READONLY_COLLECTION_STOPPED",old_Root03_status:"FAIL_OR_UNKNOWN_READONLY_COLLECTION_STOPPED",old_Root03_failed_event_reclassified:false,borrowed_responses_claimed_as_fresh:false,all_metadata_required_before_original_validation:true,old_Root02_capture_reconstructed:false,old_invocations_restarted:false,old_guard_cleared:false,original_Plan_Join_Window_sources_unchanged:true,actual_scope:null,actual_GO:null,actual_START:null,native_or_Torch_executed:false,whole_project_status:"HOLD"};}
async function run(prepared,blobTools,state,scope,onCheckpoint){
 need(!entered,"one invocation per retained SOURCE factory");entered=true;
 local={schema:"heptatorch.Root.fixed1071.durable-metadata-reuse-local-capture.v1",scope,phase:"VALIDATE_NEW_SCOPE",current_batch:[],current_batch_declared_bytes:0,complete_durable_batch_receipts:[],complete_authorization_events:[],complete_publication_events:[],complete_secondary_observations:[],original_return:{present:false,value:undefined},original_throw:{present:false,value:undefined},complete_pending_capture_raw:null,complete_pending_capture_parts:[],complete_pending_manifest_raw:null,active_publication:null,storage_blocked:false,metadata_stopped:false,complete_wrapper_snapshot:undefined,complete_wrapper_return_raw:undefined,complete_final_receipt:null,actual_original_calls:0,metadata_tool_calls:0,logical_preload_deliveries:0,borrowed_metadata_deliveries:0,validation_cache_deliveries:0,saved_journal_storage_reads:0,complete_saved_storage_observations:[],complete_saved_batch_imports:[],complete_saved_import_summary:null,complete_additional_saved_import_summary:null,complete_ready_cache:null,prevalidation_throw:{present:false,value:undefined},checkpoint_notifications:0};
 const L=local,ns="Fixed1071DurableMetadataReuse:"+scope?.execution_id;
 need(scope&&scope.schema==="heptatorch.Root.fixed1071.durable-metadata-reuse-invocation.v1"&&scope.authorization===AUTH,"explicit independent durable-batch scope");
 need(typeof scope.execution_id==="string"&&/^fixed1071-reused-metadata-[a-z0-9-]+$/.test(scope.execution_id)&&scope.execution_id!=="fixed1071-preserved-collection-root-01"&&scope.execution_id!=="fixed1071-preserved-collection-root-02","new execution id, never old invocation");
 need(scope.source_publication===OLD_SOURCE&&/^[0-9a-f]{40}$/.test(scope.batch_source_publication)&&/^[0-9a-f]{40}$/.test(scope.START_publication),"real original/batch/START publications");
 need(same(scope.complete_profile,OLD_PROFILE)&&same(scope.complete_original_observation,OLD_OBSERVATION)&&same(scope.complete_program,sourceBinding.complete_program),"exact original profile/observation and new full SOURCE");
 pin(scope.complete_GO);pin(scope.complete_START);
 need(same(scope.complete_saved_cache_input,sourceBinding.complete_saved_cache_input)&&same(scope.complete_cache_program,sourceBinding.complete_cache_program),"entire fixed saved cache program and input");
 need(scope.original_Root03_publication===fixedCacheInput.original_Root03_publication&&scope.original_Root03_status==="FAIL_OR_UNKNOWN_READONLY_COLLECTION_STOPPED"&&scope.old_Root03_restarted===false,"old Root03 immutable failure and no restart");
 need(Array.isArray(scope.complete_prior_reuse_journals)&&scope.complete_prior_reuse_journals.length<=16,"explicit bounded previously published new-scope journals, empty in first reuse scope");
 for(const row of scope.complete_prior_reuse_journals){need(row&&/^[0-9a-f]{40}$/.test(row.original_publication),"real prior journal publication");pin(row.complete_ledger);}
 const Saved=CacheFactory(U,T,G,C,sourceBinding.parseJSON,fixedCacheInput);
 need(prepared&&typeof prepared.runActual==="function"&&typeof prepared.snapshot==="function"&&typeof prepared.getOriginalThrow==="function"&&typeof prepared.getCompleteReturnRaw==="function","unchanged prepared collection interface");
 need(prepared.source_receipt?.source_publication===OLD_SOURCE&&same(prepared.source_receipt.complete_profile,OLD_PROFILE)&&prepared.source_receipt.original_Plan_admit_calls===0&&prepared.source_receipt.original_CollectionJoin_calls===0,"unentered source-bound original prepared object");
 need(typeof blobTools?.mcp__codex_apps__github_fetch_blob==="function"&&typeof blobTools?.mcp__codex_apps__github_create_blob==="function"&&typeof state?.get==="function"&&typeof state?.set==="function"&&typeof onCheckpoint==="function","exact read/create/local-guard/durable-checkpoint interfaces");
 need(state.get(ns+":issued")===undefined,"durable scope has no prior issued guard");
 const marked=state.set(ns+":issued",{scope,automatic_retry:false,old_guards_changed:false});
 need(marked===undefined,"synchronous independent issued guard");
 let batchBytes=0,batchStart=0,previous=null,batchOrdinal=0;
 function secondary(stage,value){L.complete_secondary_observations.push({stage,original_throw_present:true,original_thrown_value:value});}
 function structured(response){return response?.structuredContent?.structuredContent??response?.structuredContent;}
 async function originalScopeRead(p,role){
  const event={role,pin:pin(p),returned:false,thrown:false};L.complete_authorization_events.push(event);
  let response;try{response=await blobTools.mcp__codex_apps__github_fetch_blob({repository_full_name:REPO,blob_sha:p.blob_sha});event.returned=true;event.complete_original_return=response;}catch(e){event.thrown=true;event.complete_original_throw=e;throw e;}
  const b=structured(response);need(!response?.isError&&typeof b?.content==="string","full new GO/START readback");return JSON.parse(verify(b.content,p));
 }
 const go=await originalScopeRead(scope.complete_GO,"new-GO"),start=await originalScopeRead(scope.complete_START,"new-START");
 need(go.schema==="heptatorch.Root.fixed1071.durable-metadata-reuse-GO.v1"&&go.status==="AUTHORIZE_ONE_NEW_DURABLE_METADATA_REUSE_COLLECTION"&&go.authorization===AUTH&&go.execution_id===scope.execution_id,"exact new GO type and execution");
 for(const key of ["source_publication","batch_source_publication"])need(go[key]===scope[key]&&start[key]===scope[key],"new complete publication binding "+key);
 for(const key of ["complete_profile","complete_original_observation","complete_program","complete_saved_cache_input","complete_cache_program"])need(same(go[key],scope[key])&&same(start[key],scope[key]),"new full source binding "+key);
 need(go.batch_events===BATCH_EVENTS&&go.batch_declared_bytes===BATCH_BYTES&&go.capture_ascii_part_bytes===PART_BYTES&&go.largest_original_metadata_bytes===MAX_METADATA&&go.maximum_original_metadata_calls===MAX_EVENTS,"all unchanged and new bounded transport limits");
 need(go.old_Root01_status==="UNKNOWN"&&go.old_Root02_status==="FAIL_OR_UNKNOWN_READONLY_COLLECTION_STOPPED"&&go.old_invocations_restarted===false&&go.old_guard_cleared===false&&go.old_capture_reconstructed===false&&go.actual_payload_or_log_reads===0&&go.native_or_Torch_executed===false,"all old outcomes and read-only scope retained");
 need(go.original_Root03_publication===scope.original_Root03_publication&&go.original_Root03_status===scope.original_Root03_status&&go.old_Root03_restarted===false&&go.borrowed_responses_claimed_as_fresh===false&&go.all_metadata_required_before_original_validation===true,"exact saved-success provenance and unchanged Root03 failure");
 need(start.original_Root03_publication===scope.original_Root03_publication&&start.original_Root03_status===scope.original_Root03_status&&start.old_Root03_restarted===false,"START preserves original failed scope");
 need(C.render(C.pack(go.complete_prior_reuse_journals))===C.render(C.pack(scope.complete_prior_reuse_journals))&&C.render(C.pack(start.complete_prior_reuse_journals))===C.render(C.pack(scope.complete_prior_reuse_journals)),"GO and START bind every complete prior journal in the same order");
 need(start.schema==="heptatorch.Root.fixed1071.durable-metadata-reuse-START.v1"&&start.status==="START_ONE_NEW_DURABLE_METADATA_REUSE_COLLECTION"&&start.execution_id===scope.execution_id&&start.authorization===AUTH&&same(start.complete_GO,scope.complete_GO)&&start.automatic_retry===false,"exact independently published new START");
 L.phase="AUTHORIZED_NEW_SCOPE";

 const created=new Map();
 async function publish(raw,label){
  need(!L.storage_blocked,"no storage operation after uncertain publication");
  const want=identity(raw),known=created.get(want.blob_sha);
  if(known){need(same(known,want),"reused journal content identity");return want;}
  const event={ordinal:L.complete_publication_events.length,label,wanted:want,status:"CREATE_ISSUED_ONCE",complete_pending_raw:raw,create_returned:false,create_thrown:false,readback_returned:false,readback_thrown:false};
  L.complete_publication_events.push(event);L.active_publication=event;
  let response;
  try{response=await blobTools.mcp__codex_apps__github_create_blob({repository_full_name:REPO,encoding:"utf-8",content:raw});event.create_returned=true;event.complete_create_response=response;}
  catch(e){event.create_thrown=true;event.complete_create_throw=e;event.status="UNKNOWN_CREATE_THROW_STOPPED";L.storage_blocked=true;throw e;}
  if(response?.isError||structured(response)?.sha!==want.blob_sha){event.status="UNKNOWN_CREATE_RESPONSE_STOPPED";L.storage_blocked=true;throw Error("fixed1071 journal CREATE exact SHA unavailable; no retry");}
  event.status="CREATE_CONFIRMED_READBACK_PENDING";
  let reread;
  try{reread=await blobTools.mcp__codex_apps__github_fetch_blob({repository_full_name:REPO,blob_sha:want.blob_sha});event.readback_returned=true;}
  catch(e){event.readback_thrown=true;event.complete_readback_throw=e;event.status="CONFIRMED_CREATE_READBACK_THROW_STOPPED";L.storage_blocked=true;throw e;}
  if(reread?.isError||structured(reread)?.content!==raw){event.complete_failed_readback_response=reread;event.status="CONFIRMED_CREATE_READBACK_REJECTED_STOPPED";L.storage_blocked=true;throw Error("fixed1071 journal whole readback mismatch; no retry");}
  verify(structured(reread).content,want);
  event.status="PASS_COMPLETE_JOURNAL_BYTES_READ_BACK";event.successful_readback_body_retained=false;event.successful_readback_verified_pin=want;
  delete event.complete_pending_raw;created.set(want.blob_sha,want);L.active_publication=null;return want;
 }
 async function persistPacket(kind,value,meta){
  need(!L.storage_blocked,"no next batch after uncertain storage");
  const cap=CaptureFactory(C,U,{maximum_events:4096,maximum_unique_string_bytes:268435456,large_string_threshold:4096});
  const recorded=cap.record("Root.fixed1071."+kind,value),snap=cap.snapshot();
  if(recorded.capture_failed||snap.original_fallback_ordinals.length){L.failed_capture_instance=cap;L.failed_capture_snapshot=snap;const original=cap.captureErrorOriginal(recorded.ordinal);throw original.present?original.value:Error("unsupported complete original value capture");}
  const raw=C.render(C.pack(snap)),whole=identity(raw);L.complete_pending_capture_raw=raw;L.complete_pending_capture_parts=[];
  need(raw.length===whole.bytes&&/^[\x00-\x7f]*$/.test(raw)&&whole.bytes<=268435456,"complete ASCII journal envelope within original capture bound");
  const parts=[];
  for(let at=0;at<raw.length;at+=PART_BYTES){
   const piece=raw.slice(at,at+PART_BYTES),want=identity(piece),part={ordinal:parts.length,start:at,end_exclusive:at+piece.length,complete_piece:want};
   L.complete_pending_capture_parts.push(part);
   const got=await publish(piece,"batch-"+batchOrdinal+"-"+kind+"-part-"+part.ordinal);
   need(same(got,want),"full capture part durable identity");parts.push(part);
  }
  const manifest={schema:"heptatorch.Root.fixed1071.durable-metadata-reuse-batch.v1",execution_id:scope.execution_id,ordinal:batchOrdinal,kind,complete_GO:bare(scope.complete_GO),complete_START:bare(scope.complete_START),source_publication:OLD_SOURCE,batch_source_publication:scope.batch_source_publication,complete_previous_manifest:previous,complete_capture:whole,complete_parts:parts,logical_delivery_range:meta,all_capture_parts_whole_readback_verified:true,fresh_metadata_complete_tool_responses_preserved:true,borrowed_original_responses_preserved_by_exact_prior_capture:true,borrowed_responses_claimed_as_fresh:false,old_Root03_status:"FAIL_OR_UNKNOWN_READONLY_COLLECTION_STOPPED",journal_successful_readbacks_claimed_as_full_original_tool_envelopes:false,old_Root01_status:"UNKNOWN",old_Root02_status:"FAIL_OR_UNKNOWN_READONLY_COLLECTION_STOPPED",old_capture_reconstructed:false,actual_payload_or_log_reads:0,actual_decoders:0,numerical_or_native_qualification:false};
  const manifestRaw=JSON.stringify(manifest)+"\n";L.complete_pending_manifest_raw=manifestRaw;
  const m=await publish(manifestRaw,"batch-"+batchOrdinal+"-"+kind+"-manifest");
  const receipt={ordinal:batchOrdinal,kind,complete_manifest:m,complete_capture:whole,complete_previous_manifest:previous,logical_delivery_range:meta};
  L.complete_durable_batch_receipts.push(receipt);previous=m;batchOrdinal++;
  let ack;
  try{ack=await onCheckpoint(receipt);need(ack&&ack.status==="ACK_COMPLETE_DURABLE_BATCH"&&same(ack.complete_manifest,m),"complete durable checkpoint acknowledged before continuation");}
  catch(e){secondary("durable-checkpoint-acknowledgment",e);L.storage_blocked=true;throw e;}
  L.checkpoint_notifications++;L.complete_pending_capture_raw=null;L.complete_pending_capture_parts=[];L.complete_pending_manifest_raw=null;
  return receipt;
 }
 async function flush(reason){
  if(!L.current_batch.length)return null;
  const packet={schema:"heptatorch.Root.fixed1071.complete-provenance-metadata-batch.v1",scope,reason,complete_logical_events:L.current_batch,fresh_responses_explicit:true,borrowed_original_responses_are_prior_durable_records:true};
  const range={first:batchStart,last:batchStart+L.current_batch.length-1,count:L.current_batch.length,declared_metadata_bytes:batchBytes};
  const rows=L.current_batch.slice(),receipt=await persistPacket("metadata",packet,range);
  for(const row of rows)if(row.origin==="CURRENT_SCOPE_FRESH_SDK_RESPONSE"&&row.whole_identity_verified===true)Saved.markFreshDurable(row.ordinal,receipt.complete_manifest);
  L.current_batch=[];batchBytes=0;L.current_batch_declared_bytes=0;batchStart=L.logical_preload_deliveries;return receipt;
 }
 async function readSaved(p,role){
  need(!L.storage_blocked&&!L.metadata_stopped,"no saved journal read after failure");
  const q=pin(p),event={ordinal:L.saved_journal_storage_reads,role,pin:q,complete_request:{repository_full_name:REPO,blob_sha:q.blob_sha},returned:false,thrown:false,original_metadata_SDK_call:false};L.saved_journal_storage_reads++;L.complete_saved_storage_observations.push(event);
  let response;try{response=await blobTools.mcp__codex_apps__github_fetch_blob(event.complete_request);event.returned=true;}
  catch(e){event.thrown=true;event.complete_original_throw=e;L.metadata_stopped=true;throw e;}
  try{const b=structured(response);need(response?.isError!==true&&typeof b?.content==="string","complete previously durable journal body");verify(b.content,q);event.complete_verified_identity=q;event.successful_storage_readback_envelope_retained=false;return b.content;}
  catch(e){event.complete_failed_response=response;event.complete_validation_throw=e;event.validation_throw_present=true;L.metadata_stopped=true;throw e;}
 }
 async function readWholeMetadata(p,role){
  need(!L.metadata_stopped&&!L.storage_blocked,"no metadata read after data or journal failure");
  const q=pin(p);need(typeof role==="string"&&L.logical_preload_deliveries<MAX_EVENTS&&q.blob_sha!=="c9524ed3a622ea546ef6f0f1388fa8bdac17e171","bounded declared metadata only, no unresolved receipt");
  if(L.current_batch.length&&(L.current_batch.length>=BATCH_EVENTS||batchBytes+q.bytes>BATCH_BYTES))await flush("before-next-logical-request");
  const found=Saved.lookup(q),event={ordinal:L.logical_preload_deliveries,role,pin:q,origin:found?"BORROWED_PRIOR_DURABLE_METADATA":"CURRENT_SCOPE_FRESH_SDK_RESPONSE",fresh_SDK_call:!found,returned:false,thrown:false};
  L.current_batch.push(event);L.logical_preload_deliveries++;batchBytes+=q.bytes;L.current_batch_declared_bytes=batchBytes;
  let raw;
  if(found){raw=verify(found.raw,q);event.returned=true;event.whole_identity_verified=true;event.complete_original_response_origins=found.complete_origins;event.original_tool_response_relabelled_as_fresh=false;L.borrowed_metadata_deliveries++;}
  else{
   need(L.metadata_tool_calls<MAX_EVENTS,"original4096 fresh metadata SDK limit");
   event.actual_fresh_SDK_ordinal=L.metadata_tool_calls++;event.complete_request={repository_full_name:REPO,blob_sha:q.blob_sha};
   let response;
   try{response=await blobTools.mcp__codex_apps__github_fetch_blob(event.complete_request);event.returned=true;event.complete_original_return=response;}
   catch(e){event.thrown=true;event.complete_original_throw=e;L.metadata_stopped=true;try{await flush("fresh-tool-throw");}catch(secondaryValue){secondary("persist-fresh-tool-throw",secondaryValue);}throw e;}
   try{
    need(response?.isError!==true&&typeof response?.structuredContent?.content==="string","complete fresh immutable metadata body");
    raw=verify(response.structuredContent.content,q);event.whole_identity_verified=true;
    Saved.acceptFresh(q,raw,{kind:"CURRENT_SCOPE_FRESH_SDK_RESPONSE",logical_delivery_ordinal:event.ordinal,actual_fresh_SDK_ordinal:event.actual_fresh_SDK_ordinal,complete_GO:pin(scope.complete_GO),complete_START:pin(scope.complete_START),execution_id:scope.execution_id,original_tool_return_relabelled_as_fresh:false});
   }catch(e){event.validation_throw_present=true;event.complete_validation_throw=e;L.metadata_stopped=true;try{await flush("fresh-tool-response-rejected");}catch(secondaryValue){secondary("persist-fresh-tool-response-rejected",secondaryValue);}throw e;}
  }
  if(L.current_batch.length>=BATCH_EVENTS||batchBytes>=BATCH_BYTES)await flush("complete-small-logical-batch-before-return");
  return raw;
 }
 function primary(){return L.prevalidation_throw.present?L.prevalidation_throw:L.original_throw;}

 try{await persistPacket("authorization",{schema:"heptatorch.Root.fixed1071.durable-reuse-authorization-originals.v1",scope,complete_original_authorization_events:L.complete_authorization_events,complete_original_prepared_source:prepared.source_receipt,complete_saved_cache_input:sourceBinding.complete_saved_cache_input},null);}
 catch(e){L.phase="STOP_BEFORE_SAVED_IMPORT_OR_ORIGINAL_CALL";throw e;}
 try{
  L.phase="IMPORT_COMPLETE_PREVIOUSLY_DURABLE_METADATA";
  L.complete_saved_import_summary=await Saved.importJournal(AUTH,readSaved,async row=>{L.complete_saved_batch_imports.push(row);return{status:"ACK_VERIFIED_ORIGINAL_DURABLE_BATCH",complete_manifest:row.complete_manifest};});
  L.complete_additional_saved_import_summary=await Saved.importSupplemental(AUTH,scope.complete_prior_reuse_journals,readSaved,async row=>{L.complete_saved_batch_imports.push(row);return{status:"ACK_VERIFIED_ORIGINAL_DURABLE_BATCH",complete_manifest:row.complete_manifest};},{...sourceBinding,current_execution_id:scope.execution_id});
  await persistPacket("saved-input-custody",{schema:"heptatorch.Root.fixed1071.complete-borrowed-input-custody.v1",scope,complete_import:L.complete_saved_import_summary,complete_additional_import:L.complete_additional_saved_import_summary,complete_storage_verification_observations:L.complete_saved_storage_observations,successful_storage_readback_envelopes_not_claimed:true},null);
  L.phase="PREFETCH_COMPLETE_REQUIRED_METADATA";
  L.complete_ready_cache=await Saved.prefetch(AUTH,readWholeMetadata);
  await flush("all-required-metadata-before-original-validation");
  await persistPacket("metadata-cache-ready",{schema:"heptatorch.Root.fixed1071.complete-ready-metadata-custody.v1",scope,complete_required_metadata:L.complete_ready_cache,complete_cache_provenance:Saved.summary(),actual_original_calls:0,fresh_metadata_SDK_calls:L.metadata_tool_calls,borrowed_metadata_deliveries:L.borrowed_metadata_deliveries},null);
 }catch(e){L.prevalidation_throw={present:true,value:e};}
 if(!L.prevalidation_throw.present){
  L.phase="RUN_ONE_UNCHANGED_COLLECTION_WITH_SEALED_METADATA";L.actual_original_calls++;
  try{const value=await prepared.runActual(OLD_AUTH,async(p,role)=>{const raw=Saved.readForValidation(p,role);L.validation_cache_deliveries++;return raw;});L.original_return={present:true,value};}
  catch(e){L.original_throw={present:true,value:e};}
 }
 L.phase="CAPTURE_COMPLETE_ORIGINAL_OUTCOME";
 let getterFailure={present:false,value:undefined};
 for(const [name,method]of [["complete_wrapper_return_raw","getCompleteReturnRaw"],["complete_wrapper_snapshot","snapshot"],["complete_wrapper_original_throw","getOriginalThrow"]]){
  try{L[name]=prepared[method]();}catch(e){secondary(method,e);if(!getterFailure.present)getterFailure={present:true,value:e};}
 }
 if(L.storage_blocked){L.phase="STOP_UNCERTAIN_JOURNAL_PUBLICATION";if(primary().present)throw primary().value;throw L.complete_secondary_observations.length?L.complete_secondary_observations[L.complete_secondary_observations.length-1].original_thrown_value:Error("journal storage outcome uncertain");}
 try{await flush("original-operation-ended");}
 catch(e){secondary("final-metadata-batch",e);L.phase="STOP_FINAL_METADATA_PERSISTENCE";if(primary().present)throw primary().value;throw e;}
 const outcome={schema:"heptatorch.Root.fixed1071.complete-original-outcome-with-durable-reuse-batches.v1",scope,complete_original_return:L.original_return,complete_original_throw:L.original_throw,complete_wrapper_return_raw:L.complete_wrapper_return_raw,complete_wrapper_snapshot:L.complete_wrapper_snapshot,complete_wrapper_original_throw:L.complete_wrapper_original_throw,complete_prior_durable_batches:L.complete_durable_batch_receipts.slice(),complete_secondary_observations:L.complete_secondary_observations.slice(),complete_prepared_source_receipt:prepared.source_receipt,metadata_tool_calls:L.metadata_tool_calls,logical_preload_deliveries:L.logical_preload_deliveries,borrowed_metadata_deliveries:L.borrowed_metadata_deliveries,validation_cache_deliveries:L.validation_cache_deliveries,saved_journal_storage_reads:L.saved_journal_storage_reads,complete_saved_storage_observations:L.complete_saved_storage_observations,complete_cache_provenance:Saved.summary(),prevalidation_throw:L.prevalidation_throw,actual_original_calls:L.actual_original_calls,original_snapshot_getter_failure:getterFailure,old_Root01_status:"UNKNOWN",old_Root02_status:"FAIL_OR_UNKNOWN_READONLY_COLLECTION_STOPPED",old_Root02_capture_reconstructed:false,original_window_or_log_calls:0,payload_reads:0,archive_or_stream_decodes:0,native_or_Torch_executed:false,full_application_qualified:false,whole_project_status:"HOLD"};
 try{L.complete_final_receipt=await persistPacket("final-outcome",outcome,null);}
 catch(e){secondary("persist-complete-original-outcome",e);L.phase="STOP_FINAL_OUTCOME_PERSISTENCE";if(primary().present)throw primary().value;throw e;}
 L.phase=getterFailure.present?"STOP_GETTER_FAILURE_WITH_ORIGINAL_OUTCOME_DURABLE":"COMPLETE_ORIGINAL_OUTCOME_DURABLE";
 if(getterFailure.present){if(primary().present)throw primary().value;throw getterFailure.value;}
 return{schema:"heptatorch.Root.fixed1071.durable-metadata-reuse-summary.v1",status:L.prevalidation_throw.present?"FAIL_OR_UNKNOWN_DURABLE_METADATA_PRELOAD_OR_IMPORT":L.original_return.present?L.original_return.value?.status??"ORIGINAL_RETURN_DURABLY_CAPTURED":L.complete_wrapper_snapshot?.terminal?.status??"ORIGINAL_THROW_DURABLY_CAPTURED",original_return_present:L.original_return.present,original_throw_present:L.original_throw.present,complete_final_receipt:L.complete_final_receipt,complete_durable_batch_receipts:L.complete_durable_batch_receipts.slice(),metadata_tool_calls:L.metadata_tool_calls,logical_preload_deliveries:L.logical_preload_deliveries,borrowed_metadata_deliveries:L.borrowed_metadata_deliveries,validation_cache_deliveries:L.validation_cache_deliveries,saved_journal_storage_reads:L.saved_journal_storage_reads,prevalidation_throw_present:L.prevalidation_throw.present,old_Root03_status:"FAIL_OR_UNKNOWN_READONLY_COLLECTION_STOPPED",old_Root03_restarted:false,borrowed_responses_claimed_as_fresh:false,actual_original_calls:L.actual_original_calls,durable_checkpoint_notifications:L.checkpoint_notifications,complete_fresh_metadata_tool_responses_remotely_captured:true,borrowed_original_tool_responses_preserved_in_prior_complete_captures:true,no_cumulative_original_response_history_retained_after_each_ack:true,original_Plan_Join_Window_sources_unchanged:true,original_window_or_log_calls:0,payload_reads:0,archive_or_stream_decodes:0,original_Git_CREATES_inside_Join:0,journal_only_CREATE_calls:L.complete_publication_events.filter(e=>e.create_returned||e.create_thrown).length,original_successful_journal_readback_envelopes_not_claimed:true,old_Root01_status:"UNKNOWN",old_Root02_status:"FAIL_OR_UNKNOWN_READONLY_COLLECTION_STOPPED",old_Root02_capture_reconstructed:false,old_guards_cleared:false,automatic_retry:false,native_or_Torch_executed:false,numerical_qualification:false,full_application_qualified:false,whole_project_status:"HOLD"};
}
async function invoke(...args){try{return await run(...args);}catch(e){if(local)local.complete_invoker_throw={present:true,value:e};throw e;}}
pin(sourceBinding.complete_program);pin(sourceBinding.complete_cache_program);pin(sourceBinding.complete_saved_cache_input);need(typeof CacheFactory==="function"&&typeof sourceBinding.parseJSON==="function","exact saved cache and original lossless JSON interfaces");
return Object.freeze({requirements,invoke,snapshot:()=>local,originalThrown:()=>local?local.original_throw:{present:false,value:undefined},originalReturned:()=>local?local.original_return:{present:false,value:undefined}});
}
