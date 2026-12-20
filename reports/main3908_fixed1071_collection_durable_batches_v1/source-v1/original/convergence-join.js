function createMain3908Fixed1071CollectionConvergence(U,UTF8,Git,parseJSON,Plan,OriginalJoin,Provenance,profile){
"use strict";
const eq=Plan.equal,bare=Provenance.bare,same=Provenance.samePin;
let claimed=false,terminal=null,originalThrow,hasOriginalThrow=false,completeReturnRaw=null;
const events=[],checks=[],verified=new Map(),allowed=new Map(),cache=new Map(),denied=new Set(["c9524ed3a622ea546ef6f0f1388fa8bdac17e171"]);
let pendingRaw=null,activeRead=null,planCalls=0,joinCalls=0,partChecks=0,fileChecks=0,metadataBytes=0;
function need(v,s){if(!v)throw Error("fixed1071 preserved collection: "+s);checks.push(s);}
function pin(p){need(p&&/^[0-9a-f]{40}$/.test(p.blob_sha)&&Number.isSafeInteger(p.bytes)&&p.bytes>=0&&p.bytes<=16777216&&/^[0-9a-f]{64}$/.test(p.sha256),"complete bounded immutable metadata pin");return bare(p);}
function permit(p,role){const q=pin(p);need(!denied.has(q.blob_sha),"payload or unresolved original object is not metadata "+role);const old=allowed.get(q.blob_sha);need(!old||same(old.pin,q),"same complete identity for repeated metadata");if(old){if(!old.roles.includes(role))old.roles.push(role);}else allowed.set(q.blob_sha,{pin:q,roles:[role]});return q;}
function lossless(raw,label){const p=parseJSON(raw);need(p.stats.complete_parse&&p.stats.duplicate_keys_rejected&&p.stats.all_unsafe_numeric_lexemes_preserved,"complete lossless metadata "+label);return p.value;}
function pending(){return{schema:"heptatorch.main3908.fixed1071.collection-convergence-pending.v1",status:"HOLD_ROOT_SOURCE_PUBLICATION_AND_EXPLICIT_SAVED_METADATA_JOIN",complete_plan:profile.complete_plan_inputs.plan,complete_fixed_terminal_pins:profile.complete_terminal_pins,original_window0_status:"FAIL_ORIGINAL_WINDOW_RECEPTION_STOPPED",original_window10_status:"UNKNOWN",original_window13_status:"FAIL_ORIGINAL_WINDOW_RECEPTION_STOPPED",actual_join_calls:joinCalls,actual_payload_reads:0,original_window_calls:0,original_archive_or_stream_decodes:0,native_or_Torch_executed:false,full_application_qualified:false};}
async function review(input,readWholeMetadata){
 need(input&&input.schema==="heptatorch.main3908.fixed1071.collection-convergence-invocation.v1"&&input.authorization==="ROOT_REVIEWED_FIXED1071_PRESERVED_COLLECTION_BYTES_ONLY_V1"&&input.mode==="join-saved-metadata-only","explicit saved-metadata-only join authorization");
 need(typeof readWholeMetadata==="function"&&/^[0-9a-f]{40}$/.test(input.source_publication)&&same(input.complete_profile,profile.self_pin),"published exact reviewed profile");
 need(!claimed,"one collection review per prepared function object");claimed=true;
 terminal={status:"STARTED_NEW_READONLY_COLLECTION_JOIN",source_publication:input.source_publication,complete_profile:bare(input.complete_profile)};
 async function get(p,role,keep=false){
  const q=pin(p),ap=allowed.get(q.blob_sha);need(ap&&same(ap.pin,q)&&!denied.has(q.blob_sha),"read only predeclared complete metadata "+role);
  need(events.length<4096,"bounded complete metadata event ledger");
  const event={ordinal:events.length,role,pin:q,status:"READ_DISPATCHED_ONCE"};events.push(event);
  if(cache.has(q.blob_sha)){event.status="REUSED_ENTIRE_PREVERIFIED_METADATA";return cache.get(q.blob_sha);}
  activeRead=event;
  let raw;
  try{raw=await readWholeMetadata(q,role);}catch(e){hasOriginalThrow=true;originalThrow=e;event.status="CALLBACK_THROW";throw e;}
  pendingRaw=raw;
  need(typeof raw==="string","complete metadata UTF8 text "+role);
  const id=U.identity(raw);
  need(id.bytes===q.bytes&&id.sha256===q.sha256&&Git.gitBlob(UTF8.encode(raw))===q.blob_sha,"whole metadata byte/SHA/Git identity "+role);
  lossless(raw,role);
  event.status="PASS_ENTIRE_METADATA_BYTES";metadataBytes+=q.bytes;
  verified.set(q.blob_sha,{pin:q,first_role:verified.get(q.blob_sha)?.first_role??role,last_role:role});
  if(keep)cache.set(q.blob_sha,raw);
  pendingRaw=null;activeRead=null;
  return raw;
 }
 try{
  need(profile.schema==="heptatorch.main3908.fixed1071.collection-convergence-profile.v1"&&profile.complete_terminal_pins.length===16&&profile.expected.original_files===1071&&profile.expected.recovery_proof_files===15&&profile.expected.total_parts===1333,"fixed full16/1071/15/1333 scope");
  const admission={complete_raw:{},complete_identities:{}};
  for(const[name,p]of Object.entries(profile.complete_plan_inputs)){permit(p,"original-plan/"+name);admission.complete_raw[name]=await get(p,"original-plan/"+name);admission.complete_identities[name]={bytes:p.bytes,sha256:p.sha256};}
  const token=Plan.admit(admission);planCalls++;admission.complete_raw=null;
  const d=Plan.data(token),t=[],windows=[],histories={};
  need(eq(d.pins.plan,{bytes:profile.complete_plan_inputs.plan.bytes,sha256:profile.complete_plan_inputs.plan.sha256}),"original Plan token identity");
  for(let n=0;n<16;n++){const p=permit(profile.complete_terminal_pins[n],"terminal/"+n);t[n]=lossless(await get(p,"terminal/"+n,true),"terminal/"+n);
   need(t[n].schema==="heptatorch.main3908.fixed1071.actual-window-terminal.v1"&&t[n].status==="PASS_COMPLETE_ORIGINAL_WINDOW_AND_FINISHED_FILE_BYTES_ONLY"&&t[n].window===n&&eq(t[n].complete_data_plan,d.pins.plan),"unchanged genuine byte-completion terminal "+n);
   for(const k of ["originalZIP_or_TAR_redecoded","native_or_Torch_executed","numerical_semantics_checked","full_application_qualified"])need(t[n][k]===false,"terminal byte-only scope "+n+" "+k);
   permit(t[n].complete_window_result,"window/"+n);
   windows[n]=lossless(await get(t[n].complete_window_result,"window/"+n,true),"window/"+n);
   const w=windows[n],pwin=d.plan.complete_windows[n];
   need(w.schema==="heptatorch.main3908.fixed1071.actual-window-host.v1"&&w.status==="PASS_COMPLETE_WINDOW_ORIGINAL_PART_BYTES_ONLY"&&w.window===n&&w.all_parts_persisted===true&&eq(w.complete_parts.map(r=>r.ordinal),pwin.complete_part_ordinals),"complete original saved window population "+n);
   need(w.complete_encoded_characters<=4194304&&w.complete_raw_bytes_including_index_and_proof<=67108864&&w.original16MiB_global_predicate_passed===false&&w.original_failure_reclassified===false&&w.native_or_Torch_executed===false&&w.application_qualified===false,"unchanged original window caps and failure scope "+n);
   need(eq(t[n].complete_part_indexes.map(r=>r.ordinal),pwin.complete_part_ordinals)&&t[n].original_part_count===pwin.complete_part_ordinals.length,"all fixed durable indexes "+n);
   for(const r of w.complete_parts)denied.add(r.complete_canonical_base64_blob.blob_sha);
   for(const row of t[n].complete_part_indexes)permit(row.complete_index,"part-index/"+row.ordinal);
   for(const row of t[n].complete_finished_files)permit(row.complete_receipt,"file-receipt/"+row.ordinal);
   permit(t[n].complete_start,"window-START/"+n);
   const start=lossless(await get(t[n].complete_start,"window-START/"+n,true),"window-START/"+n);
   if(n!==10&&n!==13)need(start.schema==="heptatorch.main3908.fixed1071.actual-window-START.v1"&&start.status==="START"&&start.window===n&&start.actual_run===50555634386&&eq(start.complete_input_identity,t[n].complete_input_identity),"each exact original START/input "+n);
   const o=t[n].complete_official_originals;
   need(o&&eq(Object.keys(o).sort(),["artifacts","jobs","log","run"]),"each complete original official tuple "+n);
   denied.add(o.log.blob_sha);
   for(const role of ["run","jobs","artifacts"])permit(o[role],"official/"+n+"/"+role);
  }
  for(const name of ["w0","w10","w13"]){
   const pins=profile.histories[name],h={pins};histories[name]=h;
   for(const[role,p]of Object.entries(pins)){permit(p,"preserved/"+name+"/"+role);h[role]=lossless(await get(p,"preserved/"+name+"/"+role,true),"preserved/"+name+"/"+role);}
  }
  const preserved=[
   Provenance.validate0(t[0],histories.w0,need),
   Provenance.validate10(t[10],windows[10],histories.w10,need),
   Provenance.validate13(t[13],histories.w13,need)
  ];
  const jobs=[155998393412,155998393432,155998393565,155998393466,155998393560,155998393434,155998393410,155998393384,155998393470,155998393490,155998393416,155998393446,155998394797,155998395309,155998394994,155998394974];
  const stepNames=["Set up job","Checkout exact complete fixed1071 streaming receiver","Admit all complete source files and exact CPython before any original bytes","Check the same complete fixed source and original selection","Download exactly the prepared artifact ID from this run","Validate all handoff bytes and emit this full bounded original window","Retain complete failure metadata without repeating successful original windows","Always preserve complete delivery and failure evidence","Post Checkout exact complete fixed1071 streaming receiver","Complete job"];
  const officialRows=[];
  for(let n=0;n<16;n++){
   const o=t[n].complete_official_originals,run=lossless(await get(o.run,"official/"+n+"/run"),"run"),all=lossless(await get(o.jobs,"official/"+n+"/jobs"),"jobs"),arts=lossless(await get(o.artifacts,"official/"+n+"/artifacts"),"artifacts");
   need(run.id===50555634386&&run.run_attempt===1&&run.head_sha==="a7453c6b8938297a9565c2a8e888c967635c18e2"&&run.workflow_id===460868530&&run.path===".github/workflows/hia-main3908-original48-streaming-receive.yml"&&run.event==="push","same original producer tuple in each own snapshot "+n);
   need(all.total_count===all.jobs.length&&all.jobs.length===17,"each complete own jobs snapshot "+n);
   const js=all.jobs.filter(j=>j.id===jobs[n]);need(js.length===1,"fixed unique producer job "+n);const j=js[0];
   need(j.name==="deliver ("+n+")"&&j.run_id===run.id&&j.run_attempt===1&&j.head_sha===run.head_sha&&j.status==="completed"&&j.conclusion==="success"&&eq(j.steps.map(s=>s.name),stepNames)&&j.steps.every((s,i)=>s.status==="completed"&&s.conclusion===(i===6?"skipped":"success")&&Number.isSafeInteger(s.number)&&(i===0||s.number>j.steps[i-1].number)),"all10 source-owned job steps in its own original snapshot "+n);
   need(arts.total_count===arts.artifacts.length&&arts.total_count<=100,"complete own artifact snapshot "+n);
   const aa=arts.artifacts.filter(a=>a.id===17337107491);need(aa.length===1,"fixed original handoff artifact "+n);const a=aa[0];
   need(a.name==="hia-main3908-original48-streaming-handoff-50555634386-1"&&a.size_in_bytes===65963053&&a.digest==="sha256:1dc5839833c3fee702d9cc6373f7bf1c3faa74d0a707fc559cfd34e81c6c7bb7"&&a.expired===false&&a.workflow_run.id===run.id&&a.workflow_run.head_sha===run.head_sha,"complete exact handoff identity "+n);
   need(windows[n].actual_job===j.id&&eq(windows[n].complete_official_input_identities,Object.fromEntries(Object.entries(o).map(([k,p])=>[k,{bytes:p.bytes,sha256:p.sha256}]))),"each saved window and its own official/log identities "+n);
   officialRows.push({window:n,complete_original_officials:o,job:j.id,source_snapshot_run_status:run.status,own_snapshot_checked:true});
  }
  const partRecords=new Map(),indexRows=[];
  for(let n=0;n<16;n++){
   const t0=t[n],w=windows[n];
   for(let i=0;i<w.complete_parts.length;i++){
    const part=w.complete_parts[i],e=d.plan.complete_parts[part.ordinal],ref=t0.complete_part_indexes[i],index=lossless(await get(ref.complete_index,"part-index/"+part.ordinal),"part-index/"+part.ordinal);
    need(!partRecords.has(part.ordinal)&&part.file_ordinal===e.file_ordinal&&part.part_index===e.part_index&&part.window===e.window&&part.start===e.start&&part.end_exclusive===e.end_exclusive&&part.member===e.member&&part.role===e.role&&eq(part.raw_identity,e.raw_identity),"every unique complete original plan interval "+part.ordinal);
    need(index.schema==="heptatorch.main3908.fixed1071.complete-part-index.v1"&&index.original_run===50555634386&&eq(index.complete_data_plan,d.pins.plan)&&eq(index.complete_part,part)&&index.all_original_byte_hashes_and_roundtrip_verified===true&&index.native_or_application_qualified===false,"entire durable per-part index "+part.ordinal);
    const expectedStart=n===13?histories.w13.pins.old_start:n===10&&part.ordinal<=1018?histories.w10.pins.old_start:t0.complete_start;
    need(same(index.complete_start,expectedStart),"each part retains its own exact original or independent START "+part.ordinal);
    if(n===10&&part.ordinal>=1019){const q=index.independent_continuation;need(q&&same(q.complete_GO,histories.w10.pins.GO)&&same(q.complete_old_START,histories.w10.pins.old_start)&&same(q.complete_readonly_recovery,histories.w10.pins.readonly)&&q.original_execution_status==="UNKNOWN"&&q.original_executor_completed===false,"four new W10 indexes retain independent provenance "+part.ordinal);}
    const tp=part.complete_original_transport;
    need(tp.member===e.member&&tp.role===e.role&&eq(tp.complete_identity,e.raw_identity)&&eq(tp.compressed_identity,e.compressed_identity)&&tp.chunks===e.chunk_count&&tp.original_chunk_characters===16384&&tp.producer_chunk_text_hash_and_roundtrip_fields_present===true&&tp.complete_original_chunk_fields_verified===true&&tp.complete_base64_and_deflate_extent_verified===true&&tp.Adler32_verified===true&&tp.whole_compressed_and_raw_SHA256_verified===true,"complete original12-field transport receipt "+part.ordinal);
    need(part.complete_canonical_base64_identity.bytes===4*Math.ceil(e.raw_identity.bytes/3)&&part.complete_canonical_base64_identity.bytes<=900000&&eq(part.complete_canonical_base64_identity,{bytes:part.complete_canonical_base64_blob.bytes,sha256:part.complete_canonical_base64_blob.sha256})&&part.complete_canonical_base64_blob.complete_remote_readback_verified===true,"entire saved canonical identity without reading payload "+part.ordinal);
    partRecords.set(part.ordinal,part);indexRows.push(ref);partChecks++;
   }
  }
  need(partRecords.size===1333&&partChecks===1333,"all1333 original and proof part records individually checked");
  const bindingBySHA=new Map();
  for(const terminal of t)for(const f of terminal.complete_finished_files){need(!bindingBySHA.has(f.complete_receipt.blob_sha),"unique whole-file receipt identity");bindingBySHA.set(f.complete_receipt.blob_sha,f);}
  need(bindingBySHA.size===1086,"all1086 whole-file metadata identities");
  const logicalNewReceipts=[];
  const readonlyPublication={read:async p=>{
   const q=pin(p),row=allowed.get(q.blob_sha);need(row&&same(row.pin,q),"unchanged original Join may read only declared metadata");
   const raw=await get(q,"unchanged-original-Join/"+q.blob_sha);
   const binding=bindingBySHA.get(q.blob_sha);
   if(binding){const receipt=lossless(raw,"entire original whole receipt "+binding.ordinal);
    if(binding.ordinal>=913&&binding.ordinal<=933){const logical=Provenance.validate13File(receipt,t[13],need);logicalNewReceipts.push({ordinal:binding.ordinal,complete_new_receipt:q,complete_original_logical_identity:logical,original_logical_blob_created:false});}
    fileChecks++;
   }
   return raw;
  }};
  const original=OriginalJoin(U,parseJSON,Plan,readonlyPublication);joinCalls++;
  const result=await original.join(token,profile.complete_terminal_pins);
  need(result.status==="PASS_ALL_1071_ORIGINALS_AND_15_RECOVERY_PROOFS_BYTES_ONLY"&&result.original_files===1071&&result.recovery_proof_files===15&&result.original_parts===1301&&result.recovery_proof_parts===32&&result.original_bytes===231463063&&result.recovery_proof_bytes===12126006&&result.priority_case_files===672&&result.priority_case_bytes===58477200&&result.all_windows_and_full_files_complete===true&&fileChecks===1086&&logicalNewReceipts.length===21,"entire unchanged original Join returned all obligations");
  for(const k of ["original16MiB_global_predicate_passed","original64MiB_global_predicate_passed","original4MiB_global_predicate_passed","original_failure_reclassified","numerical_semantics_checked","full_native_or_application_qualification"])need(result[k]===false,"original global refusals retained "+k);
  const out={schema:"heptatorch.main3908.fixed1071.preserved-complete-collection-join.v1",status:"PASS_ALL_FIXED_ORIGINAL_BYTES_WITH_PRESERVED_FAILED_AND_UNKNOWN_EXECUTIONS",complete_profile:bare(input.complete_profile),source_publication:input.source_publication,complete_unchanged_CollectionJoin_source:profile.original_sources.collection_join,complete_unchanged_Plan_source:profile.original_sources.plan_admission,complete_original_Join_result:result,complete_preserved_execution_histories:preserved,complete_original_official_sources:officialRows,complete_part_index_bindings:indexRows,complete_new_W13_logical_receipts:logicalNewReceipts,checks:checks.length,complete_checks:checks,complete_metadata_reads:events,unique_verified_metadata:verified.size,complete_metadata_bytes_read:metadataBytes,complete_return_captured_before_external_IO:true,actual_original_Join_calls:joinCalls,original_Plan_admission_calls:planCalls,complete_part_index_checks:partChecks,complete_whole_file_checks:fileChecks,original_window0_failure_reclassified:false,original_window10_execution_status:"UNKNOWN",original_window13_execution_status:"FAIL_ORIGINAL_WINDOW_RECEPTION_STOPPED",historical_W10_readonly_stream_calls:30,prior_W10_independent_stream_calls:4,current_original_log_or_payload_reads:0,current_stream_or_archive_decodes:0,current_original_window_calls:0,current_Git_CREATES:0,refs_written:false,numerical_semantics_checked:false,native_or_Torch_executed:false,full_application_qualified:false,whole_project_status:"HOLD"};
  completeReturnRaw=JSON.stringify(out)+"\n";terminal={status:out.status,complete_return_identity:{blob_sha:Git.gitBlob(UTF8.encode(completeReturnRaw)),...U.identity(completeReturnRaw)},checks:checks.length,metadata_reads:events.length};return out;
 }catch(e){hasOriginalThrow=true;originalThrow=e;terminal={status:"FAIL_OR_UNKNOWN_READONLY_COLLECTION_STOPPED",completed_part_index_checks:partChecks,completed_whole_file_checks:fileChecks,original_Join_calls:joinCalls,automatic_retry:false};throw e;}
}
function snapshot(){return{schema:"heptatorch.main3908.fixed1071.collection-convergence-local-capture.v1",claimed,terminal,complete_checks:checks.slice(),complete_metadata_events:events.slice(),complete_pending_unverified_raw:pendingRaw,complete_active_read:activeRead,original_throw_present:hasOriginalThrow,original_throw:originalThrow,complete_return_raw:completeReturnRaw,old_W10_status:"UNKNOWN",old_W0_and_W13_failures_preserved:true,original_payload_reads:0,decoder_calls:0,Git_CREATES:0,ref_writes:0};}
return{pending,review,snapshot,getOriginalThrow:()=>({threw:hasOriginalThrow,value:originalThrow}),getCompleteReturnRaw:()=>completeReturnRaw};
}
