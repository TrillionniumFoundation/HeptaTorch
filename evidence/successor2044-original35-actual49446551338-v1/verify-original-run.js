function verifyCurrent35Actual(sdk, H) {
  function need(v,m){if(!v)throw Error(m);}
  const run=JSON.parse(sdk.run_api.structuredContent.content);
  const jobs=sdk.jobs_api.structuredContent.jobs;
  const log=sdk.log_api.structuredContent.content;
  const artifacts=sdk.artifacts_api.structuredContent.artifacts;
  need(run.id===49446551338&&run.head_sha==="37d39e664fb73b8ab11c67fd5552e08eb76a45e4"&&run.run_attempt===1&&run.event==="push"&&run.status==="completed"&&run.conclusion==="success","run terminal identity");
  need(jobs.length===1&&jobs[0].id===152209093233&&jobs[0].run_id===run.id&&jobs[0].status==="completed"&&jobs[0].conclusion==="success","job terminal identity");
  const steps=jobs[0].steps;
  need(steps.length===16&&steps.every(x=>x.status==="completed"&&(x.number===13?x.conclusion==="skipped":x.conclusion==="success")),"all original step outcomes");
  need(H.pin(log).bytes===209788&&H.pin(log).sha256==="058256f03e286c53e2f21bce186b0d51144820b38434a8190e4f281c37cc5a73","complete original log");
  const json=[];
  for(const [i,line]of log.split("\n").entries()){
    const m=line.match(/^(\d{4}-[^ ]+) (\{.*\})$/);
    if(m) { let v;try {v=JSON.parse(m[2]);}catch{continue;}json.push({line:i+1,timestamp:m[1],raw:m[2],value:v});}
  }
  need(json.length===14,"complete JSON row census");
  function one(key,value){const xs=json.filter(x=>x.value[key]===value);need(xs.length===1,"unique "+key+":"+value);return xs[0].value;}
  const pre=one("status","PASS73_SOURCE_INPUTS_AND_PYTHON_PARSE_ONLY");
  need(pre.source_count===73&&pre.Torch_executed===false&&pre.native_executed===false,"pre-source");
  const cold=one("status","PASS_PINNED_TOOLCHAIN_COLD_DISCOVERY_ONLY");
  const source="7658d895045f6e1ea2b57c6814a1defffacb865be81cb7f939bc58c187ee069a",elf="061d6502c891b1baf1e0fb7bbdf71d5bec4b58daf3d2d3bad1db3fc5dc8c9a14";
  need(cold.source_sha256===source&&cold.source_bytes===6413558&&cold.native_sha256===elf&&cold.native_bytes===7864320&&cold.units===37&&cold.tool_processes===38&&cold.result_executable_executed===false,"cold identity");
  const original=one("schema","heptatorch.live-pytorch-owned-tensor-objects-v3.v1");
  need(original.status==="PASS"&&original.cases===35&&original.frames===6344&&original.compared_values===2590274,"original finite comparator result");
  const bound=one("status","PASS_EXACT_ORIGINAL_AND_ADDITIVE_REPORT_BINDING");
  need(bound.cases===35&&bound.oracle_provenance_checks===11&&bound.preserved_explicit_state_version_differences===283&&bound.full_rewrite_complete===false,"explicit Version gap retained");
  const q=one("schema","heptatorch.successor2044.inherited-original35.v1");
  need(q.status==="PASS_SUCCESSOR_ORIGINAL35_ONLY"&&q.source_sha256===source&&q.native_sha256===elf&&q.cases===35&&q.frames===6344&&q.compared_values===2590274&&q.positive_controls===4&&q.negative_controls===18&&q.oracle_provenance_checks===11&&q.preserved_explicit_state_version_differences===283&&q.error===null,"qualification counts");
  need(q.changed_inputs.length===0&&q.all_bound_inputs_unchanged===true&&q.all_partial_outputs_preserved===true&&JSON.stringify(q.groups)==='["current35"]',"full input and group relation");
  for(const k of ["all35_groups_qualified","f64_view1124_qualified","full_pytorch_rewrite_complete","default_runtime_changed","historical_numeric_results_transferred"])need(q[k]===false,"scope boundary "+k);
  const post=one("schema","heptatorch.successor2044.original35-ci-after.v1");
  need(post.status==="PASS_ORIGINAL35_SAME_SUCCESSOR_ONLY"&&post.errors.length===0&&post.source_count===73&&post.source_inputs_unchanged===true,"post current source");
  need(post.cold.full_artifacts===117&&post.cold.objects===37&&post.cold.tool_processes===38&&post.cold.source_sha256===source&&post.cold.native_sha256===elf,"post full artifacts");
  const archive=one("status","EVIDENCE_ARCHIVED");
  need(archive.members===39074&&archive.missing_inputs.length===0&&archive.archive_sha256==="7019ec129c19a2860a2a64b10577532dd832b7c4b92f739ed166f32f3cc943a5","archive producer report");
  need(artifacts.length===1,"artifact census");
  const a=artifacts[0];
  need(a.id===16836126791&&a.name==="successor2044-original35-49446551338-1"&&a.size_in_bytes===741792595&&a.expired===false&&a.digest==="sha256:da4d5bdb8d988d8fcd5a7588bc4d2e4a6324fb1fd831930e87bd8a10c9a74896"&&a.workflow_run.id===run.id&&a.workflow_run.head_sha===run.head_sha,"artifact API identity");
  need(log.includes("Artifact ID 16836126791")&&log.includes(a.digest.slice(7)),"artifact original upload relation");
  return {schema:"heptatorch.successor2044.current35-actual-log-review.v1",status:"PASS_ORIGINAL_FINITE_GATES_WITH_OPEN_VERSION_GAP",run:run.id,job:jobs[0].id,head:run.head_sha,attempt:1,terminal:"success",complete_log:H.pin(log),json_rows:json.map(x=>({line:x.line,timestamp:x.timestamp,...H.pin(x.raw),schema:x.value.schema??null,status:x.value.status??null})),qualification:q,post,artifact_api:a,artifact_bytes_downloaded:false,full_original_records_independently_replayed_here:false,exact_283_difference_tuples_read:false,Version_gap:"OPEN: original comparator preserves 283 explicit-state Version differences; this result is not complete PyTorch semantic equality.",remaining_groups_and_F64_credit:false,extra_execution:false};
}
