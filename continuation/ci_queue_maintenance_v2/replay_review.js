return async function replay({read, identity}) {
  const pins = {"plan":{"path":"continuation/ci_queue_maintenance_v2/superseded-runs-plan.json","blob_sha":"95e1484afbc26919535ccabd1b07b805bddab087","bytes":188610,"sha256":"07e2186792967f6125219a718fe106a3cd6ecfd864b672b21c795016203b4aa9"},"worker":{"path":"continuation/ci_queue_maintenance_v2/cancel_superseded_runs.js","blob_sha":"ef92d1775a7967ef076960da5d050570dba2030f","bytes":14403,"sha256":"b36bf5c0c09867e0e612cde11f14fe7c25660dd5f8a21440116c7b34b25ee540"},"workflow":{"path":".github/workflows/hia-retire-fixed-obsolete-codeql.yml","blob_sha":"60bf26fcf7dd2fedfc5f97e66ebddb40bae786a8","bytes":18305,"sha256":"01bd80ad42607f67edfc965f2f84dbcb3fcf04042be73eccd640788752ad1bb1"},"derivation":{"path":"continuation/ci_queue_maintenance_v2/complete-derivation.json","blob_sha":"cf44ca9aedc8ae9602f4c2fa3f83cb2dc05b4364","bytes":47034,"sha256":"d08f5de014839f2e0dd9fc832e132de6c66558a9e7a6ce2c52c48653bac74649"}};
  const bodies = {};
  for (const [key, pin] of Object.entries(pins)) {
    const raw = await read(pin);
    const got = identity(raw);
    if (got.blob_sha !== pin.blob_sha || got.bytes !== pin.bytes || got.sha256 !== pin.sha256) throw Error("whole " + key);
    bodies[key] = raw;
  }
  const plan = JSON.parse(bodies.plan), derivation = JSON.parse(bodies.derivation);
  let literalGroups = 0;
  for (const route of derivation.groups) {
    const before = await read(route.before), after = await read(route.after);
    let forward = before;
    for (const edit of route.edits) {
      if (edit.count !== 1 || forward.split(edit.before).length !== 2) throw Error("unique full forward");
      forward = forward.replace(edit.before, edit.after); literalGroups++;
    }
    if (forward !== after) throw Error("complete forward identity");
    let inverse = after;
    for (const edit of [...route.edits].reverse()) {
      if (inverse.split(edit.after).length !== 2) throw Error("unique full inverse");
      inverse = inverse.replace(edit.after, edit.before);
    }
    if (inverse !== before) throw Error("complete inverse identity");
  }
  const marker = "          script: |\n";
  const start = bodies.workflow.indexOf(marker) + marker.length;
  const end = bodies.workflow.indexOf("      - name: Preserve all decisions and API readbacks", start);
  const embedded = bodies.workflow.slice(start, end).split("\n").map(line => line.startsWith("            ") ? line.slice(12) : line).join("\n");
  if (embedded !== bodies.worker) throw Error("whole inline worker equality");
  const AsyncFunction = Object.getPrototypeOf(async function(){}).constructor;
  new AsyncFunction("github", "context", "core", "require", "process", "Buffer", bodies.worker);
  for (const required of ["runs-on: ubuntu-slim", "timeout-minutes: 14", "retries: 0", "actions: write",
    "actions/github-script@ed597411d8f924073f98dfc5c65a23a2325f34cd", "actions/upload-artifact@ea165f8d65b6e75b540449e92b4886f43607fa02"])
    if (!bodies.workflow.includes(required)) throw Error("preserved workflow " + required);
  if (/forceCancelWorkflowRun|force-cancel|rerunWorkflow/.test(bodies.worker)) throw Error("forbidden action");
  const guard = bodies.worker.slice(0, bodies.worker.indexOf("\n\nconst fs ="));
  const repository = plan.repository;
  const observed = (row, status) => ({...row, status, conclusion:null,
    repository:{full_name:repository}, head_repository:{full_name:repository}});
  const codeqlRuns = plan.targets.filter(x=>x.kind==="obsolete_codeql").map(x=>observed(x,x.observed_status));
  const sourceExpected = plan.targets.find(x=>x.kind==="superseded_source");
  const sourceOld = observed(sourceExpected,sourceExpected.observed_status);
  const codeqlBaseline = observed(plan.baselines.codeql_main,"queued");
  const sourceNew = observed(plan.baselines.metadata_source,"pending");
  const sourceJobs = {total_count:sourceExpected.observed_jobs.length,jobs:sourceExpected.observed_jobs};
  const comparisons = Object.fromEntries(plan.targets.map(row=>[row.head_sha,{
    status:row.ancestry.status,ahead_by:row.ancestry.ahead_by,behind_by:row.ancestry.behind_by,
    base_commit:{sha:row.ancestry.base_commit},merge_base_commit:{sha:row.ancestry.merge_base_commit},
    html_url:"https://github.com/"+repository+"/compare/"+row.ancestry.base+"..."+row.ancestry.head
  }]));
  const result = Function("guard","plan","codeqlRuns","sourceOld","codeqlBaseline","sourceNew","sourceJobs","comparisons","const decide=Function(guard+\";return cancellationDecision;\")();\nconst repo=plan.repository,runs=new Map(codeqlRuns.map(r=>[r.id,r]));runs.set(sourceOld.id,sourceOld);\nconst anchors={codeql_main:codeqlBaseline,metadata_source:sourceNew},checks=[];\nfunction test(name,args,want){const got=decide(...args);if(got!==want)throw Error(name+\": \"+got+\" != \"+want);checks.push({name,expected:want,actual:got});}\nfor(const t of plan.targets){test(\"actual-fixed-target-\"+t.id,[runs.get(t.id),t,anchors[t.baseline],plan.baselines[t.baseline],comparisons[t.head_sha],repo,t.kind===\"superseded_source\"?sourceJobs:null],t.kind===\"superseded_source\"?\"cancel-exact-superseded-source\":\"cancel-obsolete-run\");}\nconst ct=plan.targets.find(x=>x.kind===\"obsolete_codeql\"),cr=runs.get(ct.id),ca=anchors.codeql_main,cc=comparisons[ct.head_sha];\nconst st=plan.targets[0],sr=runs.get(st.id),sa=anchors.metadata_source,sc=comparisons[st.head_sha],clone=x=>JSON.parse(JSON.stringify(x));\nfunction argsSource(){return clone([sr,st,sa,plan.baselines.metadata_source,sc,repo,sourceJobs]);}\nfunction argsCode(){return clone([cr,ct,ca,plan.baselines.codeql_main,cc,repo,null]);}\nfor(const key of [\"id\",\"head_sha\",\"head_branch\",\"path\",\"workflow_id\",\"event\",\"run_attempt\",\"run_number\",\"name\",\"created_at\"]){const x=argsCode();x[0][key]=typeof x[0][key]===\"number\"?x[0][key]+1:x[0][key]+\"x\";test(\"changed-target-\"+key,x,\"run-identity-changed\");}\nfor(const key of [\"repository\",\"head_repository\"]){const x=argsCode();x[0][key].full_name=\"other/repo\";test(\"target-\"+key,x,\"run-identity-changed\");}\n{const x=argsCode();x[0].status=\"completed\";test(\"completed-no-cancel\",x,\"already-completed\");}\n{const x=argsCode();x[0].status=\"waiting\";test(\"codeql-not-queued-or-running\",x,\"outside-codeql-domain\");}\nfor(const key of [\"repository\",\"head_repository\"]){const x=argsCode();x[2][key].full_name=\"other/repo\";test(\"superseding-\"+key,x,\"superseding-run-invalid\");}\nfor(const [key,value]of [[\"head_branch\",\"other\"],[\"workflow_id\",999],[\"path\",\".github/workflows/native.yml\"],[\"head_sha\",\"bad\"],[\"status\",\"waiting\"],[\"conclusion\",\"cancelled\"]]){const x=argsCode();x[2][key]=value;test(\"superseding-invalid-\"+key,x,\"superseding-run-invalid\");}\n{const x=argsCode();x[2].head_sha=x[0].head_sha;test(\"latest-head-preserved\",x,\"latest-scan-preserved\");}\n{const x=argsCode();x[2].run_number=x[0].run_number;test(\"not-newer-number\",x,\"not-newer-same-branch-run\");}\n{const x=argsCode();x[2].created_at=x[0].created_at;test(\"not-newer-time\",x,\"not-newer-same-branch-run\");}\n{const x=argsCode();x[2].id+=1;test(\"same-number-different-anchor\",x,\"fixed-baseline-changed\");}\nfor(const [key,value]of [[\"status\",\"diverged\"],[\"behind_by\",1],[\"ahead_by\",0],[\"ahead_by\",1.5],[\"html_url\",\"https://github.com/other/repo\"]]){const x=argsCode();x[4][key]=value;test(\"comparison-\"+key+\"-\"+String(value),x,\"not-obsolete-ancestor\");}\nfor(const key of [\"base_commit\",\"merge_base_commit\"]){const x=argsCode();x[4][key].sha=\"0\".repeat(40);test(\"comparison-\"+key,x,\"not-obsolete-ancestor\");}\n{const x=argsCode();x[1].kind=\"functional_native\";test(\"functional-kind-denied\",x,\"outside-fixed-kind\");}\n{const x=argsCode();x[0].path=x[1].path=x[2].path=x[3].path=\".github/workflows/any-native.yml\";test(\"different-functional-path-denied\",x,\"outside-codeql-domain\");}\n{const x=argsSource();x[0].status=\"in_progress\";test(\"source-started\",x,\"outside-exact-source-exception\");}\nfor(const [key,value]of [[\"runner_id\",7],[\"status\",\"in_progress\"],[\"steps\",[{}]],[\"id\",123],[\"run_id\",123],[\"head_sha\",\"0\".repeat(40)]]){const x=argsSource();x[6].jobs[0][key]=value;test(\"source-job-\"+key,x,\"source-started-or-job-changed\");}\n{const x=argsSource();x[6].total_count=2;test(\"source-extra-job\",x,\"source-job-shape-changed\");}\n{const x=argsSource();x[2].id+=1;test(\"source-baseline-id-changed\",x,\"fixed-baseline-changed\");}\n{const x=argsSource();x[2].run_number+=1;x[2].id+=1;x[2].created_at=\"2026-12-24T11:00:00Z\";test(\"source-other-successor-denied\",x,\"outside-exact-source-exception\");}\n{const x=argsCode();x[2].run_number+=1;x[2].id+=1;x[2].created_at=\"2026-12-24T11:00:00Z\";x[2].head_sha=\"1\".repeat(40);x[4].html_url=\"https://github.com/\"+repo+\"/compare/\"+x[0].head_sha+\"...\"+x[2].head_sha;test(\"newer-live-codeql-with-fresh-ancestry\",x,\"cancel-obsolete-run\");}\n{const x=argsSource();x[2].status=\"completed\";x[2].conclusion=\"cancelled\";test(\"source-baseline-auto-superseded-preserved\",x,\"cancel-exact-superseded-source\");}\nreturn {schema:\"heptatorch.ci.superseded-runs.guard-review.v2\",status:\"PASS_PREPARATION_AND_DECISION_CONTROLS_ONLY\",checks:checks.length,actual_fixed_targets:plan.targets.length,synthetic_cases:checks.length-plan.targets.length,rows:checks,actual_cancellation_executed:false,actions_workflow_executed:false};")(guard,plan,codeqlRuns,sourceOld,codeqlBaseline,sourceNew,sourceJobs,comparisons);
  return {...result,complete_literal_groups:literalGroups,whole_inline_worker_equal:true,
    whole_fixed_inputs:Object.values(pins),network_or_mutation_executed_by_review:false};
};
