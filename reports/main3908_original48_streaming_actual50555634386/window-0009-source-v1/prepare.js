async function prepareMain3908Window9Source(fixed,readBlobRawString){
 "use strict";
 const checks=[],reads=[],cache=new Map();let sourceReadTail=Promise.resolve();
 function need(v,label){checks.push({label,passed:!!v});if(!v)throw Error("window9 SOURCE only: "+label);}
 need(fixed.schema==="heptatorch.main3908.fixed1071.window9.source-input.v1"&&fixed.window===9&&fixed.original_run===50555634386&&fixed.original_job===155998393490&&fixed.original_attempt===1,"exact window9 tuple");
 need(fixed.source_only===true&&fixed.execute_actual_window_bytes===false&&fixed.actual_W8_terminal===null&&fixed.actual_W8_carry_receipts===null&&fixed.actual_W9_log===null&&fixed.actual_START===null,"unresolved actual inputs remain null");
 const permitted=[fixed.complete_original_loader,fixed.complete_original_profile,fixed.complete_parent_template,fixed.complete_parent_prepared,fixed.complete_metadata_map,...Object.values(fixed.complete_unchanged_sources),...Object.values(fixed.complete_metadata),...Object.values(fixed.official_metadata_snapshot)];
 const map=new Map(permitted.map(p=>[p.blob_sha,p]));let U;
 async function get(pin){
  const known=map.get(pin.blob_sha);
  need(known&&known.bytes===pin.bytes&&known.sha256===pin.sha256,"read only exact declared source/plan/official metadata pin "+pin.blob_sha);
  if(cache.has(pin.blob_sha))return cache.get(pin.blob_sha);
  const operation=sourceReadTail.then(async()=>{
   if(cache.has(pin.blob_sha))return cache.get(pin.blob_sha);
   const raw=await readBlobRawString(pin.blob_sha);
   need(typeof raw==="string","complete source/metadata raw string "+pin.blob_sha);
   if(U){const id=U.identity(raw);need(id.bytes===pin.bytes&&id.sha256===pin.sha256,"whole source/metadata identity "+pin.blob_sha);}
   cache.set(pin.blob_sha,raw);reads.push({blob_sha:pin.blob_sha,bytes:pin.bytes,sha256:pin.sha256});return raw;
  });
  sourceReadTail=operation.then(()=>undefined,()=>undefined);
  return await operation;
 }
 const identity=await get(fixed.complete_unchanged_sources.identity);U=new Function(identity)();
 const up=U.identity(identity);need(up.bytes===fixed.complete_unchanged_sources.identity.bytes&&up.sha256===fixed.complete_unchanged_sources.identity.sha256,"whole identity source");
 const profileRaw=await get(fixed.complete_original_profile),profile=JSON.parse(profileRaw),metadataRaw=await get(fixed.complete_metadata_map),metadata=JSON.parse(metadataRaw);
 need(JSON.stringify(profile.complete_sources)===JSON.stringify(fixed.complete_unchanged_sources),"all12 host source objects remain complete and unchanged");
 need(JSON.stringify(metadata.complete_originals)===JSON.stringify(fixed.complete_metadata),"complete8 source-owned original metadata pins");
 need(Object.keys(metadata.complete_originals).sort().join(",")==="collection,contract,handoff,manifest,plan,prepare,selection,source_lock","no original job log or payload pin admitted to source read map");
 const parent=JSON.parse(await get(fixed.complete_parent_prepared));
 need(parent.window===8&&parent.original_run===50555634386&&parent.actual_original_job_log_reads===0&&parent.actual_original_payload_decodes===0&&parent.actual_START_created===false,"parent is only source preparation, never actual W8 receipt");
 const before=await get(fixed.complete_parent_template),template=JSON.parse(before);
 need(template.window_input.window===8&&Object.keys(template.window_input.prior_part_receipt_pins).sort().join(",")==="936,937","exact prior window8 pending template");
 template.window_input.window=9;template.window_input.prior_part_receipt_pins={};
 const after=JSON.stringify(template,null,2)+"\n",afterIdentity=U.identity(after);
 need(afterIdentity.bytes===fixed.future_template_expected.bytes&&afterIdentity.sha256===fixed.future_template_expected.sha256,"exact future SOURCE template only selector and unresolved carry map changed");
 need(Object.values(template.window_input.complete_official_pins).every(x=>x===null),"no future actual official input forged");
 const run=JSON.parse(await get(fixed.official_metadata_snapshot.run)),jobs=JSON.parse(await get(fixed.official_metadata_snapshot.jobs)),job=jobs.jobs.find(j=>j.id===fixed.original_job);
 need(run.id===50555634386&&run.head_sha===fixed.original_head&&run.run_attempt===1&&run.workflow_id===460868530,"complete snapshot run source tuple");
 need(jobs.total_count===jobs.jobs.length&&job&&job.run_id===50555634386&&job.run_attempt===1&&job.name==="deliver (9)"&&job.status==="completed"&&job.conclusion==="success","whole official job success is metadata only");
 const loaderRaw=await get(fixed.complete_original_loader);
 const loader=new Function("return ("+loaderRaw+");")();
 let prohibitedStores=0;
 const output=await loader(template,{read:get,load:()=>null,store:()=>{prohibitedStores++;throw Error("SOURCE-only preparation may not create START/state");}},{execute_actual_window_bytes:false,join_complete_saved_collection:false});
 need(prohibitedStores===0&&output.operation==="pending-no-window-read","unchanged loader only runs pending SOURCE branch");
 const pending=output.complete_result;
 need(pending.status==="HOLD_EXPLICIT_ACTUAL_WINDOW_EXECUTION_REQUIRED"&&pending.window===9&&pending.original_log_reads===0&&pending.original_stream_decodes===0&&pending.original_byte_publications===0&&pending.actual_START_created===false&&pending.originalZIP_reads===0&&pending.native_or_Torch_executed===false,"unchanged pending result zero actual activity");
 const parse=new Function(await get(fixed.complete_unchanged_sources.json))();
 const planView=parse(await get(fixed.complete_metadata.plan));
 need(planView.stats.complete_parse&&planView.stats.all_unsafe_numeric_lexemes_preserved,"complete original plan keeps integer lexemes");
 const plan=planView.value,window=plan.complete_windows[9],window8=plan.complete_windows[8],ordinals=window.complete_part_ordinals,finished=window.file_ordinals.filter(o=>Math.max(...plan.complete_files[o].complete_parts.map(p=>p.window))===9);
 const required=[...new Set(finished.flatMap(o=>plan.complete_files[o].complete_parts.filter(p=>p.window<9).map(p=>p.ordinal)))].sort((a,b)=>a-b);
 need(JSON.stringify(required)===JSON.stringify(pending.required_prior_part_ordinals)&&JSON.stringify(finished)===JSON.stringify(pending.expected_finishing_file_ordinals),"incoming and complete-file plan derives from unchanged source");
 need(required.every(o=>window8.complete_part_ordinals.includes(o)),"every required earlier interval is expected from W8, without receiving or inventing it");
 const outgoing=ordinals.filter(o=>!finished.includes(plan.complete_parts[o].file_ordinal));
 const planOnly={schema:"heptatorch.main3908.fixed1071.window9.source-plan.v1",status:"HOLD_W8_ACTUAL_CARRY_AND_W9_ORIGINAL_LOG_START_REQUIRED",window:9,original_run:50555634386,original_job:155998393490,original_head:fixed.original_head,original_attempt:1,
  complete_unchanged_profile:fixed.complete_original_profile,complete_unchanged_loader:fixed.complete_original_loader,all12_sources_unchanged:fixed.complete_unchanged_sources,source_metadata:fixed.complete_metadata,
  current_official_metadata_only:{run:fixed.official_metadata_snapshot.run,jobs:fixed.official_metadata_snapshot.jobs,job:{id:job.id,name:job.name,status:job.status,conclusion:job.conclusion,started_at:job.started_at,completed_at:job.completed_at}},
  expected_new_parts:ordinals.map(o=>plan.complete_parts[o]),expected_new_part_count:ordinals.length,expected_new_raw_bytes:window.raw_part_bytes,
  required_prior_part_ordinals:required,expected_prior_parts:required.map(o=>plan.complete_parts[o]),required_prior_bytes:required.reduce((n,o)=>n+plan.complete_parts[o].raw_identity.bytes,0),
  actual_prior_part_receipt_pins:null,actual_previous_window_terminal:null,
  planned_finished_files:finished.map(o=>plan.complete_files[o]),planned_finished_file_count:finished.length,planned_finished_whole_bytes:finished.reduce((n,o)=>n+plan.complete_files[o].complete_identity.bytes,0),
  planned_outgoing_parts:outgoing.map(o=>plan.complete_parts[o]),planned_outgoing_bytes:outgoing.reduce((n,o)=>n+plan.complete_parts[o].raw_identity.bytes,0),
  future_original_official_pins:{run:null,jobs:null,artifacts:null,log:null},actual_START:null,original_log_API_calls:0,payload_decodes:0,native_or_Torch_executed:false,original_failure_reclassified:false,full_application_qualified:false,
  actual_followup:"Root must independently receive/admit W8, bind every required original part-index receipt and complete W8 terminal, acquire the fixed W9 original log and official artifacts, and publish/read back a source-bound START before the unchanged original executor can run. This source package supplies none of those missing actual receipts."};
 return{schema:"heptatorch.main3908.fixed1071.window9.complete-source-preparation.v1",status:"PASS_PENDING_SOURCE_PREPARATION_ONLY_ACTUAL_HOLD",complete_future_template_raw:after,complete_plan:planOnly,complete_pending_host_result:output,complete_source_read_ledger:reads,source_checks:checks.length,complete_checks:checks,unchanged_plan_checks:output.complete_plan_admission.checks,prohibited_state_calls:prohibitedStores,original_log_API_calls:0,original_payload_reads:0,codec_decode_calls:0,START_created:false,refs_written:false};
}
