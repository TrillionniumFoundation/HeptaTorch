async function executeFixed1071MetadataReuse43(D){
"use strict";
const{U,T,G,J,C,CF,tools,state,freeze,makeIO,publish,readSource,prepareSource,fixedInput,sourcePublication}=D;
const ns="MetadataActual43",execution="fixed1071-reused-metadata-root-02",prefix="reports/main3908_fixed1071_collection_metadata_reuse_v1/actual-root-02";
const need=(v,m)=>{if(!v)throw Error("Root durable metadata reuse: "+m);},same=(a,b)=>!!a&&!!b&&a.blob_sha===b.blob_sha&&a.bytes===b.bytes&&a.sha256===b.sha256;
const full=raw=>({blob_sha:G(raw),...U.identity(raw)}),render=v=>JSON.stringify(v,null,2)+"\n";
const cap=value=>{const c=CF(C,U,{maximum_events:4096,maximum_unique_string_bytes:268435456,large_string_threshold:4096});c.required("complete-original-Root-value",value);const raw=C.render(C.pack(c.snapshot()));return{raw,pin:full(raw)};};
const io=makeIO(U,G,tools,state,ns+":Freeze");
const local={stage:"PREPARE",publications:[],primary:{return_present:false,throw_present:false,complete_original_return:undefined,complete_original_throw:undefined},complete_batches:[],complete_journal_files:[],last_journal_publication:null,pointer_before:null,pending_publisher_files:[]};
let prepared=null,scope=null;
async function save(raw,path){return freeze(raw,path,io,U,G,T);}
async function commit(files,label,message,allNew){
 const p={parent:state.get("dev_head"),parent_tree:state.get("dev_tree"),branch:state.get("branch"),capture_namespace:ns+":Publish:"+label,files,require_all_paths_new:allNew,message};
 const r=await publish(p,tools,state,U,G);
 local.publications.push({label,commit:r.commit,tree:r.tree,parent:r.parent,files:files.length});
 state.set(ns+":LatestPublication",{label,commit:r.commit,tree:r.tree,parent:r.parent});
 return r;
}
function captureSnapshot(value){
 need(value&&typeof value==="object","complete original snapshot object");
 const data=Object.create(Object.getPrototypeOf(value)),omitted=[];
 for(const key of Object.getOwnPropertyNames(value)){
  const d=Object.getOwnPropertyDescriptor(value,key);need(d&&Object.hasOwn(d,"value"),"owned snapshot data properties only");
  if(key==="failed_capture_instance"){
   need(d.value&&typeof d.value.record==="function"&&typeof d.value.snapshot==="function"&&Object.hasOwn(value,"failed_capture_snapshot"),"known retained local capture interface with its complete failed snapshot");
   omitted.push({path:"complete_core_snapshot.failed_capture_instance",reason:"known owned callable capture interface; original retained in this invocation; all captured data remains in failed_capture_snapshot"});continue;
  }
  Object.defineProperty(data,key,d);
 }
 return{schema:"heptatorch.Root.fixed1071.complete-owned-core-snapshot-data.v1",complete_core_snapshot:data,omitted_callable_interfaces:omitted,original_SDK_returns_throws_and_state_values_not_filtered:true};
}
need(state.get(ns+":Entered")===undefined,"one new actual Root scope, no restart");
state.set(ns+":Entered",{execution_id:execution,source_publication:sourcePublication,caller:D.callerPin,old_Root03_status:"FAIL_OR_UNKNOWN_READONLY_COLLECTION_STOPPED",automatic_retry:false});
try{
 const input={...fixedInput,reuse_source_publication:sourcePublication};
 prepared=await new Function(prepareSource+";return prepareFixed1071DurableMetadataReuseSource;")()(input,readSource);
 const req=prepared.requirements();
 need(req.authorization==="ROOT_REVIEWED_FIXED1071_REUSE_DURABLE_METADATA_V1"&&req.batch_events===8&&req.batch_declared_bytes===2097152&&req.capture_ascii_part_bytes===600000&&req.maximum_original_metadata_calls===4096,"all reviewed exact transport limits");
 const common={authorization:req.authorization,execution_id:execution,source_publication:req.original_source_publication,batch_source_publication:sourcePublication,complete_profile:req.complete_original_profile,complete_original_observation:req.complete_original_Root02_observation,complete_program:req.complete_program,complete_saved_cache_input:req.complete_saved_cache_input,complete_cache_program:req.complete_cache_program,original_Root03_publication:"cb5375030ce7cc85270eea398f4e690ee457a492",original_Root03_status:"FAIL_OR_UNKNOWN_READONLY_COLLECTION_STOPPED",old_Root03_restarted:false,complete_prior_reuse_journals:[]};
 const go={schema:"heptatorch.Root.fixed1071.durable-metadata-reuse-GO.v1",status:"AUTHORIZE_ONE_NEW_DURABLE_METADATA_REUSE_COLLECTION",...common,batch_events:req.batch_events,batch_declared_bytes:req.batch_declared_bytes,capture_ascii_part_bytes:req.capture_ascii_part_bytes,largest_original_metadata_bytes:req.largest_original_metadata_bytes,maximum_original_metadata_calls:req.maximum_original_metadata_calls,maximum_logical_preload_deliveries:req.maximum_logical_preload_deliveries,maximum_validation_cache_deliveries:req.maximum_validation_cache_deliveries,cache_unique_byte_limit:req.cache_unique_byte_limit,old_Root01_status:"UNKNOWN",old_Root02_status:"FAIL_OR_UNKNOWN_READONLY_COLLECTION_STOPPED",old_invocations_restarted:false,old_guard_cleared:false,old_capture_reconstructed:false,borrowed_responses_claimed_as_fresh:false,all_metadata_required_before_original_validation:true,actual_payload_or_log_reads:0,native_or_Torch_executed:false,automatic_retry:false};
 const goRaw=render(go),goPin=full(goRaw),goFiles=(await save(goRaw,prefix+"/GO.json")).files;
 goFiles.push(...(await save(render(prepared.source_receipt),prefix+"/complete-prepared-source.json")).files);
 const goPub=await commit(goFiles,"GO","Authorize one durable fixed1071 metadata reuse with original failed scope preserved",true);
 if(D.progress)D.progress({stage:"GO_PUBLISHED",commit:goPub.commit});
 const start={schema:"heptatorch.Root.fixed1071.durable-metadata-reuse-START.v1",status:"START_ONE_NEW_DURABLE_METADATA_REUSE_COLLECTION",...common,complete_GO:goPin,GO_publication:goPub.commit,automatic_retry:false};
 const startRaw=render(start),startPin=full(startRaw),startFiles=(await save(startRaw,prefix+"/START.json")).files;
 const startPub=await commit(startFiles,"START","Start one source-bound fixed1071 durable metadata reuse scope",true);
 scope={schema:"heptatorch.Root.fixed1071.durable-metadata-reuse-invocation.v1",...common,complete_GO:goPin,GO_publication:goPub.commit,complete_START:startPin,START_publication:startPub.commit};
 state.set(ns+":ActualScope",scope);
 if(D.progress)D.progress({stage:"START_PUBLISHED",commit:startPub.commit,execution_id:execution});
 async function onCheckpoint(receipt){
  local.stage="PUBLISH_COMPLETE_JOURNAL_CHECKPOINT";
  const ordinal=local.complete_batches.length,batchName="batch-"+String(ordinal).padStart(4,"0");
  need(receipt.ordinal===ordinal&&receipt.complete_manifest&&/^[0-9a-f]{40}$/.test(receipt.complete_manifest.blob_sha)&&Number.isSafeInteger(receipt.complete_manifest.bytes)&&receipt.complete_manifest.bytes>=0&&receipt.complete_manifest.bytes<=16777216&&/^[0-9a-f]{64}$/.test(receipt.complete_manifest.sha256),"exact next finite journal ordinal and complete bounded immutable manifest identity");
  const manifestRaw=await io.read(receipt.complete_manifest,"Root-checkpoint/"+ordinal+"/manifest"),parsed=J(manifestRaw);
  need(parsed.stats.complete_parse&&parsed.stats.duplicate_keys_rejected&&parsed.stats.all_unsafe_numeric_lexemes_preserved,"whole lossless checkpoint manifest");
  const m=parsed.value;
  need(m.schema==="heptatorch.Root.fixed1071.durable-metadata-reuse-batch.v1"&&m.execution_id===execution&&m.ordinal===ordinal&&m.kind===receipt.kind,"complete original manifest scope");
  need(same(m.complete_GO,goPin)&&same(m.complete_START,startPin)&&m.source_publication===common.source_publication&&m.batch_source_publication===sourcePublication,"exact original authorization and source");
  need((ordinal===0?m.complete_previous_manifest===null:same(m.complete_previous_manifest,local.complete_batches[ordinal-1].complete_manifest))&&same(m.complete_capture,receipt.complete_capture),"entire contiguous manifest chain");
  need(JSON.stringify(m.logical_delivery_range)===JSON.stringify(receipt.logical_delivery_range)&&m.all_capture_parts_whole_readback_verified===true&&m.borrowed_responses_claimed_as_fresh===false,"exact original range and provenance");
  const rows=[{path:prefix+"/journal/"+batchName+"/manifest.json",...receipt.complete_manifest}],pieces=[];
  let at=0;
  for(let i=0;i<m.complete_parts.length;i++){
   const p=m.complete_parts[i];
   need(p.ordinal===i&&p.start===at&&p.end_exclusive===at+p.complete_piece.bytes&&p.complete_piece.bytes<=600000,"complete original piece sequence");
   const raw=await io.read(p.complete_piece,"Root-checkpoint/"+ordinal+"/part/"+i);
   need(raw.length===p.complete_piece.bytes&&/^[\x00-\x7f]*$/.test(raw),"entire original ASCII capture piece");
   rows.push({path:prefix+"/journal/"+batchName+"/part-"+String(i).padStart(4,"0")+".json",...p.complete_piece});pieces.push(raw);at=p.end_exclusive;
  }
  need(m.complete_parts.length>0&&at===m.complete_capture.bytes&&same(full(pieces.join("")),m.complete_capture),"complete original typed capture through EOF");
  const prospectiveBatches=[...local.complete_batches,receipt],prospectiveFiles=[...local.complete_journal_files,...rows];
  const snapshot=prepared.snapshot(),counts={fresh_metadata_SDK_calls:snapshot.metadata_tool_calls,logical_preload_deliveries:snapshot.logical_preload_deliveries,borrowed_metadata_deliveries:snapshot.borrowed_metadata_deliveries,validation_cache_deliveries:snapshot.validation_cache_deliveries,saved_journal_storage_reads:snapshot.saved_journal_storage_reads,actual_original_validator_calls:snapshot.actual_original_calls};
  const durablePrefix={schema:"heptatorch.Root.fixed1071.complete-published-reuse-prefix.v1",execution_id:execution,complete_original_scope:scope,original_outcome:"IN_PROGRESS_NO_COMPLETION_INFERRED",complete_batches:prospectiveBatches,complete_published_files:prospectiveFiles,latest_complete_manifest:receipt.complete_manifest,counts,previous_journal_publication:local.last_journal_publication,all_original_journal_bytes_whole_verified:true,old_invocation_restarted:false,old_Root03_status:"FAIL_OR_UNKNOWN_READONLY_COLLECTION_STOPPED",borrowed_responses_claimed_as_fresh:false};
  const prefixRaw=render(durablePrefix),savedPrefix=await save(prefixRaw,prefix+"/journal/prefixes/"+batchName+".json");
  const pointer={schema:"heptatorch.Root.fixed1071.complete-published-reuse-prefix-pointer.v1",execution_id:execution,complete_prefix:savedPrefix.whole,storage:savedPrefix.storage,path:savedPrefix.path??null,manifest:savedPrefix.manifest??null,complete_batches:prospectiveBatches.length,last_complete_manifest:receipt.complete_manifest,counts,original_outcome:"IN_PROGRESS_NO_COMPLETION_INFERRED"};
  const pointerRaw=render(pointer),savedPointer=await save(pointerRaw,prefix+"/journal/pointers/"+batchName+".json");
  need(savedPointer.storage==="whole"&&savedPointer.files.length===1,"bounded current journal pointer");
  const currentPointer={path:prefix+"/journal/current-prefix.json",...savedPointer.whole};
  const pointerFiles=[local.pointer_before?{...currentPointer,before:local.pointer_before}:currentPointer];
  const files=[...rows,...savedPrefix.files,...savedPointer.files,...pointerFiles,...local.pending_publisher_files];
  const publication=await commit(files,batchName,"Preserve complete fixed1071 reused metadata journal "+batchName,false);
  local.complete_batches=prospectiveBatches;local.complete_journal_files=prospectiveFiles;local.last_journal_publication=publication.commit;local.pointer_before=savedPointer.whole;local.pending_publisher_files=[];
  state.set(ns+":DurablePrefix",{publication:publication.commit,ordinal,complete_prefix:savedPrefix.whole,pointer:savedPointer.whole,counts});
  const publicationCapture=cap(publication),savedPublication=await save(publicationCapture.raw,prefix+"/journal/"+batchName+"/complete-original-Root-publication.capture.json");
  local.pending_publisher_files=savedPublication.files;
  if(D.progress)D.progress({stage:"DURABLE_JOURNAL_ACK",ordinal,kind:receipt.kind,commit:publication.commit,...counts});
  return{status:"ACK_COMPLETE_DURABLE_BATCH",complete_manifest:receipt.complete_manifest};
 }
 local.stage="INVOKE_ONE_DURABLE_METADATA_REUSE";
 try{local.primary.complete_original_return=await prepared.runActual(scope,tools,state,onCheckpoint);local.primary.return_present=true;}
 catch(e){local.primary.complete_original_throw=e;local.primary.throw_present=true;}
 const originalSnapshot=prepared.snapshot();
 local.stage="CAPTURE_COMPLETE_ACTUAL_OUTCOME";
 const primaryCapture=cap(local.primary),snapshotCapture=cap(captureSnapshot(originalSnapshot));
 state.set(ns+":CompletePrimary",primaryCapture);state.set(ns+":CompleteSnapshot",snapshotCapture);
 const result=local.primary.return_present?local.primary.complete_original_return:null;
 const outcome=result?.status??"THROWN_OR_UNKNOWN_ACTUAL_METADATA_REUSE";
 const ledger={schema:"heptatorch.Root.fixed1071.published-reuse-journal-ledger.v1",original_publication:local.last_journal_publication,complete_original_scope:scope,original_outcome:outcome,old_invocation_restarted:false,original_outcome_preserved:true,complete_batches:local.complete_batches,complete_published_files:local.complete_journal_files,complete_primary_capture:primaryCapture.pin,complete_snapshot_capture:snapshotCapture.pin,old_Root03_status:"FAIL_OR_UNKNOWN_READONLY_COLLECTION_STOPPED",borrowed_responses_claimed_as_fresh:false};
 const ledgerRaw=render(ledger),files=[...local.pending_publisher_files];
 files.push(...(await save(primaryCapture.raw,prefix+"/complete-primary.capture.json")).files);
 files.push(...(await save(snapshotCapture.raw,prefix+"/complete-core-snapshot.capture.json")).files);
 files.push(...(await save(ledgerRaw,prefix+"/complete-published-reuse-ledger.json")).files);
 const terminal={schema:"heptatorch.Root.fixed1071.actual-durable-metadata-reuse-terminal.v1",status:outcome,execution_id:execution,source_publication:sourcePublication,complete_scope:scope,complete_primary:primaryCapture.pin,complete_snapshot:snapshotCapture.pin,complete_reuse_ledger:full(ledgerRaw),complete_unchanged_original_return:result,complete_durable_batches:local.complete_batches.length,last_journal_publication:local.last_journal_publication,old_Root03_outcome:"FAIL_OR_UNKNOWN_READONLY_COLLECTION_STOPPED",old_Root03_restarted:false,payload_or_log_reads:0,native_or_Torch_executed:false,numerical_qualification:false,full_rewrite_qualified:false};
 const terminalRaw=render(terminal);files.push(...(await save(terminalRaw,prefix+"/complete-terminal.json")).files);
 local.stage="PUBLISH_COMPLETE_ACTUAL_TERMINAL";
 const terminalPub=await commit(files,"Terminal","Preserve complete fixed1071 durable metadata reuse result and every original outcome",true);
 const out={...terminal,terminal_publication:terminalPub.commit,terminal:full(terminalRaw)};
 state.set(ns+":Result",out);local.stage="COMPLETE_ACTUAL_OUTCOME_PUBLISHED";
 if(D.progress)D.progress({stage:local.stage,status:outcome,commit:terminalPub.commit,batches:local.complete_batches.length});
 return out;
}catch(e){
 const failure=cap({stage:local.stage,complete_original_Root_throw:{present:true,value:e},complete_original_primary:local.primary,complete_original_scope:scope,complete_batches:local.complete_batches,complete_journal_files:local.complete_journal_files,complete_publication_observations:local.publications,last_journal_publication:local.last_journal_publication,pending_publisher_files:local.pending_publisher_files});
 state.set(ns+":CompleteRootFailure",failure);
 if(D.progress)D.progress({status:"ROOT_METADATA_REUSE_STOPPED",stage:local.stage,capture:failure.pin,last_journal_publication:local.last_journal_publication,automatic_retry:false});
 throw e;
}finally{state.set(ns+":Freeze:IO",io.audit());state.set(ns+":LastStage",local.stage);}
}
