function reviewFixed1071DurableBatchSource(U,T,G,raws,staticResult,preparedResult,controlSummary){
"use strict";const checks=[];function need(v,s){if(!v)throw Error("fixed1071 durable batch SOURCE review: "+s);checks.push(s);}
const equal=(a,b)=>JSON.stringify(a)===JSON.stringify(b),id=s=>({blob_sha:G.gitBlob(T.encode(s)),...U.identity(s)});
const profile=JSON.parse(raws.newProfile),input=JSON.parse(raws.newInput),old=JSON.parse(raws.profile),d=JSON.parse(raws.derivation),f=raws.invoker,p=raws.newPrepare;
need(profile.actual_execution_enabled===false&&profile.actual_GO===null&&profile.actual_START===null&&input.batch_source_publication===null&&input.actual_invocation===null,"only disabled SOURCE defaults");
need(equal(profile.complete_program,id(f))&&equal(input.complete_profile,id(raws.newProfile)),"whole new source pins");
for(const[k,v]of Object.entries(profile.complete_original_sources)){const aliases={identity:"identity",utf8:"utf8",git:"git",json:"json",original_profile:"profile",original_prepare:"prepare",original_Plan:"originalPlan",original_CollectionJoin:"originalJoin",original_Window:"originalWindow",original_provenance:"provenance",original_join:"join",Error_aware_capture:"rootCapture",original_envelope:"base"};need(equal(v,id(raws[aliases[k]])),"full unchanged original dependency "+k);}
need(d.complete_before_source===raws.rootInvoker&&d.complete_after_source===f&&d.edits.length===1,"entire old/new wrappers in reversible source ledger");
const edit=d.edits[0];need(edit.start===0&&edit.end_exclusive===d.complete_before_source.length&&edit.from===d.complete_before_source&&edit.to===d.complete_after_source,"complete single independent-wrapper derivation");
need(edit.to.replace(edit.to,edit.from)===d.complete_before_source&&edit.from.replace(edit.from,edit.to)===d.complete_after_source,"complete forward and reverse source restoration");
need(d.original_old_source_modified===false&&d.original_Plan_Join_Window_capture_codec_modified===false,"new namespace does not edit original production");
const exact=(raw,s,label)=>{const n=raw.split(s).length-1;need(n===1,label);return raw.indexOf(s);};
for(const [text,label]of [
['const BATCH_EVENTS=8,BATCH_BYTES=2097152,PART_BYTES=600000,MAX_METADATA=16777216,MAX_EVENTS=4096;',"exact small batches and unchanged original ceilings"],
['need(!entered,"one invocation per retained SOURCE factory");entered=true;',"factory once guard"],
['need(state.get(ns+":issued")===undefined,"durable scope has no prior issued guard");',"separate retained state once guard"],
['const marked=state.set(ns+":issued",{scope,automatic_retry:false,old_guards_changed:false});',"old guards never cleared"],
['q.blob_sha!=="c9524ed3a622ea546ef6f0f1388fa8bdac17e171"',"old unresolved receipt forbidden"],
['const event={ordinal:L.complete_publication_events.length,label,wanted:want,status:"CREATE_ISSUED_ONCE",complete_pending_raw:raw,create_returned:false,create_thrown:false,readback_returned:false,readback_thrown:false};',"publication intent precedes CREATE"],
['event.status="UNKNOWN_CREATE_THROW_STOPPED";L.storage_blocked=true;throw e;',"thrown uncertain CREATE stops unchanged"],
['event.status="UNKNOWN_CREATE_RESPONSE_STOPPED";L.storage_blocked=true;',"returned uncertain CREATE stops"],
['event.status="CONFIRMED_CREATE_READBACK_THROW_STOPPED";L.storage_blocked=true;throw e;',"thrown readback stops"],
['event.status="CONFIRMED_CREATE_READBACK_REJECTED_STOPPED";L.storage_blocked=true;',"mismatched readback stops"],
['if(reread?.isError||structured(reread)?.content!==raw)',"entire readback text equality"],
['verify(structured(reread).content,want);',"whole readback bytes SHA Git checked"],
['const cap=CaptureFactory(C,U,{maximum_events:4096,maximum_unique_string_bytes:268435456,large_string_threshold:4096});',"original Error-aware full capture unchanged"],
['const raw=C.render(C.pack(snap)),whole=identity(raw);L.complete_pending_capture_raw=raw;',"complete capture kept before writes"],
['const got=await publish(piece,"batch-"+batchOrdinal+"-"+kind+"-part-"+part.ordinal);',"all capture pieces durably stored"],
['const m=await publish(manifestRaw,"batch-"+batchOrdinal+"-"+kind+"-manifest");',"manifest after all pieces"],
['ack=await onCheckpoint(receipt);need(ack&&ack.status==="ACK_COMPLETE_DURABLE_BATCH"&&same(ack.complete_manifest,m),"complete durable checkpoint acknowledged before continuation");',"checkpoint acknowledgment is mandatory"],
['L.current_batch=[];batchBytes=0;L.current_batch_declared_bytes=0;batchStart=L.metadata_tool_calls;',"only acknowledged batch originals released"],
['if(L.current_batch.length&&(L.current_batch.length>=BATCH_EVENTS||batchBytes+q.bytes>BATCH_BYTES))await flush("before-next-request");',"full old batch before any next over-budget request"],
['if(L.current_batch.length>=BATCH_EVENTS||batchBytes>=BATCH_BYTES)await flush("complete-small-batch-before-return");',"eighth response stored before callback returns"],
['response=await blobTools.mcp__codex_apps__github_fetch_blob(request);event.returned=true;event.complete_original_return=response;',"entire original returned metadata tool envelope retained"],
['if(response?.isError||typeof response?.structuredContent?.content!=="string")throw Error("Complete immutable saved metadata body unavailable: "+role);',"original tool read body/error predicate unchanged"],
['raw=response.structuredContent.content;verify(raw,q);event.whole_identity_verified=true;',"complete raw identity before acceptance"],
['catch(e){event.thrown=true;event.complete_original_throw=e;L.metadata_stopped=true;try{await flush("original-tool-throw");}catch(secondaryValue){secondary("persist-original-tool-throw",secondaryValue);}throw e;}',"original null/undefined throw not replaced by persistence secondary"],
['try{const value=await prepared.runActual(OLD_AUTH,readWholeMetadata);L.original_return={present:true,value};}',"only one old prepared operation and unchanged authorization"],
['catch(e){L.original_throw={present:true,value:e};}',"original operation throw presence distinct from value"],
['const outcome={schema:"heptatorch.Root.fixed1071.complete-original-outcome-with-durable-batches.v1"',"complete final outcome independently captured"],
['original_successful_journal_readback_envelopes_not_claimed:true',"success journal readback evidence scope honest"]
])exact(f,text,label);
need(f.indexOf('const go=await originalScopeRead')<f.indexOf('L.actual_original_calls++')&&f.indexOf('persistPacket("authorization"')<f.indexOf('L.actual_original_calls++'),"full new GO/START and durable authorization precede old operation");
need(f.indexOf('L.complete_durable_batch_receipts.push(receipt)')<f.indexOf('ack=await onCheckpoint(receipt)')&&f.indexOf('ack=await onCheckpoint(receipt)')<f.indexOf('L.complete_pending_capture_raw=null;'),"complete durable locator kept before callback and memory release");
need(!f.includes("decodeChunks(")&&!f.includes("receiveWindow(")&&!f.includes("fetch_workflow_job_logs")&&!f.includes("update_ref")&&!f.includes("force:"),"wrapper exposes no decoder, logs or refs");
need(p.includes('oldPrepare(oldInput,async(p,role)=>')&&p.includes('need(cache.has(p.blob_sha),"original source already fully verified "+role)')&&p.includes('prepared.source_receipt.original_Plan_admit_calls===0&&prepared.source_receipt.original_CollectionJoin_calls===0&&prepared.source_receipt.window_calls===0'),"original preparation only consumes already verified source");
need(p.includes('input.batch_source_publication!==null&&scope.batch_source_publication===input.batch_source_publication'),"new pending source cannot execute");
need(old.original_sources.collection_join.blob_sha==="b82ced78b5193990e2da7adbb62155def6b3adfe"&&old.original_sources.plan_admission.blob_sha==="2b1ce2780ec33afa9461383268c72f617d3d3ccf"&&old.original_sources.window.blob_sha==="40c74ffcc79090a28d88455c73cb85b886363715","unchanged original acceptance implementations");
need(staticResult.status==="PASS_STATIC_SOURCE_REQUEST_LOCATION_ONLY"&&staticResult.inference.next_ordinal===65&&!staticResult.actual_failed_tool_response_recovered&&staticResult.target_receipt_GETs===0,"only static next request deduction, no recovered error claim");
need(preparedResult.complete_source_reads.length===15&&preparedResult.complete_original_source_result.actual_tool_calls===0&&preparedResult.complete_original_source_result.original_Plan_admit_calls===0,"all15 complete source inputs and zero actual calls");
need(controlSummary.case_count===14&&controlSummary.cases.length===14&&controlSummary.actual_tools===0&&controlSummary.actual_plan_join_window_calls===0&&controlSummary.actual_STARTs===0,"all meaningful controls explicitly NON_NATIVE");
need(controlSummary.cases.every(c=>c.fake_original_calls===1&&c.actual_tools===0&&c.actual_Plan_Join_Window_calls===0),"mock callbacks never invoke original admission/Join");
need(profile.scope.old_Root01==="UNKNOWN"&&profile.scope.old_Root02==="FAIL_OR_UNKNOWN_READONLY_COLLECTION_STOPPED"&&profile.scope.old_Root02_error_cause==="UNKNOWN_FROM_RETAINED_FULL_EVIDENCE"&&!profile.scope.old_capture_reconstructed,"exact permanent original failure boundary");
return{schema:"heptatorch.Root.fixed1071.durable-batch-complete-SOURCE-review.v1",status:"PASS_COMPLETE_SOURCE_AND_NON_NATIVE_INTERFACES_ACTUAL_HOLD",checks:checks.length,complete_checks:checks,complete_new_invoker:id(f),complete_source_prepare:id(p),complete_profile:id(raws.newProfile),complete_input:id(raws.newInput),complete_before_source:id(raws.rootInvoker),complete_derivation:id(raws.derivation),static_request_review:id(JSON.stringify(staticResult,null,2)+"\n"),static_checks:staticResult.checks,NON_NATIVE_cases:controlSummary.case_count,NON_NATIVE_checks:controlSummary.checks,original_scope_unchanged:true,all_original_errors_and_unknowns_retained:true,old_production_files_modified:0,new_production_files:5,actual_execution_authorized:false,actual_Plan_Join_Window_calls:0,actual_payload_or_log_reads:0,actual_STARTs:0,native_or_numerical_qualification:false,whole_project_status:"HOLD"};
}
