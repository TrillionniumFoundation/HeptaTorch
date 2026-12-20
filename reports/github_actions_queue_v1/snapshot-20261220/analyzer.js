function analyzeGitHubActionsQueue(input, rawByKey, U) {
  const checks = [];
  const need = (test, label, actual) => { checks.push({label, pass:!!test, actual}); if (!test) throw Error(label); };
  const same = (a,b) => JSON.stringify(a) === JSON.stringify(b);
  const parsed = {}, sources = {}, evidence = [];
  need(input.schema === "heptatorch.actions.queue-diagnosis.input.v1", "fixed input schema", input.schema);
  need(input.repository === "TrillionniumFoundation/HeptaTorch", "fixed repository", input.repository);
  const keys = new Set();
  for (const row of input.complete_evidence) {
    need(!keys.has(row.key), "unique captured request " + row.key, row.key); keys.add(row.key);
    const raw = rawByKey[row.key];
    need(typeof raw === "string", "complete original raw " + row.key, typeof raw);
    need(same(U.identity(raw), {bytes:row.pin.bytes,sha256:row.pin.sha256}), "complete bytes identity " + row.key, U.identity(raw));
    need(/^[0-9a-f]{40}$/.test(row.pin.blob), "immutable Git locator " + row.key, row.pin.blob);
    evidence.push({key:row.key,kind:row.kind,url:row.url,blob:row.pin.blob,bytes:row.pin.bytes,sha256:row.pin.sha256});
    if (row.kind === "exact_workflow_source") sources[row.id] = {raw,row};
    else parsed[row.key] = JSON.parse(raw);
  }
  const runCandidates = {};
  for (const [key,j] of Object.entries(parsed)) {
    const rows = Array.isArray(j.workflow_runs) ? j.workflow_runs : (j.id && j.workflow_id ? [j] : []);
    for (const r of rows) {
      (runCandidates[r.id] ||= []).push({key,run:r});
    }
  }
  const run = id => {
    const c = runCandidates[id]; need(Array.isArray(c) && c.length>0, "official complete run present "+id, c?.length);
    const direct = c.find(x=>x.key==="run-"+id+"-v2") || c.find(x=>x.key==="run-"+id) || c[0];
    need(c.every(x=>x.run.head_sha===direct.run.head_sha), "fixed head across captured snapshots "+id, c.map(x=>({key:x.key,head:x.run.head_sha})));
    return direct.run;
  };
  const jobRows = key => {
    const j = parsed[key];
    need(j && Array.isArray(j.jobs) && j.total_count===j.jobs.length, "complete one-page jobs "+key, {total_count:j?.total_count,rows:j?.jobs?.length});
    need(new Set(j.jobs.map(x=>x.id)).size===j.jobs.length, "unique jobs "+key, j.jobs.length);
    return j.jobs;
  };
  const unquote = x => {
    x=x.trim();
    if(x.startsWith('"') && x.endsWith('"')) return JSON.parse(x);
    if(x.startsWith("'") && x.endsWith("'")) return x.slice(1,-1).replace(/''/g,"'");
    return x;
  };
  function block(raw,key,indent) {
    const lines=raw.split("\n"),prefix=" ".repeat(indent)+key+":";
    const at=lines.findIndex(x=>x.startsWith(prefix) && /^(?:\s|$)/.test(x.slice(prefix.length)));
    if(at<0) return null;
    let end=at+1;
    for(;end<lines.length;end++){
      const x=lines[end]; if(!x.trim() || x.trimStart().startsWith("#")) continue;
      const n=x.length-x.trimStart().length; if(n<=indent) break;
    }
    return lines.slice(at,end).join("\n")+"\n";
  }
  const scalar = (raw,key,indent) => {
    const b=block(raw,key,indent); if(b===null) return null;
    const first=b.split("\n")[0], tail=first.slice(indent+key.length+1).trim();
    return tail ? unquote(tail) : null;
  };
  const controls={};
  for(const [id,{raw,row}] of Object.entries(sources)){
    const r=run(Number(id));
    need(r.head_sha===row.head && r.path===row.original_repository_path, "exact workflow at official run head "+id, {head:r.head_sha,path:r.path});
    if(raw.trimStart().startsWith("{")){
      const j=JSON.parse(raw);
      controls[id]={syntax:"JSON workflow",name:j.name,complete_top_level_concurrency:j.concurrency??null,
        top_level_environment:j.environment??null,jobs:Object.entries(j.jobs).map(([name,v])=>({
          key:name,name:v.name??null,runs_on:v["runs-on"]??null,needs:v.needs??null,concurrency:v.concurrency??null,
          environment:v.environment??null,timeout_minutes:v["timeout-minutes"]??null,
          strategy:v.strategy??null,if:v.if??null,steps:v.steps.length
        })),source_identity:U.identity(raw),source_head:row.head,source_path:row.original_repository_path};
    } else {
      const jb=block(raw,"jobs",0); need(jb!==null,"literal top-level jobs "+id,null);
      const names=[...jb.matchAll(/^  ([A-Za-z0-9_-]+):\s*$/gm)].map(x=>x[1]);
      need(names.length>0,"literal job keys "+id,names);
      const cb=block(raw,"concurrency",0);
      controls[id]={syntax:"YAML exact literal control fields (not an arbitrary YAML evaluator)",name:scalar(raw,"name",0),
        complete_top_level_concurrency:cb===null?null:{complete_source:cb,group:scalar(cb,"group",2),cancel_in_progress:scalar(cb,"cancel-in-progress",2)},
        top_level_environment:block(raw,"environment",0),
        jobs:names.map(name=>{const v=block(jb,name,2),strategy=block(v,"strategy",4);
          return {key:name,name:scalar(v,"name",4),runs_on:scalar(v,"runs-on",4),
            needs:scalar(v,"needs",4),complete_needs_block:block(v,"needs",4),
            concurrency:block(v,"concurrency",4),environment:block(v,"environment",4),
            timeout_minutes:scalar(v,"timeout-minutes",4),if:scalar(v,"if",4),
            strategy:strategy===null?null:{complete_source:strategy,max_parallel:scalar(strategy,"max-parallel",6),fail_fast:scalar(strategy,"fail-fast",6)},
            steps:(v.match(/^      - (?:name|uses|run|if|id):/gm)||[]).length};
        }),source_identity:U.identity(raw),source_head:row.head,source_path:row.original_repository_path};
    }
    need(controls[id].name===r.name,"workflow name versus official run "+id,controls[id].name);
  }
  const targets=input.target_runs.map(id=>{
    const r=run(id), lastKey=parsed["jobs-"+id+"-v2"]?"jobs-"+id+"-v2":"jobs-"+id;
    const js=jobRows(lastKey);
    need(js.every(x=>x.run_id===id && x.head_sha===r.head_sha),"all job run/head bindings "+id,js.map(x=>({id:x.id,run_id:x.run_id,head_sha:x.head_sha})));
    const ar=parsed["artifacts-"+id]; need(ar && ar.total_count===ar.artifacts.length,"complete artifact list "+id,ar?.total_count);
    return {run_id:id,head_sha:r.head_sha,attempt:r.run_attempt,workflow_id:r.workflow_id,name:r.name,
      run_status:r.status,run_conclusion:r.conclusion,created_at:r.created_at,updated_at:r.updated_at,
      complete_run_snapshot_key:parsed["run-"+id+"-v2"]?"run-"+id+"-v2":"run-"+id,
      complete_jobs_snapshot_key:lastKey,controls:controls[id],jobs:js.map(x=>({
        job_id:x.id,name:x.name,status:x.status,conclusion:x.conclusion,
        created_at:x.created_at,started_at:x.started_at,completed_at:x.completed_at,
        runner_id:x.runner_id,runner_name:x.runner_name,runner_group_id:x.runner_group_id,runner_group_name:x.runner_group_name,
        labels:x.labels,steps:x.steps.map(s=>({name:s.name,number:s.number,status:s.status,conclusion:s.conclusion,started_at:s.started_at,completed_at:s.completed_at}))
      })),artifacts:ar.artifacts.map(x=>({id:x.id,name:x.name,size_in_bytes:x.size_in_bytes,digest:x.digest,expired:x.expired,created_at:x.created_at}))};
  });
  for(const id of [50569940649,50570877795]){
    const t=targets.find(x=>x.run_id===id), c=controls[id];
    need(c.complete_top_level_concurrency===null && c.top_level_environment===null && c.jobs.length===1,
      "no source workflow concurrency/environment or multiple jobs "+id,c);
    need(c.jobs.every(x=>x.needs===null && x.concurrency===null && x.environment===null && x.strategy===null && x.runs_on==="ubuntu-24.04"),
      "no source job dependency/matrix/concurrency/special runner "+id,c.jobs);
    need(t.jobs.length===1 && t.jobs[0].status==="queued" && t.jobs[0].steps.length===0 &&
      !t.jobs[0].runner_name && t.jobs[0].runner_id===0,"actual unassigned queued target "+id,t.jobs[0]);
  }
  const dptr=targets.find(x=>x.run_id===50565526262);
  need(dptr.run_status==="completed"&&dptr.run_conclusion==="success"&&dptr.jobs.length===1&&dptr.jobs[0].conclusion==="success",
    "dptr exact official success; not payload qualification",dptr.jobs[0].job_id);
  need(dptr.artifacts.length===1 && dptr.artifacts[0].id===17344668147,"dptr exact artifact",dptr.artifacts);
  const w=targets.find(x=>x.run_id===50555634386),wc=controls[50555634386];
  const prep=w.jobs.find(x=>x.name==="prepare"),deliver=wc.jobs.find(x=>x.key==="deliver"),w4=w.jobs.find(x=>x.job_id===155998393560);
  need(prep?.conclusion==="success"&&same(deliver.needs,["prepare"])&&deliver.strategy["max-parallel"]===2,
    "1071 dependency completed and literal matrix cap two", {prepare:prep?.conclusion,deliver});
  need(w.run_status==="queued"&&w4.status==="completed"&&w4.conclusion==="success","parent queued while W4 completed", {run:w.run_status,W4:w4});
  const earlierW4=jobRows("jobs-50555634386").find(x=>x.id===155998393560);
  need(earlierW4.status==="in_progress" && !!earlierW4.runner_name, "earlier full W4 running snapshot retained", earlierW4.status);
  const groupPairs=[];
  for(const p of input.workflow_concurrency_pairs){
    const a=run(p.older),b=run(p.newer),ca=controls[p.older],cb=controls[p.newer];
    need(a.event==="push"&&b.event==="push"&&a.head_branch==="main"&&b.head_branch==="main","same literal push/main group inputs "+p.older,{a:a.event,b:b.event});
    need(ca.complete_top_level_concurrency && cb.complete_top_level_concurrency,"both complete concurrency sources "+p.older,null);
    const evalGroup=(c,r)=>c.complete_top_level_concurrency.group.replaceAll("\${{ github.workflow }}",r.name).replaceAll("\${{ github.event_name }}",r.event).replaceAll("\${{ github.ref }}","refs/heads/"+r.head_branch);
    const ga=evalGroup(ca,a),gb=evalGroup(cb,b);
    need(!ga.includes("\${{") && ga.toLowerCase()===gb.toLowerCase(),"exact evaluated same group "+p.older,{ga,gb});
    need(b.status==="pending"&&jobRows("jobs-"+b.id).length===0,"newer pending run without instantiated jobs "+b.id,b.status);
    groupPairs.push({older_run:a.id,older_status:a.status,newer_run:b.id,newer_status:b.status,group:ga,
      complete_older_control:ca.complete_top_level_concurrency,complete_newer_control:cb.complete_top_level_concurrency,
      older_jobs:jobRows("jobs-"+a.id).map(x=>({id:x.id,name:x.name,status:x.status,conclusion:x.conclusion,runner_name:x.runner_name})),
      interpretation:"The same group is a real source serialization constraint; API metadata does not expose a separate queue-reason field or prove this is the only scheduling constraint."});
  }
  const queued=parsed["repo-queued-1"], inprogress=parsed["repo-in_progress-1"];
  need(queued.total_count===queued.workflow_runs.length,"complete first queued listing",queued.total_count);
  const allJobs=queued.workflow_runs.flatMap(r=>jobRows("jobs-"+r.id).map(j=>({parent_run_id:r.id,parent_run_status:r.status,job_id:j.id,name:j.name,status:j.status,conclusion:j.conclusion,runner_name:j.runner_name,labels:j.labels})));
  const counts={};for(const j of allJobs)counts[j.status]=(counts[j.status]||0)+1;
  const active=allJobs.filter(x=>x.status==="in_progress");
  need(inprogress.total_count===0&&inprogress.workflow_runs.length===0&&active.length===2,"run-filter zero does not mean no active jobs",active);
  const original35=input.original35_runs.map(id=>({run:run(id),control:controls[id]}));
  need(new Set(original35.map(x=>x.control.source_identity.sha256)).size===1,"four exact identical original35 workflow texts",original35.map(x=>x.control.source_identity));
  need(original35.every(x=>x.control.complete_top_level_concurrency===null&&x.control.jobs.every(j=>j.needs===null&&j.strategy===null)),
    "original35 four copies lack source coalescing",original35.map(x=>x.run.id));
  const failures=input.complete_evidence.filter(x=>x.kind==="complete_connector_response").map(row=>{
    const v=parsed[row.key],s=v.structuredContent;
    need(v.isError===true && s.error_code==="INVALID_ARGUMENT" && s.error.includes("not an allowed public GitHub repository or search endpoint"),
      "actual connector URL allowlist rejection "+row.key,s);
    return {key:row.key,url:row.url,complete_response_identity:{blob:row.pin.blob,bytes:row.pin.bytes,sha256:row.pin.sha256},error_code:s.error_code,error:s.error};
  });
  return {schema:"heptatorch.actions.queue-diagnosis.result.v1",status:"READ_ONLY_SOURCE_AND_OFFICIAL_METADATA_DIAGNOSIS",
    scope:{repository:input.repository,atomic_snapshot:false,original_job_logs_read:0,artifacts_downloaded:0,native_or_archive_execution:false,
      cancel_calls:0,rerun_calls:0,dispatch_calls:0,ref_writes:0,immutable_evidence_blobs_only:true,queue_reason_or_quota_inferred:false},
    complete_evidence:evidence,complete_workflow_controls:controls,target_runs:targets,
    first_repository_snapshot:{queued_run_count:queued.workflow_runs.length,all_jobs_count:allJobs.length,job_status_counts:counts,
      complete_job_status_rows:allJobs,run_level_in_progress_count:inprogress.total_count,actual_active_jobs_with_queued_parents:active},
    later_pending_endpoint_discrepancy:{
      first_reported_total:parsed["repo-pending-1"].total_count,first_returned_rows:parsed["repo-pending-1"].workflow_runs.length,
      page2_reported_total:parsed["repo-pending-2"].total_count,page2_returned_rows:parsed["repo-pending-2"].workflow_runs.length,
      interpretation:"Separate requests are not an atomic census. Preserve all values; do not claim the larger total is an observed population."},
    exact_workflow_concurrency_pairs:groupPairs,
    original35_duplicate_workflow_candidates:original35.map(x=>({run_id:x.run.id,head_sha:x.run.head_sha,created_at:x.run.created_at,status:x.run.status,
      complete_workflow_identity:x.control.source_identity,complete_candidate_input_identity_equal:"NOT_ESTABLISHED"})),
    connector_limitations:failures,
    conclusions:[
      "dptr has official terminal success and its full artifact identity is preserved; actual payload qualification belongs to the separate receiver.",
      "1071 W4 progressed from an assigned in-progress job to terminal success while the parent run continued to report queued; inspect jobs, not only run filters.",
      "Generator64 and Tensor receiver are queued with no assigned runner and zero steps. Their exact sources define no needs, concurrency, matrix, environment approval, or special self-hosted labels.",
      "Four newer main-branch workflows match real older workflow concurrency groups; those pending runs have no instantiated jobs.",
      "1071 max-parallel=2 and Current Runtime transport max-parallel=4 constrain their own matrices. Neither proves a repository-wide or organization-wide runner cap.",
      "Four original35 runs use identical workflow source and entry pins, but complete candidate input equality has not been established.",
      "The connector rejected check-run and runner-inventory URLs before an allowed endpoint request. This is not evidence of GitHub account permissions, billing, quota, or an outage."
    ],
    actionable_next_steps:[
      {priority:1,action:"Use the already successful dptr artifact and W4 terminal evidence; do not rerun the completed producers.",execution:"handoffs already supplied; no payload read in this task"},
      {priority:2,action:"Inspect Settings → Actions → Runners → GitHub-hosted runners, including Active jobs and All jobs usage, using an authorized organization/repository view.",execution:"read-only UI/admin follow-up; connector cannot expose this data",reason:"This can distinguish an actual organization-wide concurrency constraint from other scheduling causes without guessing."},
      {priority:3,action:"For the four main-branch groups, retain current in-flight evidence and track the older run's remaining jobs; a new push does not remove its cancel-in-progress=false push serialization.",execution:"no workflow or queue mutation performed"},
      {priority:4,action:"Before any future de-duplication policy for original35 source checks, compare the complete pinned inputs of all four candidate runs and explicitly decide whether older evidence may be superseded.",execution:"proposal only; no cancellation or source edit"},
      {priority:5,action:"Keep the supported ubuntu-24.04 label for Generator64 and Tensor receiver unless runner availability evidence identifies a specific incompatible requirement.",execution:"no speculative runner change"}
    ],
    official_documentation:input.official_documentation,
    checks:{count:checks.length,all_passed:checks.every(x=>x.pass),complete:checks}};
}