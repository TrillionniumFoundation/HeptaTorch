function parseNestedSSAFailure(I,B,H){
"use strict";const checks=[];
function need(v,m){if(!v)throw Error(m);checks.push(m);}
function read(p){const raw=B[p.blob_sha];need(typeof raw==="string","complete physical input "+p.path);const a=H.identity(raw);need(["blob_sha","bytes","sha256"].every(k=>a[k]===p[k]),"whole three identities "+p.path);return raw;}
const run=JSON.parse(read(I.run)),jobs=JSON.parse(read(I.jobs)),tool=JSON.parse(read(I.complete_tool_return)),terminal=read(I.complete_terminal);
need(tool.isError===false&&tool.structuredContent.content===terminal,"complete original tool content exactly equals preserved terminal");
need(run.id===I.expected.run_id&&run.head_sha===I.expected.head_sha&&run.path===I.expected.path,"actual exact run head workflow identity");
need(run.status==="completed"&&run.conclusion==="failure","actual terminal run failed");
need(jobs.total_count===1&&jobs.jobs.length===1,"one actual native job");
const job=jobs.jobs[0];need(job.id===I.expected.job_id&&job.name==="native"&&job.status==="completed"&&job.conclusion==="failure","actual terminal job failed");
const failures=job.steps.filter(s=>s.conclusion==="failure");
need(failures.length===1&&failures[0].number===I.expected.failed_step&&failures[0].name==="Prepare all64 isolated nested units under the original SOURCE predicates","exact one candidate preparation failure");
need(job.steps.filter(s=>s.number<I.expected.failed_step).every(s=>s.status==="completed"&&s.conclusion==="success"),"all actual prerequisite steps succeeded");
const build=job.steps.find(s=>s.name==="Build both isolated cold images and prepare the unchanged original Owner probe");
need(build&&build.conclusion==="skipped","both candidate cold images were not compiled");
const executions=job.steps.filter(s=>/^Execute (all27 isolated native cases|independent bounded allocation rollback) with cold image [ab]$/.test(s.name));
need(executions.length===2&&executions.every(s=>s.conclusion==="skipped"),"both candidate native numerical executions were skipped");
const lines=terminal.split("\n"),plain=lines.map(l=>l.replace(/^\uFEFF/,"").replace(/^\d{4}-\d\d-\d\dT\d\d:\d\d:\d\d\.\d+Z /,""));
const failuresAt=plain.flatMap((v,i)=>v==="ValueError: unique SSA definitions: f64ad_chain_check"?[i]:[]);
need(failuresAt.length===1,"one actual original strict SSA exception");
const index=failuresAt[0];let start=index;while(start>=0&&plain[start]!=="Traceback (most recent call last):")start--;
need(start>=0&&index-start<30,"complete bounded original traceback start");
const end=index+1;need(plain[end]==="##[error]Process completed with exit code 1.","actual failed process exit one");
const trace=lines.slice(start,end+1).join("\n")+"\n";
need(trace.includes('prepare.py", line 224, in main')&&trace.includes('structure.py", line 80, in check_function')&&trace.includes("structural.check_function(name, body)")&&trace.includes("len(definitions + parameters) == len(set(definitions + parameters))"),"exact original structural caller and strict predicate");
const statusNames=["PASS_FINITE_SOURCE_ACTIVATION_CONTROLS","PASS_COMPLETE_FIXTURE_FOUR_PYTHON_SOURCES_AND_ORIGINAL_NATIVE_COPY_ONLY","PASS_ACTUAL4005_SOURCE_BOUND_ACTIVE_TEMPLATE_ONLY","PASS_COMPLETE_MSE_SCALAR_VIEW44_NATIVE_SOURCE_PREPARATION_ONLY","PASS_ORIGINAL4005_SOURCE_ADMISSION_BEFORE_COMPILER"];
const statuses=statusNames.map(status=>({status,complete_actual_lines:plain.flatMap((s,i)=>!s.includes("\u001b")&&s.includes('"'+status+'"')?[{line_number:i+1,complete_raw_line:lines[i]}]:[])}));
for(const r of statuses)need(r.complete_actual_lines.length>=1,"observed actual baseline SOURCE status "+r.status);
const actualJSON=[];
for(let i=0;i<plain.length;i++){if(!plain[i].startsWith("{"))continue;try{const value=JSON.parse(plain[i]);actualJSON.push({line_number:i+1,complete_raw_line:lines[i],value});}catch{}}
const allocation=actualJSON.filter(r=>r.value.status==="PASS_ALLOCATION_CLASSIFICATION_AND_RAW_TRANSPORT_SOURCE_ONLY");
if(I.expected.allocation){need(allocation.length===1&&Array.isArray(allocation[0].value.cases)&&allocation[0].value.cases.length===31,"all31 complete actual allocation SOURCE controls");
const a=allocation[0].value;need(a.actual_CPython===true&&a.actual_HIA===false&&a.actual_native===false&&a.actual_Torch===false&&a.real_file_IO_and_full_transport===true,"actual file IO classification scope remains source only");}
else need(allocation.length===0,"Sub27 has no separate allocation SOURCE control claim");
return {schema:"heptatorch.nested-SSA.actual-closed-job-failure.v1",status:"ACTUAL_CANDIDATE_SOURCE_PREPARATION_FAILURE",checked:checks.length,complete_checks:checks,exact_run:{id:run.id,head_sha:run.head_sha,path:run.path,run_attempt:run.run_attempt,status:run.status,conclusion:run.conclusion,html_url:run.html_url},exact_job:job,complete_terminal_identity:H.identity(terminal),complete_tool_return_identity:I.complete_tool_return,complete_traceback:{first_line:start+1,last_line:end+1,raw:trace},actual_baseline_SOURCE_status_lines:statuses,complete_actual_single_line_JSON_reports:actualJSON,scope:{actual_CPython_prerequisites_executed:true,actual_original_baseline_SOURCE_admission_succeeded:true,candidate_SOURCE_preparation_succeeded:false,candidate_compiler_invoked:false,candidate_ELF_constructed:false,candidate_Owner_numerical_executed:false,candidate_Torch_executed:false,allocation31_SOURCE_controls_passed:I.expected.allocation,native_allocation_RLIMIT_controls_executed:false,full_PyTorch_compatibility:false},retrieval:{original_tool_return_preserved_before_parsing:true,terminal_fetched_once:true,terminal_truncated_by_parser:false,old_failure_not_overwritten_by_candidate_repair:true}};
}
