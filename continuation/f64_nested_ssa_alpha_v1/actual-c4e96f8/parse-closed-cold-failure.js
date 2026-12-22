function parseClosedColdBuildFailure(I,B,H) {
"use strict";
const checks=[];
function need(v,m){if(!v)throw Error(m);checks.push(m);}
function read(p){const raw=B[p.blob_sha];need(typeof raw==="string","complete physical input "+p.path);const x=H.identity(raw);need(["blob_sha","bytes","sha256"].every(k=>x[k]===p[k]),"three complete identities "+p.path);return raw;}
need(I.schema==="heptatorch.closed-candidate-cold-failure-input.v1","fixed input schema");
const run=JSON.parse(read(I.run)),jobs=JSON.parse(read(I.jobs)),artifacts=JSON.parse(read(I.artifacts));
const wrapper=JSON.parse(read(I.complete_tool_return)),terminal=read(I.complete_terminal),E=I.expected;
need(wrapper.isError===false&&wrapper.structuredContent.content===terminal,"original tool result exactly contains the complete saved terminal");
need(run.id===E.run&&run.head_sha===E.head&&run.path===E.workflow,"actual run head and workflow");
need(run.status==="completed"&&run.conclusion==="failure","actual completed failed run");
need(jobs.total_count===1&&jobs.jobs.length===1,"complete single job metadata");
const job=jobs.jobs[0];
need(job.id===E.job&&job.run_id===E.run&&job.head_sha===E.head,"actual exact job identity");
need(job.status==="completed"&&job.conclusion==="failure","actual completed failed job");
const step=n=>{const a=job.steps.filter(x=>x.number===n);need(a.length===1,"unique actual step "+n);return a[0];};
need(step(E.source_step).conclusion==="success","actual complete candidate SOURCE preparation succeeded");
need(step(E.build_step).conclusion==="failure","actual isolated cold-build phase failed");
for(let n=E.build_step+1;n<=E.build_step+3;n++)need(step(n).conclusion==="skipped","actual numerical/join step skipped "+n);
for(let n=E.build_step-3;n<E.build_step;n++)need(step(n).conclusion==="success","actual fresh toolchain phase succeeded "+n);
need(step(E.build_step+4).conclusion==="success"&&step(E.build_step+5).conclusion==="success","failure diagnostics and whole archive upload completed");
const summaries=[],lines=terminal.split(/\r?\n/),jsonOpenLines=[];
for(let i=0;i<lines.length;i++){
 const m=/^\d{4}-\d\d-\d\dT\S+Z\s+(\{.*\})$/.exec(lines[i]);
 if(m){try{const v=JSON.parse(m[1]);if(v&&typeof v==="object"&&!Array.isArray(v))summaries.push({line_number:i+1,complete_original_line:lines[i],complete_original_JSON_text:m[1],parsed_value:v});}catch{jsonOpenLines.push(i+1);}}
}
const select=status=>summaries.filter(x=>x.parsed_value.status===status);
const source=select(E.source_status);
need(source.length===1,"one actual candidate SOURCE result");
const S=source[0].parsed_value;
need(S.actual_native===false&&S.all_calls===E.all_calls&&S.external_calls===E.external_calls,"actual SOURCE-only call metrics");
need(S.candidate_source.bytes===E.source_bytes&&S.candidate_source.sha256===E.source_sha256,"actual complete candidate source bytes and digest");
const phases=select("PASS_FRESH_TOOLCHAIN_PHASE");
need(phases.length===3&&["bootstrap","session","runtime"].every(x=>phases.filter(p=>p.parsed_value.phase===x).length===1),"all three actual fresh toolchain results");
const gate=select(E.gate_status);
need(gate.length===1&&gate[0].parsed_value.phase==="build","one exact failed build gate summary");
need(gate[0].parsed_value.actual_native===false&&gate[0].parsed_value.actual_Torch===false&&gate[0].parsed_value.numeric_qualification===false,"failed gate retains original nonqualification flags");
const error="native tool refused: main_callforward_3908_v1_48";
let exactFailure;
if(E.kind==="compiler_refusal"){
 const child=select("FAIL").filter(x=>x.parsed_value.error===error);
 need(child.length===1,"exact candidate compiler unit48 refusal reported");
 need(terminal.includes("ValueError: complete new candidate cold build succeeded"),"build wrapper preserved refusal");
 need(terminal.includes("unchanged full original EOF zero-exit and process cleanup predicates"),"outer supervisor correctly rejected failed build");
 exactFailure=error;
}else{
 need(E.kind==="gate_fixture_prefix","known distinct pre-child failure kind");
 need(terminal.includes("AssertionError: nested binary outer gate: fixed fixture under isolated candidate prefix"),"actual depth3 exact fixture path rejection");
 need(!terminal.includes(error)&&select("FAIL").length===0,"no candidate compiler refusal or started-child FAIL report claimed for depth3");
 exactFailure="fixed fixture under isolated candidate prefix";
}
let allocation=null;
if(E.family==="Allocator"){
 const a=select("PASS_ALLOCATION_CLASSIFICATION_AND_RAW_TRANSPORT_SOURCE_ONLY");
 need(a.length===1,"actual allocation SOURCE controls report");
 allocation=a[0].parsed_value;
 need(allocation.actual_CPython===true&&allocation.actual_native===false&&allocation.classification_cases===31&&allocation.cases.length===31,"all31 actual SOURCE controls only");
 need(allocation.positive_cases===3&&allocation.rejection_cases===28&&allocation.real_file_IO_and_full_transport===true,"actual allocation 3/28 and complete file IO transport");
}
need(artifacts.total_count===artifacts.artifacts.length&&artifacts.artifacts.length>=1,"complete captured artifact page inventory");
for(const a of artifacts.artifacts)need(a.workflow_run.id===run.id&&a.workflow_run.head_sha===E.head&&a.size_in_bytes>0&&/^sha256:[0-9a-f]{64}$/.test(a.digest),"actual original artifact id/head/length/whole digest metadata "+a.id);
const errorIndices=lines.map((s,i)=>({s,i})).filter(x=>/native tool refused|^.*Z Traceback \(most recent call last\):|ValueError: complete new candidate|AssertionError: .*outer gate:/.test(x.s)).map(x=>x.i);
need(errorIndices.length>0,"preserved actual error frames");
const intervals=[];for(const i of errorIndices){const a=Math.max(0,i-3),b=Math.min(lines.length,i+8);const prev=intervals[intervals.length-1];if(prev&&a<=prev.end)prev.end=Math.max(prev.end,b);else intervals.push({start:a,end:b});}
const excerpts=intervals.map(x=>({first_line:x.start+1,last_line:x.end,complete_text:lines.slice(x.start,x.end).join("\n")}));
const build=job.steps.find(s=>s.number===E.build_step),archive=job.steps.find(s=>s.number===E.build_step+5);
const outcome={schema:"heptatorch.actual-candidate-cold-build-failure-outcome.v1",status:"ACTUAL_FAILED_NO_CANDIDATE_NUMERIC_QUALIFICATION",family:E.family,run_id:run.id,job_id:job.id,head:run.head_sha,workflow:run.path,html_url:run.html_url,run_conclusion:run.conclusion,job_conclusion:job.conclusion,exact_failure:exactFailure,failure_kind:E.kind,
 SOURCE:{actual_CPython_complete_SOURCE_passed:true,complete_candidate_result:S,allocation_SOURCE_controls:allocation?{cases:31,positive:3,rejection:28,real_file_IO_and_full_transport:true}:null},
 toolchain:{bootstrap_passed:true,session_passed:true,runtime_passed:true,qualification_transferred_to_candidate:false},
 candidate:{compiler_invoked:E.kind==="compiler_refusal",complete_cold_images_admitted:false,complete_candidate_ELF_admitted:false,original_Owner_probe_admitted:false,numerical_cases_executed:false,expected_cases_per_cold:E.cases,verified_numerical_case_count:0,partial_compiled_object_count:null,partial_objects_note:E.kind==="compiler_refusal"?"The unit48 refusal is in the terminal; exact compiler stream and completed-object inventory remain in the original archive. No guessed count or stderr diagnosis.":"The strict gate refused the fixture path before starting the candidate build child."},
 qualification:{actual_candidate_native:false,actual_Torch_numerical_comparison:false,full_PyTorch:false,original_baseline_transferred:false},
 timing:{job_started_at:job.started_at,job_completed_at:job.completed_at,job_seconds:(Date.parse(job.completed_at)-Date.parse(job.started_at))/1000,failed_step_started_at:build.started_at,failed_step_completed_at:build.completed_at,archive_started_at:archive.started_at,archive_completed_at:archive.completed_at},
 original_local_gate_report_identity:gate[0].parsed_value.complete_report,original_artifacts:artifacts.artifacts.map(a=>({id:a.id,name:a.name,size_in_bytes:a.size_in_bytes,digest:a.digest,expired:a.expired,created_at:a.created_at,expires_at:a.expires_at})),complete_terminal:I.complete_terminal,complete_original_tool_return:I.complete_tool_return};
return{schema:"heptatorch.closed-candidate-cold-failure-analysis.v1",input:I,checks,check_count:checks.length,outcome,complete_step_metadata:job.steps,complete_original_single_line_JSON_summaries:summaries,unparsed_single_line_object_candidates:jsonOpenLines,diagnostic_excerpts:excerpts,parsing_scope:"Every raw byte remains in the complete tool return and terminal. Single-line JSON text is retained exactly alongside the JS parse; no tensor numerical comparison or large-integer reinterpretation is performed. Pretty-printed JSON remains in the unmodified terminal."};
}
