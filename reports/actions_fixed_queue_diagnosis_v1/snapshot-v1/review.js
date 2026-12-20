function reviewFixedActionsQueueMetadata(input, originals, U) {
 const checks=[];
 function need(ok,label,details){checks.push({label,passed:!!ok,details});if(!ok)throw Error("queue metadata evidence mismatch: "+label);}
 need(input.schema==="heptatorch.actions.fixed-queue-diagnosis.input.v1","input schema");
 const fixed=input.fixed_runs;
 const byKey=new Map(input.complete_evidence.map(r=>[r.key,r]));
 need(byKey.size===input.complete_evidence.length,"evidence keys unique");
 for(const row of input.complete_evidence){
  const raw=originals[row.key],id=U.identity(raw);
  need(typeof raw==="string"&&id.bytes===row.whole.bytes&&id.sha256===row.whole.sha256,"complete original "+row.key,{bytes:id.bytes,sha256:id.sha256});
 }
 const json=key=>JSON.parse(originals[key]);
 const allHistory=json("repository-runs-branch-p1"),running=json("repository-runs-in-progress-p1");
 need(allHistory.workflow_runs.length===100&&allHistory.total_count===658,"repository first page is bounded, not all 658 runs");
 need(running.total_count===3&&running.workflow_runs.length===3,"complete repository in-progress collection at request time");
 const snapshot=[],configs=[];
 function config(id){
  const raw=originals["workflow-source-"+id];let out;
  if(raw.trimStart().startsWith("{")){
   const d=JSON.parse(raw);
   out={encoding:"JSON workflow",name:d.name,concurrency:d.concurrency??null,
    jobs:Object.fromEntries(Object.entries(d.jobs).map(([key,j])=>[key,{runs_on:j["runs-on"],needs:j.needs??[],environment:j.environment??null,concurrency:j.concurrency??null,strategy:j.strategy??null,timeout_minutes:j["timeout-minutes"],job_if:j.if??null,step_count:j.steps.length}]))};
  } else {
   const lines=raw.split(/\r?\n/),root=lines.findIndex(x=>x==="concurrency:");
   const group=root<0?null:lines[root+1].replace(/^  group: /,"");
   const cancel=root<0?null:lines[root+2].replace(/^  cancel-in-progress: /,"");
   if(root>=0)need(lines[root+1].startsWith("  group: ")&&cancel==="false","fixed literal root concurrency "+id);
   const jobsStart=lines.indexOf("jobs:");need(jobsStart>=0,"fixed workflow jobs block "+id);
   const jobNames=lines.slice(jobsStart+1).filter(x=>/^  [A-Za-z_][A-Za-z_0-9-]*:$/.test(x)).map(x=>x.trim().slice(0,-1));
   need(jobNames.length===1,"fixed single job workflow "+id);
   const token=key=>{const found=lines.filter(x=>x.startsWith("    "+key+":"));need(found.length<=1,"single fixed job key "+id+"/"+key);return found.length?found[0].slice(6+key.length).trim().replace(/^"(.*)"$/,"$1"):null;};
   const max=lines.find(x=>/^      max-parallel: /.test(x));
   const matrix=lines.find(x=>/^        variant: /.test(x));
   out={encoding:"fixed YAML source: exact root/job literal scan",name:lines[0].slice(6).replace(/^"(.*)"$/,"$1"),
    concurrency:root<0?null:{group,cancel_in_progress:false},
    jobs:{[jobNames[0]]:{runs_on:token("runs-on"),needs:token("needs"),environment:token("environment"),concurrency:token("concurrency"),strategy:max?{max_parallel:Number(max.trim().slice("max-parallel:".length)),variant_literal:matrix?.trim()??null}:null,timeout_minutes:Number(token("timeout-minutes")),job_if:token("if"),step_count:lines.filter(x=>/^      - name:/.test(x)).length}}};
   need(!/^ {0,4}environment:/m.test(raw),"no workflow/job environment declaration "+id);
   need(!/^    concurrency:/m.test(raw),"no additional job concurrency "+id);
  }
  return {...out,source:byKey.get("workflow-source-"+id).whole};
 }
 for(const f of fixed){
  const run=json("run-"+f.run),jobs=json("jobs-"+f.run+"-p1"),meta=json("workflow-meta-"+f.run),src=byKey.get("workflow-source-"+f.run);
  need(run.id===f.run&&run.workflow_id===f.workflow&&run.run_attempt===1,"exact fixed run tuple "+f.run);
  need(run.head_branch==="hia/continuation-20261215"&&run.event==="push","fixed branch/push "+f.run);
  need(meta.id===run.workflow_id&&meta.path===run.path&&meta.state==="active","workflow active and path "+f.run);
  need(src.request.path===run.path&&src.request.head===run.head_sha,"complete workflow read at run head "+f.run);
  need(jobs.total_count===jobs.jobs.length&&jobs.jobs.length<=100,"complete jobs page "+f.run);
  for(const j of jobs.jobs){
   need(j.run_id===f.run&&j.run_attempt===1,"job belongs to fixed attempt "+j.id);
   need(j.labels.length===1&&j.labels[0]==="ubuntu-24.04","actual requested label "+j.id);
   if(j.status==="queued"){
    need(j.conclusion===null&&j.steps.length===0&&(j.runner_id===0||j.runner_id===null),"queued job has no execution evidence "+j.id);
   }
  }
  const cfg=config(f.run);configs.push({run:f.run,...cfg});
  snapshot.push({run:f.run,workflow:run.workflow_id,source_head:run.head_sha,path:run.path,html_url:run.html_url,status:run.status,conclusion:run.conclusion,created_at:run.created_at,run_started_at:run.run_started_at,updated_at:run.updated_at,attempt:1,workflow_state:meta.state,
   jobs:jobs.jobs.map(j=>({id:j.id,name:j.name,status:j.status,conclusion:j.conclusion,started_at:j.started_at,completed_at:j.completed_at,runner_id:j.runner_id,runner_name:j.runner_name,runner_group_name:j.runner_group_name,labels:j.labels,step_count:j.steps.length,html_url:j.html_url}))});
 }
 const windows=json("jobs-50555634386-p1").jobs,tensor=json("jobs-50582945112-p1").jobs;
 for(const [id,name]of [[155998393470,"deliver (8)"],[155998393490,"deliver (9)"]]){
  const j=windows.find(x=>x.id===id);
  need(j&&j.name===name&&j.status==="completed"&&j.conclusion==="success"&&j.runner_id>0,"W8/W9 official success "+id);
 }
 need(windows.filter(j=>j.status==="completed").length===11&&windows.filter(j=>j.status==="queued").length===6,"fixed1071 counts: prepare plus windows0..9 complete, windows10..15 queued");
 need(tensor.find(j=>j.id===156079903492).conclusion==="success"&&tensor.find(j=>j.id===156079903674).status==="queued","Tensor window0 success/window1 queued");
 for(const id of [50603748434,50603748446,50603748454]){
  const cfg=configs.find(x=>x.run===id);need(cfg.concurrency===null&&Object.values(cfg.jobs).every(j=>j.needs===null&&j.environment===null),"original35 no local concurrency/needs/environment "+id);
 }
 const chains=[];
 for(const [target,older]of [[50606837771,50595913317],[50606837752,50590864005],[50606837774,50590863971]]){
  const a=configs.find(x=>x.run===target),b=config(older),oldRun=allHistory.workflow_runs.find(r=>r.id===older),oldJobs=json("jobs-"+older+"-p1");
  need(JSON.stringify(a.concurrency)===JSON.stringify(b.concurrency),"same exact predecessor/current concurrency "+target);
  need(oldRun.head_branch==="hia/continuation-20261215"&&oldRun.workflow_id===snapshot.find(x=>x.run===target).workflow,"same workflow and branch predecessor "+target);
  need(oldJobs.total_count===oldJobs.jobs.length,"complete predecessor jobs "+older);
  const history=allHistory.workflow_runs.filter(r=>r.workflow_id===oldRun.workflow_id);
  need(Math.min(...history.map(r=>r.run_number))===1&&Math.max(...history.map(r=>r.run_number))===history.length,"all run-number history for selected Sub workflow on first page "+target);
  chains.push({target,predecessor:older,configuration:a.concurrency,resolved_group:a.concurrency.group.replace("${{ github.workflow }}",a.name).replace("${{ github.ref }}","refs/heads/hia/continuation-20261215"),
   predecessor_run:{id:oldRun.id,status:oldRun.status,conclusion:oldRun.conclusion,created_at:oldRun.created_at,updated_at:oldRun.updated_at},
   predecessor_jobs:oldJobs.jobs.map(j=>({id:j.id,name:j.name,status:j.status,conclusion:j.conclusion,started_at:j.started_at,completed_at:j.completed_at,runner_id:j.runner_id,steps:j.steps.length})),
   complete_same_workflow_history:history.map(r=>({id:r.id,run_number:r.run_number,status:r.status,conclusion:r.conclusion,head_sha:r.head_sha,created_at:r.created_at,updated_at:r.updated_at}))});
 }
 const errors=input.complete_evidence.filter(r=>r.kind==="COMPLETE_CONNECTOR_REJECTION_RESPONSE").map(r=>{
  const e=json(r.key);need(e.isError===true&&e.structuredContent.error_code==="INVALID_ARGUMENT","full connector endpoint rejection "+r.key);
  return{key:r.key,request:r.request,error:e.structuredContent.error,not_GitHub_authorization_or_billing_evidence:true};
 });
 const currentRunning=running.workflow_runs.map(r=>{
  const jobs=json("jobs-"+r.id+"-p1");need(jobs.total_count===jobs.jobs.length,"complete current repository in-progress jobs "+r.id);
  return{run:r.id,head_branch:r.head_branch,name:r.name,workflow:r.workflow_id,jobs:jobs.jobs.map(j=>({id:j.id,name:j.name,status:j.status,conclusion:j.conclusion,labels:j.labels,runner_id:j.runner_id,runner_group_name:j.runner_group_name,started_at:j.started_at,completed_at:j.completed_at}))};
 });
 return{
  schema:"heptatorch.actions.fixed-queue-diagnosis.result.v1",
  status:"PASS_COMPLETE_READ_ONLY_METADATA_EVIDENCE_NOT_UNIVERSAL_QUEUE_ROOT_CAUSE",
  repository:input.repository,
  scope:{original_job_logs_read:0,ZIP_or_artifacts_downloaded:0,actual_START_created:0,native_or_Torch_executed:0,Actions_mutations:0,refs_written:0,only_new_Git_objects_are_immutable_evidence:true,snapshot_is_sequence_of_full_metadata_responses_not_atomic_time:true,queue_age_not_inferred_from_run_updated_at:true},
  complete_fixed_runs:snapshot,complete_fixed_workflow_controls:configs,complete_concurrency_history:chains,repository_in_progress_snapshot:currentRunning,
  visibility_limits:{connector_rejections:errors,repository_branch_listing:{total_count:658,read_count:100,all_history_of_3_selected_Sub_workflows_present:true,not_all_repository_runs_received:true},organization_account_concurrent_usage_received:false,billing_plan_or_budget_received:false,hosted_pool_capacity_received:false,check_annotations_received:false},
  confirmed_facts:[
   "All eight fixed workflow API records are active. Every requested queued job uses ubuntu-24.04 and has no assigned runner and no steps.",
   "The same fixed1071 and Tensor workflow heads have completed jobs on ubuntu-24.04. This label is demonstrably usable for these exact workflows.",
   "Fixed1071 deliver has needs.prepare and max-parallel=2; prepare and windows0..9 are complete. Windows10..15 remain queued. No matrix sibling is currently reported running.",
   "Tensor receipt has max-parallel=1. Window0 has completed; window1 remains queued. Its observed continuing wait is not established as a currently occupied matrix slot.",
   "Original35's three exact workflows have no workflow/job concurrency, no needs dependency, and no environment declaration. Their jobs have not executed.",
   "The three Sub workflows use branch-scoped concurrency with cancel-in-progress=false. Their exact predecessor sources have the same groups. Intermediate runs are officially cancelled; cancellation actor/reason annotations are unavailable.",
   "Warning-source target is pending with no jobs, while its earlier same-group run has two queued jobs. This matches a concurrency admission wait, but the server's explicit reason is not exposed.",
   "Repair predecessor completed success at 09:43:29Z, and the successor job has a 09:43:29Z started_at but no runner or steps. The run-level pending field predates this job record.",
   "Frontend predecessor completed failure at 10:02:45Z; successor changed to queued at the same timestamp and has a job with no runner/steps. The earlier concurrency wait and current runner queue must be separated.",
   "The repository in-progress collection reports three other workflows with three currently running jobs. This is not the organization's full concurrent usage and does not establish a reached account limit."
  ],
  cause_assessment:{
   configured_serialization:"Confirmed for Sub and both matrices; history supports concurrency admission effects. These constraints do not establish a single cause for all remaining queues.",
   general_runner_wait:"Confirmed at the observable boundary: queued jobs have no runner and no steps. Why GitHub has not assigned those runners is not exposed in the available metadata.",
   invalid_label_or_disabled_workflow:"No supporting evidence; exact workflow jobs demonstrate usable ubuntu-24.04 and all workflow records are active.",
   code_or_numeric_failure_as_queue_cause:"Not supported: queued jobs have not started steps.",
   billing_capacity_account_limit_service_outage:"Unresolved; do not select one without authorized account/runner or GitHub support evidence."
  },
  safe_recommendations:[
   {id:"status-display",change:"Use full job status, runner identity and step list; preserve stale run-level values separately. Do not treat started_at or official success as body/qualification evidence.",applies_to:"Current metadata reports",changes_existing_runs:false},
   {id:"preserve-pending-commits",change:"For future workflows, explicitly decide whether every commit must be retained. Current branch-scoped groups with the default single pending slot replace intermediate pending runs even with cancel-in-progress=false. GitHub documents queue:max for retention; validate availability and policy before any production change.",does_not_speed_runner_assignment:true,applied:false},
   {id:"source-only-group-option",change:"If independent source-only runs should never wait on older commits, consider a separate reviewed group adding github.sha to the existing workflow/ref key for warning-source and repair-source only. Keep cancel-in-progress=false and all source checks/limits. This changes admission policy and may increase capacity demand; it cannot repair already queued fixed runs.",long_native_group_unchanged:true,requires_explicit_parent_change_review:true,applied:false},
   {id:"runner-investigation",change:"Keep the demonstrated runner label and all current limits. Provide the exact queued job IDs plus these full snapshots to the authorized repository/organization operator or GitHub support for account-wide concurrency, hosted capacity and any usage restriction explanation. No billing/permission or runner change is justified by these snapshots alone.",applied:false}
  ],
  documentation:input.documentation,
  checks:checks.length,complete_checks:checks
 };
}
