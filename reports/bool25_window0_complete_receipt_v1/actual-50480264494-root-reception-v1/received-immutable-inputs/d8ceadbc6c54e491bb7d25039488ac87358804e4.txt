function reviewFixedReceiptCollectionOfficialCustody(P,intake,parseLosslessJSON,U){
 "use strict";
 const checks=[],need=(x,l)=>{if(!x)throw Error(l);checks.push({label:l,pass:true});};
 const norm=x=>x&&typeof x==="object"?Array.isArray(x)?x.map(norm):Object.fromEntries(Object.keys(x).sort().map(k=>[k,norm(x[k])])):x;
 const same=(a,b)=>JSON.stringify(norm(a))===JSON.stringify(norm(b));
 const C=P.complete_relay_contract,W=C.windows[0],payloadRows=new Map(intake.complete_payload_rows.map(x=>[x.name,x])),observations={},rawPins=[];
 function read(name){const raw=intake.complete_JSON_payloads[name],row=payloadRows.get(name);need(typeof raw==="string"&&row&&same(U.identity(raw),row.identity),"whole official original metadata "+name);rawPins.push({name,blob_sha:row.blob_sha,...row.identity});return parseLosslessJSON(raw).value;}
 for(const phase of ["before","after"]){
  const prefix="relay-metadata/official/"+phase+"/",run=read(prefix+"run.json"),jobs=read(prefix+"jobs.json"),artifacts=read(prefix+"artifacts.json");
  need(run.id===C.receipt_run&&run.run_attempt===1&&run.head_sha===C.receipt_head&&run.head_branch===C.receipt_branch&&run.workflow_id===C.receipt_workflow_id&&run.path===C.receipt_workflow_path&&run.event==="push","complete fixed original run identity "+phase);
  need(run.repository.id===C.repository_id&&run.repository.full_name===C.repository&&run.status==="completed"&&run.conclusion===C.receipt_run_conclusion,"entire original repository and conclusion "+phase);
  for(const [list,key]of [[jobs,"jobs"],[artifacts,"artifacts"]])need(Array.isArray(list[key])&&Number.isSafeInteger(list.total_count)&&list.total_count===list[key].length&&list.total_count<=C.limits.maximum_official_rows&&new Set(list[key].map(x=>x.id)).size===list[key].length,"complete unique bounded "+key+" list "+phase);
  const job=jobs.jobs.find(x=>x.id===W.job_id),artifact=artifacts.artifacts.find(x=>x.id===W.artifact_id);
  need(same(job,W.complete_fixed_job)&&same(artifact,W.complete_fixed_artifact),"entire fixed selected job and artifact objects "+phase);
  if(P.profile_id==="window2")need(job.status==="completed"&&job.conclusion==="failure"&&same(job.steps.filter(s=>s.conclusion==="failure").map(s=>s.number),[4])&&job.steps.every(s=>s.status==="completed"&&s.conclusion===(s.number===4?"failure":"success")),"original window2 failure and complete failure archive preserved "+phase);
  else need(job.status==="completed"&&job.conclusion==="success"&&job.steps.every(s=>s.status==="completed"&&s.conclusion==="success"),"complete original successful Bool0 steps "+phase);
  need(artifact.expired===false&&artifact.size_in_bytes===W.zip.bytes&&artifact.digest==="sha256:"+W.zip.sha256,"entire fixed ZIP official identity "+phase);
  observations[phase]={run:Object.fromEntries(["id","run_attempt","head_sha","head_branch","workflow_id","path","event"].map(k=>[k,run[k]])),selected:{[String(W.index)]:{job,artifact}}};
 }
 need(same(observations.before,observations.after),"complete selected objects stable across original relay");
 const custody=read("relay-metadata/complete-official-custody.json"),expected={schema:P.source_schema+".official-custody.v1",before:observations.before,after:observations.after,selected_complete_objects_unchanged:true,whole_before_after_run_jobs_artifacts_preserved:true};
 if(P.profile_id==="window2")Object.assign(expected,{original_failed_window2_job_preserved:true,original_failed_parent_run_preserved:true,original_successful_application_run_not_reclassified:true});
 else Object.assign(expected,{original_successful_Bool0_job_preserved:true,original_successful_parent_run_preserved:true,original_global_export_failure_reclassified:false,original_dedicated_job_log_received:false});
 need(same(custody,expected),"entire original custody record independently reconstructed");
 return{schema:"heptatorch.fixed-receipt-collection.independent-official-custody.v1",status:"PASS_FIXED_ORIGINAL_OFFICIAL_RECEIPT_CUSTODY_ONLY",profile_id:P.profile_id,checks:checks.length,complete_checks:checks,complete_raw_official_pins:rawPins,complete_selected_observations:observations,original_parent_conclusion:C.receipt_run_conclusion,original_selected_job_conclusion:W.complete_fixed_job.conclusion,original_receipt_failure_reclassified:false,original_application_semantics_recomputed:false,original_window1_receipt_received:false,qualification:"HOLD_COMPLETE_ZIP_AND_APPLICATION_ADMISSION"};
}
