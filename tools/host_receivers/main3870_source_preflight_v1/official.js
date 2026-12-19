function reviewMain3870OfficialSourceReceipt(raws, origins, E, U, parseJSON) {
  "use strict";
  let checks=0;const audit=[];
  function need(ok,why){checks++;if(!ok)throw Error("main3870 official receipt: "+why);}
  function pin(raw,origin,name){need(typeof raw==="string"&&origin&&/^[0-9a-f]{40}$/.test(origin.blob_sha),"complete immutable "+name);const actual=U.identity(raw);need(actual.bytes===origin.bytes&&actual.sha256===origin.sha256,"whole official "+name+" identity");audit.push({name,...origin});}
  for(const k of ["run","jobs","artifacts","log"])pin(raws[k],origins[k],k);
  const run=parseJSON(raws.run).value,jobs=parseJSON(raws.jobs).value,artifacts=parseJSON(raws.artifacts).value,F=E.fixed;
  need(run.id===F.run&&run.run_attempt===F.attempt&&run.head_sha===F.head&&run.workflow_id===F.workflow_id&&run.path===F.workflow_path,"exact official run/head/workflow/attempt");
  need(run.repository.full_name===F.repository&&run.head_repository.full_name===F.repository&&run.head_branch===F.branch&&run.event==="push","exact repository branch and push event");
  need(run.status==="completed"&&typeof run.conclusion==="string"&&run.conclusion!=="","terminal official run required");
  need(jobs.total_count===1&&Array.isArray(jobs.jobs)&&jobs.jobs.length===1,"complete sole original job population");
  const job=jobs.jobs[0];
  need(job.id===F.job&&job.run_id===F.run&&job.run_attempt===F.attempt&&job.head_sha===F.head&&job.head_branch===F.branch&&job.name===F.job_key,"exact actual source job tuple");
  need(job.status==="completed"&&job.conclusion===run.conclusion&&typeof job.started_at==="string"&&typeof job.completed_at==="string"&&job.runner_id>0,"actual terminal allocated source runner");
  need(Array.isArray(job.steps),"complete official job steps");
  let last=-1;const numbers=new Set(),mapped=[];
  for(const step of job.steps){need(Number.isSafeInteger(step.number)&&step.number>last&&!numbers.has(step.number),"ordered distinct official step ordinals");last=step.number;numbers.add(step.number);need(typeof step.name==="string"&&step.status==="completed","terminal full original step record");}
  let previous=-1;
  for(const name of E.workflow_steps){const matches=job.steps.map((s,i)=>({s,i})).filter(x=>x.s.name===name);need(matches.length===1&&matches[0].i>previous,"all seven source-declared steps in order "+name);previous=matches[0].i;mapped.push(matches[0].s);}
  const allowed=new Set(["Set up job","Complete job","Post "+E.workflow_steps[0],...E.workflow_steps]);
  need(job.steps.every(x=>allowed.has(x.name)),"no unexplained extra original job step");
  if(run.conclusion==="success")need(job.steps.every(x=>x.conclusion==="success"),"successful official job requires all original steps successful");
  need(Number.isSafeInteger(artifacts.total_count)&&artifacts.total_count===artifacts.artifacts.length&&artifacts.total_count<=100,"complete official artifact response");
  const expectedName="wide-adam3870-source-preflight-"+F.run+"-"+F.attempt;
  const selected=artifacts.artifacts.filter(x=>x.name===expectedName);
  if(run.conclusion==="success")need(selected.length===1&&artifacts.total_count===1,"one complete original successful source artifact");
  else need(selected.length<=1,"no duplicate source artifact");
  const artifact=selected[0]||null;
  if(artifact){need(Number.isSafeInteger(artifact.id)&&artifact.id>0&&Number.isSafeInteger(artifact.size_in_bytes)&&artifact.size_in_bytes>0&&artifact.expired===false,"actual original artifact extent and availability");
    need(artifact.workflow_run&&artifact.workflow_run.id===F.run&&artifact.workflow_run.head_sha===F.head&&artifact.workflow_run.head_branch===F.branch,"artifact binds the same original source run");
    need(typeof artifact.digest==="string"&&/^(?:sha256:)?[0-9a-f]{64}$/.test(artifact.digest),"actual whole ZIP declared SHA256");
  }
  const context={GITHUB_REPOSITORY:F.repository,GITHUB_SHA:F.head,GITHUB_REF:"refs/heads/"+F.branch,GITHUB_RUN_ID:String(F.run),GITHUB_RUN_ATTEMPT:String(F.attempt),GITHUB_JOB:F.job_key,GITHUB_WORKFLOW_REF:F.repository+"/"+F.workflow_path+"@refs/heads/"+F.branch};
  return {schema:"heptatorch.main3870.source-preflight.official-custody.v1",status:"PASS_FIXED_TERMINAL_OFFICIAL_METADATA_BINDING",checks,complete_original_input_identities:audit,fixed:F,official_context:context,run_conclusion:run.conclusion,complete_source_steps:mapped,complete_all_job_steps:job.steps,artifact,source_checks_completed:mapped.slice(0,4).every(s=>s.conclusion==="success"),complete_export_step_succeeded:mapped[4].conclusion==="success",archive_ZIP_bytes_received:false,actual_CPythons_source_reports_received:false,native_executed:false,Torch_executed:false,qualification:"HOLD"};
}