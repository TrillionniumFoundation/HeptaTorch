function parseFourNestedEntryTerminals(I,B,H){
"use strict";const checks=[];function need(ok,label){if(!ok)throw Error(label);checks.push({label,status:"PASS"});}
const same=(a,b)=>["blob_sha","bytes","sha256"].every(k=>a[k]===b[k]);
function read(pin){const raw=B[pin.blob_sha];need(typeof raw==="string"&&same(H.identity(raw),pin),"complete immutable input "+pin.path);return raw;}
need(I.schema==="heptatorch.nested-entry.actual-four-terminal-parser-input.v1","fixed input schema");need(I.head_sha==="c48968ce106f5a6f262e1f8f2b5c831a06aef1b8"&&I.families.length===4,"four actual exact-head families");
const families=[];
for(const row of I.families){
 const M=JSON.parse(read(row.metadata)),raw=read(row.complete_terminal),T=JSON.parse(read(row.complete_original_tool_return)),A=JSON.parse(read(row.artifacts_metadata));
 need(M.run_id===row.run_id&&M.job_id===row.job_id&&M.head_sha===I.head_sha&&M.fetch_count===1,"whole saved custody context "+row.family);
 need(T.structuredContent.content===raw,"complete original tool terminal equals preserved UTF8 "+row.family);
 const run=M.run,jobs=M.jobs.jobs;need(run.id===row.run_id&&run.head_sha===I.head_sha&&run.status==="completed"&&run.conclusion==="failure","actual complete failed run "+row.family);
 need(run.path===M.workflow_path&&run.event==="push"&&run.head_branch==="hia/continuation-20261215","actual workflow trigger and path "+row.family);
 const job=jobs.find(j=>j.id===row.job_id);need(!!job&&job.run_id===row.run_id&&job.head_sha===I.head_sha&&job.status==="completed"&&job.conclusion==="failure","actual complete failed job "+row.family);
 const steps=job.steps;need(steps.every(s=>s.status==="completed"),"all actual steps terminal "+row.family);
 for(let n=1;n<=14;n++){const s=steps.find(s=>s.number===n);need(!!s&&s.conclusion==="success","actual successful prerequisite step "+row.family+"/"+n);}
 for(const n of [15,16,17])need(steps.find(s=>s.number===n)?.conclusion==="failure","actual failed suite/join step "+row.family+"/"+n);
 for(const n of [18,19])need(steps.find(s=>s.number===n)?.conclusion==="success","complete failure preservation/upload step "+row.family+"/"+n);
 const lines=raw.split("\n").map((original,i)=>{const m=/^([0-9T:.\-]+Z) (.*)$/.exec(original);return {line:i+1,original,timestamp:m?m[1]:null,text:m?m[2]:original};});
 const actualJSON=[];for(const l of lines){if(l.text.includes("\u001b")||!l.text.startsWith("{"))continue;try{const value=JSON.parse(l.text);actualJSON.push({...l,value});}catch{}}
 function single(status){const matches=actualJSON.filter(x=>x.value.status===status);need(matches.length===1,"one actual emitted "+status+"/"+row.family);return matches[0];}
 const source=single("PASS_ACTUAL_"+row.status_name+"_SOURCE_ONLY");
 need(source.value.actual_native===false&&source.value.candidate_source.bytes>13000000&&Number.isSafeInteger(source.value.all_calls)&&Number.isSafeInteger(source.value.external_calls),"actual source-only source and call census "+row.family);
 const cold=actualJSON.filter(x=>x.value.status==="PASS_NATIVE_BUILD_ONLY");
 need(cold.length===2,"two actual original cold build records "+row.family);
 for(const c of cold)need(c.value.functions===row.functions&&c.value.units_planned===64&&c.value.source_sha256===source.value.candidate_source.sha256&&c.value.runtime_qualified===false,"complete observed cold build source/census "+row.family);
 need(cold[0].value.native_sha256===cold[1].value.native_sha256,"same actual cold image hash "+row.family);
 const preparation=single("PASS_"+row.status_name+"_TWO_COLD_AND_ORIGINAL_OWNER_PREPARATION");
 need(preparation.value.image.sha256===cold[0].value.native_sha256&&preparation.value.native_application_executed===false&&preparation.value.actual_Torch===false,"build-only image and original Owner probe preparation "+row.family);
 const buildGate=single("PASS_"+row.status_name+"_SUPERVISED_BUILD");
 need(buildGate.value.phase==="build"&&buildGate.value.actual_native===false&&buildGate.value.numeric_qualification===false,"original complete build supervisor accepted "+row.family);
 const failedGates=actualJSON.filter(x=>x.value.status==="FAIL_"+row.status_name+"_SUPERVISED_RUN");
 need(failedGates.length===2&&failedGates.every(x=>x.value.phase==="run"&&x.value.actual_native===false&&x.value.numeric_qualification===false),"both actual application gates rejected "+row.family);
 const errors=lines.filter(l=>l.text==="ValueError: actual native status "+row.case_id+"/retain-value");
 need(errors.length===2,"both precise original retain-value assertion failures "+row.family);
 const tracebacks=[];
 for(let i=0;i<lines.length;i++){if(lines[i].text!=="Traceback (most recent call last):")continue;const block=[];for(let j=i;j<lines.length&&j<i+200;j++){block.push(lines[j]);if(j>i&&/^[A-Za-z_][\w.]*(?:Error|Exception)(?::.*)?$/.test(lines[j].text)){i=j;break;}}tracebacks.push({start_line:block[0].line,end_line:block.at(-1).line,complete_original_lines:block.map(l=>l.original),complete_text:block.map(l=>l.text).join("\n")+"\n"});}
 need(tracebacks.filter(t=>t.complete_text.includes("ValueError: actual native status "+row.case_id+"/retain-value")).length===2,"two complete native failure tracebacks "+row.family);
 const artifact=A.artifacts.find(a=>a.id===row.artifact_id);need(!!artifact&&artifact.workflow_run.id===row.run_id&&artifact.workflow_run.head_sha===I.head_sha&&artifact.expired===false,"exact existing uploaded artifact metadata "+row.family);
 need(artifact.size_in_bytes>6000000000&&/^sha256:[0-9a-f]{64}$/.test(artifact.digest),"complete archive identity supplied by GitHub "+row.family);
 families.push({family:row.family,run_id:row.run_id,job_id:row.job_id,head_sha:I.head_sha,workflow_path:run.path,actual_run_status:run.status,actual_run_conclusion:run.conclusion,actual_job_status:job.status,actual_job_conclusion:job.conclusion,complete_actual_steps:steps,complete_actual_emitted_JSON_records:actualJSON,complete_actual_tracebacks:tracebacks,actual_source_preparation:source,actual_two_cold_builds:cold,actual_image:preparation.value.image,actual_build_gate:buildGate,actual_failed_application_gates:failedGates,first_failure_step:steps.find(s=>s.conclusion==="failure"),precise_first_failure_case:row.case_id,precise_first_failure_operation:"retain-value",actual_status_value_not_present_in_console:true,actual_return_status:null,expected_return_status_not_rederived_here:true,complete_original_artifact_metadata:artifact,archive_bytes_downloaded_by_this_parser:false,terminal_pin:row.complete_terminal,full_tool_return_pin:row.complete_original_tool_return,scope:{actual_baseline_SOURCE_prerequisites_succeeded:true,actual_candidate_SOURCE_prerequisites_succeeded:true,actual_two_cold_build_step_succeeded:true,actual_original_Owner_probe_preparation_succeeded:true,application_suite_entered:true,complete_application_suite_passed:false,planned_case_count:row.planned_cases,complete_passed_case_count_not_reconstructed_from_partial_console:true,old_image_qualification_transferred:false,actual_Torch_numerical_comparison:false,full_PyTorch_qualification:false}});
}
return {schema:"heptatorch.nested-entry.actual-four-terminal-complete-return.v1",status:"PASS_COMPLETE_TERMINAL_PARSER_ORIGINAL_SUITE_FAILURES_UNCHANGED",input:I,check_count:checks.length,checks,families,actual_original_terminal_fetches:4,additional_terminal_fetches:0,compiler_rerun:false,native_suite_rerun:false,source_patch_performed:false,qualification_transferred:false};
}
