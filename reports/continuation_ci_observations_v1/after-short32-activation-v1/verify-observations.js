function reviewOfficialObservations(input, identity, extract) {
 const need=(v,m)=>{if(!v)throw Error(m);};
 const out=[];
 for(const item of input.items){
  const {expected:e,raw}=item,run=JSON.parse(raw.run),page=JSON.parse(raw.jobs);
  need(run.id===e.id&&run.run_attempt===1&&run.head_sha===e.head&&run.path===e.workflow,"exact run identity");
  need(run.status==="queued"&&run.conclusion===null,"observed aggregate queued");
  need(page.total_count===page.jobs.length&&page.jobs.length===e.job_count,"complete one-page job population");
  need(new Set(page.jobs.map(j=>j.id)).size===page.jobs.length,"unique job ids");
  for(const j of page.jobs)need(j.run_id===e.id&&j.head_sha===e.head&&j.head_branch===run.head_branch,"complete job/run binding");
  const complete=page.jobs.filter(j=>j.status==="completed"),queued=page.jobs.filter(j=>j.status==="queued");
  need(complete.length===e.completed.length&&queued.length+complete.length===page.jobs.length,"only declared complete and queued jobs");
  for(const j of queued)need(j.conclusion===null&&j.steps.length===0,"unstarted job remains unqualified");
  for(const declared of e.completed){
   const j=complete.find(x=>x.id===declared.id);need(j&&j.name===declared.name&&j.conclusion==="success","exact successful job");
   need(j.steps.length===declared.steps&&j.steps.every(s=>s.status==="completed"&&["success","skipped"].includes(s.conclusion)),"all original returned steps retained");
   const stage=j.steps.find(s=>s.number===declared.stage_number);
   need(stage&&stage.name===declared.stage_name&&stage.conclusion==="success","exact successful substantive stage");
  }
  if(e.part_count){const indices=queued.map(j=>{const m=/^complete-original-log-part-([0-9]+)$/.exec(j.name);need(m,"exact part job name");return Number(m[1]);}).sort((a,b)=>a-b);
   need(indices.length===e.part_count&&indices.every((n,i)=>n===i),"all original part indices exactly once");
  } else {
   need(queued.length===e.queued.length,"queued finite census");
   for(const q of e.queued)need(queued.some(j=>j.id===q.id&&j.name===q.name),"exact queued job identity");
  }
  const record={run_id:e.id,head:e.head,workflow:e.workflow,run_attempt:1,run_status:run.status,run_conclusion:run.conclusion,complete_run:identity(raw.run),complete_jobs:identity(raw.jobs),all_original_job_steps_retained:true,complete_pagination:true,jobs:page.jobs.map(j=>({id:j.id,name:j.name,status:j.status,conclusion:j.conclusion,steps:j.steps}))};
  if(raw.log!==undefined){
   const x=extract(raw.log,identity);
   need(x.records.length===e.records,"complete unfiltered original JSON population");
   const rendered=x.records.map(r=>JSON.stringify(r)).join("\n")+"\n";
   need(rendered===raw.records,"raw JSON stream exactly reconstructed from complete official log");
   const parsed=x.records.map(r=>({line:r.original_line_number,value:JSON.parse(r.raw_json)}));
   for(const status of e.record_statuses)need(parsed.filter(r=>r.value.status===status).length===1,"one complete expected status "+status);
   record.complete_log=identity(raw.log);record.complete_original_JSONL=identity(raw.records);record.original_JSON_records=x.records.length;record.original_JSON_records_not_reencoded=true;
   record.complete_original_JSON_record_identities=x.records.map(r=>({original_line_number:r.original_line_number,original_log_text_offset:r.original_log_text_offset,whole_raw_json_identity:r.whole_raw_json_identity}));
   const a=JSON.parse(raw.artifacts);need(a.total_count===1&&a.artifacts.length===1,"complete one-artifact metadata");
   const z=a.artifacts[0];need(z.id===e.artifact.id&&z.size_in_bytes===e.artifact.bytes&&z.digest==="sha256:"+e.artifact.sha256&&z.workflow_run.id===e.id&&z.workflow_run.head_sha===e.head&&!z.expired,"exact official artifact metadata");
   record.complete_artifacts_API=identity(raw.artifacts);record.artifact={id:z.id,name:z.name,bytes:z.size_in_bytes,sha256:e.artifact.sha256,host_archive_downloaded:false};
   if(e.kind==="pure-source"){
    const p=parsed.find(r=>r.value.status==="PASS_COMPLETE_FIXED_ORIGINAL_PURE_JOIN_SOURCE_ONLY").value;
    need(p.mode==="source"&&p.actual_complete_pure_join_executed===false&&p.native_executed===false&&p.compiler_executed===false&&p.actual_Torch_executed===false&&p.original_failure_reclassified===false,"source-only success boundary");
    record.complete_source_result=p;record.actual_pure_replay_qualification="PENDING_QUEUED";
   } else if(e.kind==="log-preparation"){
    const m=parsed.find(r=>r.value.status==="COMPLETE_ORIGINAL_FAILED_LOG_PARTS_MANIFEST").value;
    const p=parsed.find(r=>r.value.status==="PASS_COMPLETE_FAILED_CAPTURE_ZIP_AND_ALL_ORIGINAL_LOG_BYTES").value;
    need(m.bundle_count===1&&m.part_count===36&&p.complete_files===17&&p.part_count===36&&p.bundle_count===1&&p.native_or_Torch_executed===false&&p.original_failure_reclassified===false,"exact preparation result scope");
    need(JSON.stringify(m.whole_payload)===JSON.stringify(p.whole_payload),"whole payload identity in two original records");
    need(p.whole_payload.bytes===36773862&&p.whole_payload.sha256==="8a03a8cf9bdba4852515f104132705396aa83c10e840400c4464940c37e6c2b5","fixed full payload claim");
    record.complete_preparation_result=p;record.complete_manifest_announcement=m;record.host_decoded_manifest=false;record.host_received_payload_members=0;record.host_received_parts=0;
   }
  } else need(e.completed.length===0,"no completed job without whole log");
  out.push(record);
 }
 return {schema:"heptatorch.complete-official-ci-observation.v1",status:"COMPLETE_OFFICIAL_LOGS_AND_API_OBSERVED",observations:out,source_checks_reexecuted:false,new_native_or_Torch_executed:false,archive_bytes_downloaded:false,queued_jobs_not_promoted:true,original_failures_preserved:true,no_ref_changes:true};
}