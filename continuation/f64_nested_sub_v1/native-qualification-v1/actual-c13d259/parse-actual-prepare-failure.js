function createNestedPrepareFailureEvidence(H) {
 function run(I,B) {
  const checks=[];function need(v,label){if(!v)throw Error(label);checks.push({label,passed:true});}
  function read(p){const raw=B[p.blob_sha];need(typeof raw==="string","whole input "+p.path);const id=H.identity(raw);need(["blob_sha","bytes","sha256"].every(k=>id[k]===p[k]),"three identities "+p.path);return raw;}
  const terminal=read(I.terminal),R=JSON.parse(read(I.run)),J=JSON.parse(read(I.jobs)),A=JSON.parse(read(I.artifacts));
  const prepare=read(I.prepare),activator=read(I.activator),job=J.jobs.find(x=>x.id===I.job_id);
  need(R.id===I.run_id&&R.head_sha===I.head_sha&&R.path===I.workflow_path,"actual immutable run identity");
  need(R.status==="completed"&&R.conclusion==="failure"&&job&&job.run_id===R.id&&job.head_sha===I.head_sha&&job.status==="completed"&&job.conclusion==="failure","actual completed failed run and job");
  const steps=job.steps;
  for(const n of [4,5,6,7])need(steps.find(x=>x.number===n)?.conclusion==="success","actual prior step "+n+" success");
  need(steps.find(x=>x.number===8)?.conclusion==="failure","actual prepare step8 failure");
  need(steps.filter(x=>x.number>=9&&x.number<=17).every(x=>x.conclusion==="skipped"),"candidate graph/build/Owner phases skipped");
  const lines=terminal.split(/\r?\n/),actual=[];let group=0;
  for(let i=0;i<lines.length;i++){const text=lines[i].replace(/^\d{4}-\d\d-\d\dT\S+\s/,"");if(text.startsWith("##[group]")){group++;continue;}if(text==="##[endgroup]"){group=Math.max(0,group-1);continue;}if(!group)actual.push({line:i+1,text,original:lines[i]});}
  const first=actual.findIndex(x=>x.text==="Traceback (most recent call last):");need(first>=0,"actual traceback outside echoed workflow commands");
  const tail=actual.findIndex((x,i)=>i>=first&&x.text==="ValueError: original activation changes only its exact three fields");need(tail>=first,"exact actual terminal exception");
  const trace=actual.slice(first,tail+1);need(trace.some(x=>x.text.includes("line 61, in main"))&&trace.some(x=>x.text.includes("prepare.py")),"actual prepare source frame");
  const wrong='changed = {"native_execution_enabled", "source_publication", "actual_source_qualification"}',correct='changed = {"native_execution_enabled", "status", "actual_source_qualification"}';
  need(prepare.split(wrong).length===2,"unique actual incorrect prepare field set");
  need(activator.includes('ACTIVE_FIELDS = ("native_execution_enabled", "actual_source_qualification", "status")'),"whole original activator exact three fields");
  need(activator.includes("status=ACTIVE_STATUS"),"actual derivation changes status");
  need(actual.some(x=>x.text.includes('"status": "PASS_ORIGINAL4005_SOURCE_ADMISSION_BEFORE_COMPILER"')),"original complete source admission observed");
  need(actual.some(x=>x.text.includes('"status": "PASS_COMPLETE_MSE_SCALAR_VIEW44_NATIVE_SOURCE_PREPARATION_ONLY"')),"original source preparation marker observed");
  need(H.identity(prepare.replace(wrong,correct)).blob_sha===I.corrected_prepare.blob_sha,"minimal correction exact saved afterimage");
  return {schema:"heptatorch.actual.nested-sub-prepare-failure.v1",run_id:R.id,job_id:job.id,head_sha:R.head_sha,workflow_path:R.path,run_conclusion:R.conclusion,job_conclusion:job.conclusion,terminal_identity:H.identity(terminal),check_count:checks.length,checks,complete_steps:steps,complete_actual_traceback_lines:trace,complete_actual_pass_markers:actual.filter(x=>/^PASS_/.test(x.text)||/"status":\s*"PASS_/.test(x.text)),actual_completed_layers:{original_SOURCE_activation:true,original_SOURCE_admission_before_compiler:true,candidate_SOURCE_graph:false,candidate_compiler:false,candidate_two_cold_objects:false,candidate_ELF:false,candidate_27_Owner_cases:false},root_cause_source_inference:{before_prepare:I.prepare,original_activator:I.activator,wrong_changed_fields:["native_execution_enabled","source_publication","actual_source_qualification"],actual_changed_fields:["native_execution_enabled","actual_source_qualification","status"],top_level_source_publication_must_remain_in_unchanged_whole_comparison:true,active_contract_artifact_body_retrieved:false,minimum_correction:I.corrected_prepare,complete_forward_inverse:I.fix_component,corrected_CPython_or_native_executed:false},artifact_metadata:A,artifact_archive_downloaded:false,qualification_granted:false,old_image_qualification_transferred:false};
 }
 return {run};
}
