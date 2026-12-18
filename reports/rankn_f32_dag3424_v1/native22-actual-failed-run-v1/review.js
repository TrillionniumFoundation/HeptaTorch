function reviewNative22FailedRunMetadata(input,identity){
"use strict";
const checks=[],need=(v,m)=>{if(!v)throw Error("native22 failed run metadata: "+m);checks.push(m);},same=(a,b,m)=>need(JSON.stringify(a)===JSON.stringify(b),m);
same(identity(input.log),{bytes:2156928,sha256:"87983aacab3b02dded378dd5d7c597a1d1aa133c09783b38193f35dc7d988170"},"complete original job log");
need(input.jobs.total_count===1&&input.jobs.jobs.length===1,"complete official job population");
const job=input.jobs.jobs[0];
need(job.id===155271448608&&job.run_id===50334733751&&job.head_sha==="d86c689cfc5c66be2d284b948ba303b5edcc6634"&&job.status==="completed"&&job.conclusion==="failure","exact original failed job and head");
const failed=job.steps.filter(x=>x.conclusion==="failure"),skipped=job.steps.filter(x=>x.conclusion==="skipped");
need(failed.length===1&&failed[0].name==="Compile and link all62 units twice with every original native predicate","original native build failure");
need(skipped.length===1&&skipped[0].name==="Run all declared22 cases against both cold images and the exact pinned Torch reference","all application/native22/Torch cases skipped");
need(job.steps.every(x=>x.status==="completed"&&["success","failure","skipped"].includes(x.conclusion)),"all completed job step outcomes retained");
const records=[];
for(const line of input.log.split("\n")){const raw=line.replace(/^\d{4}-\d\d-\d\dT[0-9:.]+Z /,"");if(raw.startsWith("{"))records.push(JSON.parse(raw));}
need(records.length===196,"whole original196-record census");
const failures=records.filter(x=>x.status==="FAIL");need(failures.length===1&&failures[0].error==="native tool refused: link","exact original native linker refusal text");
const admission=records.filter(x=>x.status==="PASS_COMPLETE_DECLARED22_APPLICATION_SOURCE_ONLY");
need(admission.length===2&&admission[0].native_executed===false&&admission[0].Torch_executed===false&&admission[0].qualification==="HOLD","source-only admission log scope");
same(admission[1].source_report,{bytes:2918147,sha256:"e7f3a7ca6dd81c6df857644ff0258fdb46134675fc7a88585d9eba44dbefcfae"},"complete source report identity recorded, contents not received here");
need(input.artifacts.total_count===2&&input.artifacts.artifacts.length===2,"whole official artifact population");
const expected=[
 [17253715575,84721290,"c2be5345ffa934421b9da2c6af5e694b25befec9050d960112ef6fb99348e917","CURRENT3424_NATIVE_ARTIFACT_IDENTITY"],
 [17253172628,1154605,"fd5a8f0300214b78f298333e7500c7dae2fdef3a5805fc1975c85a933caf06bf","CURRENT3424_NATIVE22_APPLICATION_ARTIFACT_IDENTITY"]
];
for(const[id,bytes,digest,status]of expected){
 const a=input.artifacts.artifacts.find(x=>x.id===id),markers=records.filter(x=>x.status===status);
 need(!!a&&a.size_in_bytes===bytes&&a.digest==="sha256:"+digest&&a.expired===false,"exact original artifact "+id);
 need(a.workflow_run.id===job.run_id&&a.workflow_run.head_sha===job.head_sha,"artifact job/head "+id);
 need(markers.length===1&&markers[0].NATIVE_ARTIFACT_ID===String(id)&&markers[0].NATIVE_ARTIFACT_DIGEST===digest&&markers[0].NATIVE_ARTIFACT_URL==="https://github.com/TrillionniumFoundation/HeptaTorch/actions/runs/50334733751/artifacts/"+id,"whole upload line and official artifact "+id);
}
return{schema:"heptatorch.native22.failed-run.complete-metadata-review.v1",status:"PASS_COMPLETE_FAILURE_METADATA_BINDINGS_ONLY",job:{id:job.id,run:job.run_id,head:job.head_sha,conclusion:job.conclusion},log:identity(input.log),complete_official_job:job,complete_official_artifacts:input.artifacts.artifacts,original_source_only_admission_markers:admission,original_failures:failures,checks,scope:{whole_job_log_received:true,archive_ZIP_downloaded:false,source_admission_report_payload_received:false,native22_and_Torch_application_skipped:true,successful_native_runtime_inferred:false,exact_linker_rejecting_predicate_identified:false,original_failure_reclassified:false,full_PyTorch_rewrite_complete:false,qualification:"HOLD"}};
}