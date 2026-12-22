/* Analyze saved complete terminal bytes; no GitHub requests, native execution or normalization. */
function analyzeVersionActivationFailure(I,B,H){
"use strict";const checks=[];
function need(ok,label){checks.push({label,passed:!!ok});if(!ok)throw Error(label);}
function same(a,b){return JSON.stringify(a)===JSON.stringify(b);}
function id(p){return {blob_sha:p.blob_sha,bytes:p.bytes,sha256:p.sha256};}
function read(p){const raw=B[p.blob_sha];need(typeof raw==="string","whole input present "+p.path);need(same(H.identity(raw),id(p)),"whole input identity "+p.path);return raw;}
need(I.schema==="heptatorch.permute-gradient-version.actual-terminal-analysis-input.v1","fixed analysis schema");
const run=JSON.parse(read(I.run)),jobs=JSON.parse(read(I.jobs)),artifacts=JSON.parse(read(I.artifacts)),ledger=JSON.parse(read(I.capture));
function parts(pin){
 const m=JSON.parse(read(pin));let raw="",offset=0,charOffset=0;
 need(m.part_count===m.parts.length&&m.parts.length===4,"four complete physical parts");
 for(let n=0;n<m.parts.length;n++){const p=m.parts[n],v=read(p);need(p.ordinal===n&&p.offset===offset&&p.char_offset===charOffset,"exact contiguous original part position "+n);raw+=v;offset+=p.bytes;charOffset+=v.length;}
 need(same(H.identity(raw),m.complete_identity),"whole original reconstructed bytes");
 return {raw,manifest:m};
}
const terminal=parts(I.terminal),transport=parts(I.tool_return),tool=JSON.parse(transport.raw);
need(tool.isError===false&&tool.structuredContent.content===terminal.raw,"whole successful tool frame equals all original terminal bytes");
need(ledger.successful_log_GETs===1&&ledger.attempts.length===1&&ledger.attempts[0].isError===false,"exact first complete log retrieval");
need(run.id===51187826910&&run.head_sha==="824979099af0dc6e2adadbd9a2ddd9001ce32676"&&run.run_attempt===1,"exact original run identity");
need(run.status==="completed"&&run.conclusion==="failure","original failure retained");
need(run.path===".github/workflows/hia-permute-gradient-version-native-qualification.yml","exact original workflow path");
need(jobs.jobs.length===1,"one original job");
const job=jobs.jobs[0];
need(job.id===158098861211&&job.run_id===run.id&&job.head_sha===run.head_sha&&job.name==="native","whole original native job association");
need(job.status==="completed"&&job.conclusion==="failure","original job terminal failure");
const failed=job.steps.filter(s=>s.conclusion==="failure");
need(failed.length===1&&failed[0].number===10&&failed[0].name==="Execute complete own4005 SOURCE and activate only its three contract fields","one exact SOURCE-activation failed step");
function step(n){const s=job.steps.find(s=>s.number===n);need(!!s,"original step exists "+n);return s;}
for(const n of [8,9])need(step(n).status==="completed"&&step(n).conclusion==="success","prior actual finite CPython source step passed "+n);
for(const n of [11,17,18,47,48,49,50])need(step(n).conclusion==="skipped","later source/build/numeric step skipped "+n);
const workflow=read(I.workflow),controller=read(I.controller),config=JSON.parse(read(I.config));
need(workflow.startsWith("name: HIA permute gradient Version54 and seed alias16 native\n"),"original new display name exact");
need(run.name==="HIA permute gradient Version54 and seed alias16 native","REST confirms actual workflow display name");
need(config.workflow_name==="Unified4005 F64 MSE scalar view44 native"&&config.workflow_name!==run.name,"exact configured name mismatch");
need(controller.includes('and os.environ.get("GITHUB_WORKFLOW") == config["workflow_name"]'),"unchanged exact workflow name guard");
need(controller.includes('and os.environ.get("GITHUB_JOB") == "native"')&&workflow.includes("\n  native:\n"),"original job binding retained and satisfied by job identity");
need(config.repository==="TrillionniumFoundation/HeptaTorch"&&config.allowed_refs.includes("refs/heads/"+run.head_branch),"original repository/ref identities consistent");
const marker="Traceback (most recent call last):",error="ValueError: one explicitly bound current GitHub job and commit";
const markerIndex=terminal.raw.indexOf(marker),errorIndex=terminal.raw.indexOf(error);
need(markerIndex>=0&&errorIndex>markerIndex&&terminal.raw.indexOf(marker,markerIndex+1)<0,"one original complete traceback");
const traceStart=terminal.raw.lastIndexOf("\n",markerIndex)+1;
const exitIndex=terminal.raw.indexOf("##[error]Process completed with exit code 1.",errorIndex);
need(exitIndex>errorIndex,"original nonzero exit after actual traceback");
const traceEnd=terminal.raw.indexOf("\n",exitIndex)+1;
need(traceEnd>exitIndex,"complete original terminal error line ending");
const trace=terminal.raw.slice(traceStart,traceEnd);
need(trace.includes("activate_source_workspace.py")&&trace.includes("line 76, in current_context")&&trace.includes(error),"actual error occurs inside original context guard");
need(artifacts.artifacts.length===2&&artifacts.artifacts.every(a=>a.workflow_run.id===run.id&&a.workflow_run.head_sha===run.head_sha),"two original artifact receipts belong to exact failed run");
return {schema:"heptatorch.permute-gradient-version.actual-terminal-analysis.v1",status:"ORIGINAL_FAILURE_PRESERVED_NO_NUMERICAL_QUALIFICATION",
checks,check_count:checks.length,run:{id:run.id,job_id:job.id,attempt:run.run_attempt,head_sha:run.head_sha,path:run.path,name:run.name,status:run.status,conclusion:run.conclusion},
complete_log_identity:terminal.manifest.complete_identity,complete_tool_return_identity:transport.manifest.complete_identity,
original_capture_ledger:ledger,failed_steps:failed,complete_original_steps:job.steps,
original_traceback:{character_offset:traceStart,byte_offset:H.identity(terminal.raw.slice(0,traceStart)).bytes,identity:H.identity(trace),source:trace},
diagnosis:{field:"GITHUB_WORKFLOW",actual:run.name,required:config.workflow_name,original_job_required:"native",original_job_actual:job.name,controller:I.controller,config:I.config,workflow:I.workflow,guard_modified:false},
actual_finite_CPython_preparation_passed:true,actual_complete_SOURCE_activation_passed:false,
actual_candidate_compiler_executed:false,actual_candidate_native_executed:false,actual_Torch_suite_executed:false,
actual_original54_compared:false,actual_pressure16_compared:false,full_PyTorch_qualification:false,
original_artifacts:artifacts,artifact_bytes_downloaded:false,complete_terminal_unchanged:true};
}
