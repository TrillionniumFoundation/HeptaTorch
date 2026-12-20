function createMain3908Windows14And15Source(U,UTF8,Git,parseJSON){
"use strict";
const pin=p=>({blob_sha:p.blob_sha,bytes:p.bytes,sha256:p.sha256}),id=p=>({bytes:p.bytes,sha256:p.sha256});
const tuple={run:50555634386,head:"a7453c6b8938297a9565c2a8e888c967635c18e2",workflow:460868530,attempt:1};
function context(read){
 const checks=[],reads=[],cache=new Map();function need(v,m){if(!v)throw Error("W14/W15 SOURCE: "+m);checks.push(m);}
 async function get(p,role){need(p&&/^[0-9a-f]{40}$/.test(p.blob_sha)&&Number.isSafeInteger(p.bytes)&&p.bytes>=0&&p.bytes<=3145728&&/^[0-9a-f]{64}$/.test(p.sha256),"complete bounded SOURCE or metadata pin "+role);if(cache.has(p.blob_sha)){const old=cache.get(p.blob_sha);need(old.pin.bytes===p.bytes&&old.pin.sha256===p.sha256,"one complete identity "+role);return old.raw;}const raw=await read(p);need(typeof raw==="string"&&U.identity(raw).bytes===p.bytes&&U.identity(raw).sha256===p.sha256&&Git.gitBlob(UTF8.encode(raw))===p.blob_sha,"whole exact text "+role);cache.set(p.blob_sha,{raw,pin:pin(p)});reads.push({role,...pin(p)});return raw;}
 function value(raw,role){const p=parseJSON(raw);need(p.stats.complete_parse&&p.stats.duplicate_keys_rejected&&p.stats.all_unsafe_numeric_lexemes_preserved,"complete lossless metadata "+role);return p.value;}
 return{need,get,value,checks,reads};
}
function metadataChecker(windowRaw,eq,need){
 const prefix=windowRaw.indexOf('const jobsByWindow='),endPrefix=windowRaw.indexOf(";\n",prefix),start=windowRaw.indexOf(' need(run.id===50555634386'),end=windowRaw.indexOf(' const all=transport.records(log)',start);
 need(prefix>=0&&endPrefix>prefix&&start===1555&&end===3820,"exact original metadata-only source boundaries");
 const declaration=windowRaw.slice(prefix,endPrefix+1),body=windowRaw.slice(start,end);
 need(body.length===2265&&!body.includes("decodeChunks")&&!body.includes("transport.records"),"no original log or codec expression in exact metadata block");
 const original=new Function("run","jobs","artifacts","n","eq","need",declaration+"\n"+body+"\nreturn {job,artifact};");
 function check(run,jobs,artifacts,n){
  const r=original(run,jobs,artifacts,n,eq,need);
  need(run.head_branch==="hia/continuation-20261215"&&new Set(jobs.jobs.map(x=>x.id)).size===jobs.jobs.length&&new Set(artifacts.artifacts.map(x=>x.id)).size===artifacts.artifacts.length,"complete unique original metadata and branch "+n);
  const expected=n===14?{id:17371821230,bytes:56010,sha256:"7cace4e7a1e1cc6363630a3120afc85f4a21bb8ee55f0f3b4ef2f4726d3d627b"}:{id:17372291010,bytes:56345,sha256:"550d53d6ea37d21485301ba1d95178ea9d6ca20a56bfba7d5f16db1054452a8c"};
  need(n===14||n===15,"only fixed W14 or W15 producer metadata");
  const found=artifacts.artifacts.filter(a=>a.id===expected.id);need(found.length===1,"one actual fixed window artifact "+n);const a=found[0];
  need(a.name==="hia-main3908-original48-streaming-window-"+n+"-50555634386-1"&&a.size_in_bytes===expected.bytes&&a.digest==="sha256:"+expected.sha256&&a.expired===false&&a.workflow_run.id===tuple.run&&a.workflow_run.head_sha===tuple.head&&a.workflow_run.head_branch===run.head_branch,"complete fixed output artifact "+n);
  return{complete_job:r.job,complete_handoff:r.artifact,complete_window_artifact:a,run_status:run.status,run_conclusion:run.conclusion,total_jobs:jobs.total_count,total_artifacts:artifacts.total_count};
 }
 return{check,complete_original_metadata_block:{character_start:start,character_end:end,complete_body:body,complete_jobs_declaration:declaration,whole_source_identity:U.identity(windowRaw)}};
}
function executorBare(raw,eq,need){
 let calls=0;const deny=()=>{calls++;throw Error("SOURCE-only capabilities must not execute");};
 const E=new Function(raw+";return createMain3908Fixed1071ActualExecutor;")()(U,parseJSON,{equal:eq,data:deny},{receiveWindow:deny,finalizeFile:deny},{read:deny,publish:deny,snapshot:deny},deny,deny);
 return{bare:E.bare,noActual:()=>need(calls===0,"only original pure bare() was called")};
}
function editField(raw,oldText,newText,label,eq,need){
 const at=raw.indexOf(oldText);need(at>=0&&raw.indexOf(oldText,at+1)<0,"one exact full edit "+label);
 const after=raw.slice(0,at)+newText+raw.slice(at+oldText.length),reverse=after.slice(0,at)+oldText+after.slice(at+newText.length);
 need(reverse===raw,"complete reverse "+label);
 return{after,edit:{label,character_offset:at,before:oldText,after:newText,complete_before:U.identity(raw),complete_after:U.identity(after),whole_forward_reverse_equal:true}};
}
function partMatches(r,p,eq,need,label){
 for(const k of ["ordinal","file_ordinal","part_index","window","start","end_exclusive","member","role","raw_identity"])need(eq(r[k],p[k]),label+"/"+k);
 const t=r.complete_original_transport;need(t&&t.member===p.member&&t.role===p.role&&eq(t.complete_identity,p.raw_identity)&&eq(t.compressed_identity,p.compressed_identity)&&t.chunks===p.chunk_count&&t.original_chunk_characters===16384&&t.complete_original_chunk_fields_verified===true&&t.whole_compressed_and_raw_SHA256_verified===true,label+" complete original transport metadata");
 need(r.complete_canonical_base64_blob&&r.complete_canonical_base64_identity&&eq(id(r.complete_canonical_base64_blob),r.complete_canonical_base64_identity)&&r.complete_canonical_base64_identity.bytes===4*Math.ceil(p.raw_identity.bytes/3)&&r.complete_canonical_base64_identity.bytes<=900000,label+" canonical saved identity metadata, no body read");
}
async function prepare(input,readBlobRaw){
 const C=context(readBlobRaw),{need,get,value,checks,reads}=C;
 need(input.schema==="heptatorch.main3908.fixed1071.windows14and15.source-input.v1"&&input.source_only===true&&input.W13_continuation_parent===null&&input.W14_actual_parent===null&&input.actual_logs["14"]===null&&input.actual_logs["15"]===null,"both original logs, real continuation terminal and actual parent bindings remain absent");
 need(input.original_plan.blob_sha==="28a2e6593cf8b142515b2807308ed8d767c56275"&&input.original_profile.blob_sha==="a636b0411235bbf580bd80773c77b1f3bfa35af4"&&input.original_loader.blob_sha==="62cd382bc8ecc14f78ff9cefc76409fb210bf909"&&input.fixed_table.blob_sha==="e5c0d6f7988ce8fcd77c9523c0e3622f0f818997","unchanged fixed original Plan/profile/23-input loader/future table");
 const sources={};for(const[k,p]of Object.entries(input.original_sources))sources[k]=await get(p,"unchanged-source-"+k);
 const Plan=new Function(sources.plan_admission+";return createMain3908Fixed1071PlanAdmission;")()(U,parseJSON),eq=Plan.equal;
 const plan=value(await get(input.original_plan,"original-Plan"),"Plan"),profile=value(await get(input.original_profile,"original-profile"),"profile"),table=value(await get(input.fixed_table,"fixed-window-table"),"table"),collection=value(await get(input.original_collection,"original-collection"),"collection");
 need(Object.keys(input.original_sources).length===12&&eq(profile.complete_sources,input.original_sources)&&eq(table.all12_original_sources,input.original_sources)&&eq(profile.limits,table.unchanged_limits)&&eq(pin(input.original_loader),pin(table.complete_unchanged_loader)),"all12 original sources, unchanged loader and complete original limits");
 await get(input.original_loader,"unchanged-loader-source-never-called");
 const oldFactory=await get(input.previous_factory,"entire-reviewed-W13-factory"),oldReady=value(await get(input.previous_SOURCE_Ready,"entire-original-W13-SOURCE-Ready"),"W13-Ready");
 need(input.previous_factory.blob_sha==="e30e5021d5c4484d71250f6277e97c0e95488bd5"&&eq(pin(oldReady.source_factory.pin),pin(input.previous_factory))&&oldFactory.startsWith("function createMain3908Window13Source("),"precise reviewed W13 SOURCE factory provenance");
 const futureProgram=await get(input.fixed_table_program,"entire-original-future-table-program");
 need(input.fixed_table_program.blob_sha==="3375834c3ff7838eb332fadaae1b15c4c04b7dda"&&futureProgram.includes("async function prepareMain3908W12To15SourceTable(")&&table.status==="SOURCE_PLAN_ONLY_ALL_FOUR_PRODUCERS_QUEUED_IN_SAVED_SNAPSHOT","old queued SOURCE table and its entire program preserved as history");
 need(eq(pin(input.original_plan),pin(table.complete_original_plan))&&eq(pin(input.original_collection),pin(table.complete_original_collection))&&eq(collection.complete_windows.map(w=>w.window),Array.from({length:16},(_,i)=>i)),"exact original Plan/collection identities and all16 windows");
 need(plan.complete_original_files===1071&&plan.complete_current_proof_files===15&&plan.complete_parts.length===1333&&plan.complete_windows.length===16&&plan.complete_files.length===1086&&plan.original16MiB_global_predicate_passed===false&&plan.original64MiB_global_selected_predicate_passed===false&&plan.runtime_or_application_qualified===false,"original1071+15/1333 and both historical global refusals retained");
 const evidence=value(await get(input.complete_official_evidence,"complete-Root-final-producer-evidence"),"Root-evidence");
 need(input.complete_official_evidence.blob_sha==="80801492bec01faff3bc97ee760b733634a53941"&&evidence.status==="PASS_BOTH_ORIGINAL_W14_W15_PRODUCERS_HOST_PENDING"&&evidence.original_run===tuple.run&&evidence.source_head===tuple.head&&evidence.attempt===tuple.attempt&&evidence.actual_W14_started===false&&evidence.actual_W15_started===false&&evidence.old_W13_failure_unchanged===true&&evidence.original_W14_job_log_API_calls===0&&evidence.original_W15_job_log_API_calls===0,"actual producer success remains distinct from unstarted host reception");
 const official={},fullOfficial={};
 for(const role of ["run","jobs","artifacts"]){
  const p=input.official[role],e=evidence.complete_official.find(x=>x.role===role);
  need(!!e&&eq(pin(e.complete_raw),pin(p.raw))&&eq(pin(e.complete_tool_capture),pin(p.complete_API_response)),"exact Root raw and complete response pins "+role);
  const raw=await get(p.raw,"new-complete-official-"+role),response=value(await get(p.complete_API_response,"new-complete-API-capture-"+role),"API-capture-"+role),captured=response.complete_value;
  const expectedURL="https://api.github.com/repos/TrillionniumFoundation/HeptaTorch/actions/runs/50555634386"+(role==="run"?"":"/"+role+"?per_page=100&page=1");
  need(response.schema==="heptatorch.main3908.dptr-inline.lossless-capture-envelope.v1"&&response.all_binary_bytes_preserved===true&&response.unsafe_integer_lexemes_coerced_to_Number===false&&eq(response.binary_fields,[])&&eq(response.scalar_fields,[])&&captured.request.url===expectedURL&&captured.complete_original_response?.isError===false&&captured.complete_original_response?.structuredContent?.content===raw,"whole exact original response envelope and URL "+role);
  official[role]=value(raw,"new-official-"+role);fullOfficial[role]={raw:pin(p.raw),complete_API_response:pin(p.complete_API_response),request_url:expectedURL,complete_original_value:official[role]};
 }
 need(official.run.status==="completed"&&official.run.conclusion==="success"&&official.jobs.total_count===17&&official.artifacts.total_count===18,"complete final17-job18-artifact snapshot; no fabricated atomicity");
 const checker=metadataChecker(sources.window,eq,need),officialPins={run:pin(input.official.run.raw),jobs:pin(input.official.jobs.raw),artifacts:pin(input.official.artifacts.raw),log:null};
 const before=await get(input.previous_W13_loader_template,"complete-original-five-prior-W13-SOURCE-template"),old=value(before,"old-W13-template");
 need(old.schema==="heptatorch.main3908.fixed1071.host-loader-input.v1"&&old.window_input.window===13&&old.window_input.complete_official_pins.log===null&&!Object.hasOwn(old.window_input,"execution_start")&&eq(pin(old.complete_profile),pin(input.original_profile))&&eq(old.complete_profile,old.window_input.complete_host_profile)&&eq(Object.keys(old.window_input.prior_part_receipt_pins).map(Number),[1032,1033,1034,1035,1036]),"original complete W13 SOURCE template, not an actual invocation");
 const priorRaw=await get(input.saved_W13_outgoing_1144,"complete-saved-W13-outgoing-index1144"),priorRecord=value(priorRaw,"index1144"),p1144=plan.complete_parts[1144];
 need(input.saved_W13_outgoing_1144.blob_sha==="96f40542157b6a7b8816a93e459543d79343a9ee"&&priorRecord.schema==="heptatorch.main3908.fixed1071.complete-part-index.v1"&&priorRecord.original_run===tuple.run&&eq(priorRecord.complete_data_plan,id(input.original_plan))&&priorRecord.all_original_byte_hashes_and_roundtrip_verified===true&&priorRecord.native_or_application_qualified===false,"real saved prior1144 complete metadata only");
 partMatches(priorRecord.complete_part,p1144,eq,need,"prior1144");
 need(p1144.window===13&&p1144.file_ordinal===934&&p1144.part_index===0&&p1144.start===0&&p1144.end_exclusive===675000&&priorRecord.complete_start.blob_sha==="3dc219456966e553e0e1acaea12afffc51eb9592","prior1144 retains its original W13 START identity");
 need(input.historical_W13_failure_publication==="7041008370e05475f330ed3e0e62220f6f0e0df7"&&input.W13_saved_finish_SOURCE_Ready.blob_sha==="0c133d5f792c5e6bca3e9c829504a217481647df","fixed historical failure and new saved-finish SOURCE are separate");
 const continuationReady=value(await get(input.W13_saved_finish_SOURCE_Ready,"complete-W13-saved-finish-SOURCE-Ready"),"saved-finish-Ready");
 need(continuationReady.original_failure_publication===input.historical_W13_failure_publication&&continuationReady.original_execution_cell==="g16:203"&&continuationReady.original_execution_status==="FAIL_ORIGINAL_WINDOW_RECEPTION_STOPPED"&&continuationReady.forbidden_original_unknown_receipt.blob_sha==="c9524ed3a622ea546ef6f0f1388fa8bdac17e171"&&continuationReady.original_unknown_receipt_CREATE_not_retried===true&&eq(pin(continuationReady.scope.outgoing_original_index),pin(input.saved_W13_outgoing_1144))&&continuationReady.actual_execution_performed===false,"original failure/UNKNOWN and unexecuted saved-finish SOURCE preserved exactly");
 const outcomes=[],E=executorBare(sources.executor,eq,need);
 const expected={
  14:{first:1145,parts:106,raw:12728994,chunks:273,encoded:3106204,firstFile:934,files:92,wholeBytes:13403994,indexBytes:111015,preparedChunks:275,indexEncoded:24524,preparedEncoded:3130728,prior:[1144],originalFiles:92,proofFiles:0},
  15:{first:1251,parts:82,raw:18250358,chunks:191,encoded:2146112,firstFile:1026,files:60,wholeBytes:18250358,indexBytes:75177,preparedChunks:193,indexEncoded:16600,preparedEncoded:2162712,prior:[],originalFiles:45,proofFiles:15}
 };
 for(const n of [14,15]){
  const x=expected[n],row=table.complete_windows.find(r=>r.window===n),w=plan.complete_windows[n],cw=collection.complete_windows[n],parts=w.complete_part_ordinals.map(o=>plan.complete_parts[o]),finishes=w.file_ordinals.filter(o=>Math.max(...plan.complete_files[o].complete_parts.map(p=>p.window))===n),prior=[...new Set(finishes.flatMap(o=>plan.complete_files[o].complete_parts.filter(p=>p.window<n).map(p=>p.ordinal)))].sort((a,b)=>a-b);
  need(eq(row.complete_window_plan,w)&&eq(row.complete_prepared_window,cw)&&eq(w.complete_part_ordinals,Array.from({length:x.parts},(_,i)=>x.first+i))&&eq(finishes,Array.from({length:x.files},(_,i)=>x.firstFile+i))&&eq(prior,x.prior)&&eq(row.new_outgoing_part_ordinals,[]),"complete fixed window population "+n);
  need(eq(row.required_prior_part_ordinals,prior)&&eq(row.required_prior_pins_by_original_producer_window,n===14?{"13":[1144]}:{}),"exact earlier-producer dependency "+n);
  let rawBytes=0,chunks=0,encoded=0;
  for(const p of parts){need(p.window===n&&eq(p,plan.complete_files[p.file_ordinal].complete_parts[p.part_index])&&p.start===p.part_index*675000&&p.end_exclusive-p.start===p.raw_identity.bytes&&p.raw_identity.bytes<=675000&&p.chunk_count===Math.ceil(p.encoded_characters/16384)&&p.encoded_characters===4*Math.ceil(p.compressed_identity.bytes/3)&&p.encoded_characters<=900000,"unchanged whole original part descriptor "+p.ordinal);rawBytes+=p.raw_identity.bytes;chunks+=p.chunk_count;encoded+=p.encoded_characters;}
  need(rawBytes===x.raw&&w.raw_part_bytes===rawBytes&&chunks===x.chunks&&w.complete_chunk_count===chunks&&encoded===x.encoded&&w.data_encoded_characters===encoded,"exact raw/chunk/encoded census "+n);
  need(finishes.reduce((z,o)=>z+plan.complete_files[o].complete_identity.bytes,0)===x.wholeBytes&&eq(row.complete_planned_file_finishes.map(f=>f.ordinal),finishes),"complete original whole-file finish population "+n);
  for(const f of row.complete_planned_file_finishes){const p=plan.complete_files[f.ordinal];need(f.path===p.path&&f.kind===p.kind&&eq(f.complete_identity,p.complete_identity)&&eq(f.complete_part_ordinals,p.complete_parts.map(q=>q.ordinal))&&f.actual_whole_receipt===null,"fixed whole-file obligation, no actual receipt "+f.ordinal);}
  need(row.complete_planned_file_finishes.filter(f=>f.kind==="original").length===x.originalFiles&&row.complete_planned_file_finishes.filter(f=>f.kind==="current-proof").length===x.proofFiles,"original/proof populations stay distinct "+n);
  need(w.file_ordinals.length===x.files&&w.complete_file_bytes_referenced===x.wholeBytes&&encoded+2*524288<=4194304&&rawBytes+2*1048576<=67108864&&w.complete_file_bytes_referenced+2*1048576<=67108864&&w.file_ordinals.length+2<=256,"both metadata allowances remain inside every original cap "+n);
  need(cw.window===n&&cw.complete_index.bytes===x.indexBytes&&cw.complete_EOF.complete_data_part_count===x.parts&&cw.complete_EOF.complete_raw_part_bytes===x.raw&&cw.complete_EOF.complete_chunk_count===x.preparedChunks&&cw.complete_EOF.complete_encoded_characters===x.preparedEncoded&&cw.complete_EOF.index_encoded_characters===x.indexEncoded&&eq(cw.complete_EOF.whole_data_plan,id(input.original_plan))&&eq(cw.complete_EOF.complete_index,cw.complete_index)&&cw.complete_EOF.actual_native_or_application_qualification===false&&cw.complete_EOF.original_failure_reclassified===false,"whole original prepared EOF/index identities "+n);
  const observed=checker.check(official.run,official.jobs,official.artifacts,n),rootRow=evidence.complete_original_producers.find(r=>r.window===n);
  need(rootRow&&eq(rootRow.complete_job,observed.complete_job)&&eq(rootRow.complete_artifact,observed.complete_window_artifact),"entire final job/artifact equals Root official record "+n);
  const priorPins=n===14?{"1144":pin(input.saved_W13_outgoing_1144)}:{},edits=[];let after=before;
  function replace(a,b,label){const r=editField(after,a,b,label,eq,need);after=r.after;edits.push(r.edit);}
  replace('"window": 13','"window": '+n,"exact fixed original window "+n);
  const a=after.indexOf('    "complete_official_pins": '),b=after.indexOf('    "prior_part_receipt_pins": ',a);need(a>=0&&b>a,"whole original official field "+n);
  replace(after.slice(a,b),'    "complete_official_pins": '+JSON.stringify(officialPins,null,2).replace(/\n/g,"\n    ")+',\n',"complete final official snapshot; original log remains null "+n);
  const c=after.indexOf('    "prior_part_receipt_pins": '),d=after.indexOf('    "complete_host_profile": ',c);need(c>=0&&d>c,"whole original prior field "+n);
  replace(after.slice(c,d),'    "prior_part_receipt_pins": '+JSON.stringify(priorPins,null,2).replace(/\n/g,"\n    ")+',\n',"exact one real prior or empty original dependency "+n);
  const template=value(after,"future-loader-template-"+n);
  need(template.window_input.window===n&&template.window_input.complete_official_pins.log===null&&!Object.hasOwn(template.window_input,"execution_start")&&eq(template.complete_profile,old.complete_profile)&&eq(template.window_input.complete_host_profile,old.window_input.complete_host_profile)&&eq(template.window_input.complete_official_pins,officialPins)&&eq(template.window_input.prior_part_receipt_pins,priorPins),"only three intended template fields changed "+n);
  const bareInput=E.bare(template.window_input),bareRaw=JSON.stringify(bareInput)+"\n";
  outcomes.push({window:n,status:n===14?"SOURCE_READY_SAVED_PRIOR1144_ONLY_NEW_W13_TERMINAL_AND_LOG_AND_ROOT_GO_START_HOLD":"SOURCE_READY_NO_PRIOR_LOG_AND_ROOT_GO_START_HOLD",complete_window_plan:w,complete_prepared_window:cw,complete_new_parts:parts,complete_planned_file_finishes:row.complete_planned_file_finishes,planned_counts:row.planned_counts,required_prior_part_ordinals:prior,actual_prior_part_receipt_pins:priorPins,complete_producer_metadata:observed,complete_future_loader_input_raw:after,complete_template_derivation:{complete_before:pin(input.previous_W13_loader_template),complete_before_raw:before,complete_after:{blob_sha:Git.gitBlob(UTF8.encode(after)),...U.identity(after)},complete_after_raw:after,complete_edits:edits,whole_forward_reverse_equal:true},complete_pending_bare_input:bareInput,complete_pending_bare_raw:bareRaw,pending_bare_input_identity:U.identity(bareRaw),conditional_cumulative_after_all_required_actual_successes:row.conditional_cumulative_after_all_required_actual_successes,actual_parent_binding:null,actual_original_log_pin:null,actual_GO:null,actual_START:null,actual_result:null});
 }
 E.noActual();
 need(outcomes[1].conditional_cumulative_after_all_required_actual_successes.all_files===1086&&outcomes[1].conditional_cumulative_after_all_required_actual_successes.original_files===1071&&outcomes[1].conditional_cumulative_after_all_required_actual_successes.current_proof_files===15&&outcomes[1].conditional_cumulative_after_all_required_actual_successes.parts===1333,"final planned closure is conditional only, no global admission");
 return{schema:"heptatorch.main3908.fixed1071.windows14and15.complete-SOURCE-preparation.v1",status:"SOURCE_READY_BOTH_PRODUCERS_SUCCESS_LOGS_AND_REAL_PARENT_AND_ROOT_GO_START_HOLD",complete_fixed_input:input,complete_source_input_identity:U.identity(JSON.stringify(input,null,2)+"\n"),all12_original_sources:input.original_sources,unchanged_original_loader:input.original_loader,unchanged_original_limits:profile.limits,complete_current_official:fullOfficial,official_snapshot_atomic:false,complete_Root_producer_evidence:evidence,complete_original_metadata_check_source:checker.complete_original_metadata_block,complete_saved_prior1144_raw:priorRaw,complete_saved_prior1144:priorRecord,W13_historical_failure_publication:input.historical_W13_failure_publication,W13_original_failure_unchanged:true,W13_original_UNKNOWN_ordinal637_unchanged:true,W13_continuation_parent:null,W14_actual_parent:null,complete_windows:outcomes,source_checks:checks.length,complete_checks:checks,complete_read_ledger:reads,original_Plan_admit_calls:0,original_loader_calls:0,actual_executor_calls:0,original_log_API_calls:0,original_log_blob_reads:0,canonical_part_body_reads:0,codec_calls:0,actual_GO_or_START_created:false,native_or_Torch_executed:false,refs_written:false};
}
return Object.freeze({prepare});
}
