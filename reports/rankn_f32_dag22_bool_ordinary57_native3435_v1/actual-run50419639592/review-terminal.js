function inspectCombined22TerminalEvidence(input,identity){
"use strict";let checks=0;const need=(v,m)=>{checks++;if(!v)throw Error("combined22 terminal evidence: "+m);};
const run=JSON.parse(input.run_raw),jobs=JSON.parse(input.complete_jobs_raw),artifacts=JSON.parse(input.artifacts_raw).artifacts;
need(run.id===50419639592&&run.run_attempt===1&&run.head_sha==="665af54df3d146bd48b41fa6cb0774b9f5b0d05e"&&run.status==="completed"&&run.conclusion==="failure","exact original terminal run");
need(jobs.jobs.length===1,"one exact complete job");const job=jobs.jobs[0];
need(job.id===155566441972&&job.run_id===run.id&&job.run_attempt===1&&job.head_sha===run.head_sha&&job.status==="completed"&&job.conclusion==="failure","exact terminal job identity");
const byNumber=new Map(job.steps.map(s=>[s.number,s]));for(let i=1;i<=14;i++)need(byNumber.get(i)?.conclusion==="success","original step succeeded "+i);
need(byNumber.get(15)?.name==="Execute all22 unchanged matmul recipes on both new images and actual fixed Torch"&&byNumber.get(15)?.conclusion==="failure","exact original application comparison step failed");
for(let i=16;i<=22;i++)need(byNumber.get(i)?.conclusion==="success","complete original evidence archival step "+i);
const expected=[
[17283484235,"hia-bool-ordinary57-3435-native-50419639592-1",134226066,"sha256:cb4734acb0f24a53aedef0565b2c014ab59fc769a3fe31dfb3299a21a298318d"],
[17284732135,"hia-bool-ordinary57-3435-native22-50419639592-1",697004497,"sha256:20005c8653ac06ceaa085678038be5b0f1c032dbd17e668f66a5965e0027db93"]];
need(artifacts.length===2,"exact original two artifacts");
for(const[id,name,bytes,digest]of expected){const a=artifacts.find(x=>x.id===id);need(a&&a.name===name&&a.size_in_bytes===bytes&&a.digest===digest&&!a.expired&&a.workflow_run.id===run.id&&a.workflow_run.head_sha===run.head_sha,"whole official artifact metadata "+id);}
const logpin=identity(input.job_log_raw);need(logpin.bytes===2038541&&logpin.sha256==="b2e0df9806d8497eb3cf2ac1e116f0dbb4e2ad06587bc72a6e50843e1a37bb0c","whole terminal job log identity");
const events=[];for(const line of input.job_log_raw.split("\n")){const m=/^(\d{4}-\d{2}-\d{2}T\S+Z) (\{.*\})\r?$/.exec(line);if(!m)continue;let value;try{value=JSON.parse(m[2]);}catch{continue;}if(typeof value.schema==="string"&&value.schema.startsWith("heptatorch.rankn-f32-dag22-bool-ordinary57-affinity3435."))events.push({timestamp:m[1],value});}
const want=[
["reference","PASS_ALL_TWENTYTWO_ACTUAL_PINNED_AVX2_REFERENCE_TRAJECTORIES"],
["native","PASS_ALL_TWENTYTWO_BOOL_ORDINARY57_3435_DOUBLE_COLD_NATIVE_TRAJECTORIES"],
["native-pure","PASS_ALL_ORIGINAL_NATIVE_BYTES_AND_EOF"],
["qualification","FAIL_BOUNDED_ACTUAL_QUALIFICATION"],
["application","FAIL_BOUNDED_ACTUAL_APPLICATION"]];
const actualStages=[];for(const[suffix,status]of want){const found=events.filter(e=>e.value.schema==="heptatorch.rankn-f32-dag22-bool-ordinary57-affinity3435."+suffix+".v1");need(found.length===1&&found[0].value.status===status,"unique actual stdout stage "+suffix);actualStages.push(found[0]);}
need(actualStages[0].value.Torch_executed===true&&actualStages[1].value.native_executed===true&&actualStages[4].value.native_executed===true&&actualStages[4].value.Torch_executed===true,"actual application processes executed");
need(actualStages[3].value.qualification==="HOLD"&&actualStages[3].value.runtime_qualified===false&&actualStages[3].value.full_pytorch_rewrite_complete===false,"original failed qualification remains HOLD");
const assertion="AssertionError: actual Torch negative leaves the same unbound gradients as the native atomicity contract";
need(input.job_log_raw.includes(assertion)&&input.job_log_raw.includes('need(event["actual_all_leaf_gradients_none"] is True,'),"exact original failed negative gradient predicate");
const lines=input.job_log_raw.split("\n"),at=lines.findIndex(x=>x.includes(assertion));
return {schema:"heptatorch.combined22.actual50419639592.root-terminal-evidence.v1",status:"CONFIRMED_ACTUAL_QUALIFICATION_FAILURE",checks,run:{id:run.id,attempt:1,head:run.head_sha,status:run.status,conclusion:run.conclusion},job:{id:job.id,status:job.status,conclusion:job.conclusion},whole_job_log:logpin,actual_stdout_stages:actualStages,exact_assertion:assertion,complete_failure_context:lines.slice(at-13,at+18),actual_native_executed:true,actual_Torch_executed:true,original_two_cold_builds_succeeded:true,actual_all22_reference_completed:true,actual_both_native22_trajectories_completed:true,actual_native_byte_EOF_reader_passed:true,original_final_qualification_passed:false,actual_first_negative_case_not_in_stdout:true,actual_leaf_gradient_fields_received:false,official_artifact_metadata:artifacts,artifact_payloads_received:false,source_implementation_changed:false,qualification:"HOLD",scope:"Complete official terminal metadata and full decoded job log establish actual execution and the original comparison failure. Complete archived reports are still required to identify the first failing case and every original leaf gradient field. No assertion is removed and no successful qualification is inferred from process-level stage passes."};
}