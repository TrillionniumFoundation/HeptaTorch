return function replayCompleteDiagnostic(input,U){
"use strict";function need(x,m){if(!x)throw Error(m);}
const head="80782a9c8d2ac35f2dcd19581115e0c64b585271",runId=49353090984,jobId=151879417407;
const first=JSON.parse(input.sdk_texts["first-visible-collection"]),firstJobs=JSON.parse(input.sdk_texts["first-visible-jobs"]);
function content(row){need(row.sdk&&!row.sdk.isError&&typeof row.sdk.structuredContent?.content==="string","original successful SDK");return row.sdk.structuredContent.content;}
const collection=JSON.parse(content(first)),fj=JSON.parse(content(firstJobs));
need(collection.total_count===1&&collection.workflow_runs.length===1&&collection.workflow_runs[0].id===runId&&collection.workflow_runs[0].head_sha===head,"exact first collection");
need(fj.total_count===1&&fj.jobs[0].id===jobId&&fj.jobs[0].run_id===runId,"exact first job");
const observations=[];let terminalRun,terminalJobs;
for(const name of ["observation-0002","observation-0003","observation-0004"]){const rows=JSON.parse(input.sdk_texts[name]);need(rows.length===2&&rows[0].role==="run"&&rows[1].role==="jobs","complete observed pair");const run=JSON.parse(content(rows[0])),jobs=JSON.parse(content(rows[1]));need(run.id===runId&&run.head_sha===head&&run.run_attempt===1&&run.path===".github/workflows/own1565-ci-source-cold-v3-diagnostics.yml","same exact workflow");need(jobs.total_count===1&&jobs.jobs[0].id===jobId&&jobs.jobs[0].head_sha===head,"same exact job");observations.push({name,run_status:run.status,run_conclusion:run.conclusion,job_status:jobs.jobs[0].status,job_conclusion:jobs.jobs[0].conclusion});terminalRun=run;terminalJobs=jobs;}
need(terminalRun.status==="completed"&&terminalRun.conclusion==="success"&&terminalJobs.jobs[0].status==="completed"&&terminalJobs.jobs[0].conclusion==="success","exact terminal success only read transport");
const logs=JSON.parse(input.log_sdk_text);need(logs.request.job_id===jobId&&logs.request.repo_full_name==="TrillionniumFoundation/HeptaTorch"&&content(logs)===input.log,"whole original log SDK text");
need(U.git(input.log)==="5433c8dfbbfcbbe6e64b234139356c7dc950958e","whole log exact identity");
const correction=JSON.parse(input.sdk_texts["receiver-whole-BOM-correction"]);need(correction.before&&correction.after,"complete old/new receiver");
function textOf(x){return x.text??x.source;}
const receiverBefore=textOf(correction.before),receiverAfter=textOf(correction.after);need(receiverAfter===input.receiver&&receiverBefore!==receiverAfter,"actual receiver endpoints");
const out=Function(input.receiver)()(input.log,terminalRun,terminalJobs,U);
need(U.canonical(out.result)===U.canonical(JSON.parse(input.expected_result_text)),"exact prior full receiver result");
const pack=JSON.parse(input.body_pack_text),seen=new Set();
need(pack.files.length===64&&Object.keys(out.bodies).length===64,"all64 received roles");
for(const f of pack.files){need(!seen.has(f.role)&&Object.hasOwn(out.bodies,f.role),"unique full role");seen.add(f.role);const p=U.pin(f.text);need(p.bytes===f.bytes&&p.sha256===f.sha256&&p.git_blob_sha1===f.git_blob_sha1,"whole stored text identity");need(out.bodies[f.role].length===f.bytes&&U.sha256(out.bodies[f.role])===f.sha256&&U.decode(out.bodies[f.role])===f.text,"complete receiver-to-original text equality");}
const e=JSON.parse(U.decode(out.bodies["original-members/pipeline/execution/result.json"]));
need(e.status!=="PASS"&&JSON.stringify(e).includes("entire actual Python/stdlib/host-tool environment matches reviewed witness"),"original final failure preserved");
return {schema:"heptatorch.own1565.original-diagnostic.complete-replay.v1",status:"PASS_ORIGINAL_DIAGNOSTIC_EVIDENCE_ONLY",original_product_run:49344264769,original_product_conclusion:"failure",diagnostic_run:runId,diagnostic_job:jobId,diagnostic_head:head,retained_API_calls:9,retained_observations:observations,original_log:U.pin(input.log),complete_original_roles:64,selected_files:61,selected_bytes:1385585,complete_directory_entries:1049,whole_ZIP_body_transferred:false,final_failure:"runtime compatibility at final fresh_environment",receiver_BOM_correction_only:true,raw_original_JSON_text_preserved:true,new_product_execution:false,original_product_PASS:false};
};