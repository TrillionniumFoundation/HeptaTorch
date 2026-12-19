function activateDtypePhase75Profile(pendingRaw,runRaw,jobsRaw,publishedHead,U,parseJSON){
 const expected={"bytes":1173,"sha256":"b9b606644113b6ea3d986d03ab7a9ad8887734945f09d98609c892c552c16ac2"};
 function need(x,m){if(!x)throw Error("phase75 actual profile: "+m);}
 const id=U.identity(pendingRaw);need(id.bytes===expected.bytes&&id.sha256===expected.sha256,"entire source-owned pending profile");
 function parse(raw){const p=parseJSON(raw);need(p.stats.complete_parse&&p.stats.duplicate_keys_rejected&&p.stats.all_unsafe_numeric_lexemes_preserved,"whole strict official JSON");return p.value;}
 const p=parse(pendingRaw),r=parse(runRaw),j=parse(jobsRaw);
 need(p.enabled===false&&p.run_id===null&&p.workflow_id===null&&p.head===null&&p.job_id===null,"unchanged pending input");
 need(/^[0-9a-f]{40}$/.test(publishedHead)&&r.head_sha===publishedHead&&r.repository.full_name==="TrillionniumFoundation/HeptaTorch"&&r.head_branch==="hia/continuation-20261215"&&r.path===p.workflow_path&&r.event==="push"&&r.run_attempt===1&&Number.isSafeInteger(r.id)&&r.id>0&&Number.isSafeInteger(r.workflow_id)&&r.workflow_id>0,"actual exact-source push run and repository");
 need(j.total_count===j.jobs.length&&j.jobs.length<=1,"complete actual single-job population");
 if(j.jobs.length)need(j.jobs[0].run_id===r.id&&j.jobs[0].head_sha===publishedHead&&j.jobs[0].run_attempt===1&&Number.isSafeInteger(j.jobs[0].id)&&j.jobs[0].id>0,"actual job belongs to same complete attempt");
 const result={...p,enabled:true,run_id:r.id,workflow_id:r.workflow_id,head:publishedHead,job_id:j.jobs.length?j.jobs[0].id:null,qualification:"ACTIVATED_FOR_EXACT_RECEIPT_ONLY_ACTUAL_PHASE75_STILL_PENDING",activation_official_run:U.identity(runRaw),activation_official_jobs:U.identity(jobsRaw),original77_scope_complete:false,two_complete_success_journals_received:false};
 return {schema:"heptatorch.public.dtype-child-phase75-host.profile-activation.v1",complete_profile:result,complete_profile_raw:JSON.stringify(result,null,2)+"\n",actual_receipt_performed:false,actual_phase75_qualified:false,public_dtype_qualified:false,original77_failure_reclassified:false};
}
