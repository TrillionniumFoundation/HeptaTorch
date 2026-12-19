function review(input,I,parse){
let checks=0;const need=(v,m)=>{checks++;if(!v)throw Error(m);};
const run=parse(input.run).value,jobs=parse(input.jobs).value,a=parse(input.artifacts).value;
need(run.id===50545500536&&run.head_sha==="d55c09edd8c77e1924d14a832266094072d8769e"&&run.run_attempt===1&&run.status==="completed"&&run.conclusion==="success","exact producing run");
need(jobs.total_count===1&&jobs.jobs.length===1,"whole job population");
const j=jobs.jobs[0];need(j.id===155962646572&&j.head_sha===run.head_sha&&j.run_id===run.id&&j.conclusion==="success","exact job");
for(const s of j.steps)need(s.status==="completed"&&(s.conclusion==="success"||(s.number===18&&s.conclusion==="skipped")),"step "+s.number);
need(a.total_count===1&&a.artifacts.length===1,"whole artifact population");const artifact=a.artifacts[0];
need(artifact.id===17332949059&&artifact.size_in_bytes===174544980&&artifact.digest==="sha256:9045d5809996bc65e36640aa7a2f3fa4bb9f3ebb75b4bbf0fe578cf8b323cdd3"&&artifact.workflow_run.id===run.id&&artifact.workflow_run.head_sha===run.head_sha&&!artifact.expired,"exact artifact");
const records=[];
for(const line of input.log.split("\n")){const m=line.replace(/^\ufeff(?=\d{4}-)/,"").match(/^\d{4}-\d{2}-\d{2}T[0-9:.]+Z (.*)$/);if(m&&m[1].startsWith("{")&&m[1].endsWith("}")){const v=parse(m[1]).value;if(typeof v.status==="string")records.push(v);}}
need(records.length===160,"all status lines");const one=s=>{const r=records.filter(v=>v.status===s);need(r.length===1,s);return r[0];};
const cases=records.filter(v=>v.status==="PASS_PUBLIC_NATIVE_OBSERVATION");need(cases.length===96,"all case lines");
for(let i=0;i<96;i++){const c=cases[i];need((i<64?c.ordinal:c.index)===i%16&&typeof c.name==="string"&&Number.isSafeInteger(c.frames)&&Number.isSafeInteger(c.snapshots),"case "+i);}
for(const[x,y]of [[0,32],[16,48],[64,80]])for(let i=0;i<16;i++)for(const k of ["name","snapshots","frames"])need(cases[x+i][k]===cases[y+i][k],"same case on both images");
const comparisons=records.filter(v=>["PASS_EXACT_FROZEN_PUBLIC12_FIELDS","PASS_ADAM16_EXACT_PUBLIC_FIELDS_AND_COMPLETE_TRAFFIC"].includes(v.status));
need(comparisons.length===6,"six comparison groups");let fields=0,cycles=0;
for(const c of comparisons){need(c.cases===16&&c.cycles===128&&c.difference_count===0,"exact comparison");fields+=c.fields??c.counters.field_comparisons;cycles+=c.cycles;}
const final=one("PASS_CURRENT3908_ORIGINAL32_AND_ORIGINAL_ADAM16_ON_BOTH_COLD_IMAGES"),windows=one("PASS_COMPLETE_EXPLICIT_REPORT_WINDOWS");
need(cases.reduce((s,c)=>s+c.snapshots,0)===18880&&cases.reduce((s,c)=>s+c.frames,0)===75968&&fields===226560&&cycles===768,"all actual population sums");
need(final.actual_total_native_case_processes===96&&final.actual_public_fields===fields&&final.actual_snapshots===18880&&final.actual_frames===75968&&final.actual_cycles===cycles&&final.complete_failure===null,"full terminal");
need(windows.original_global_encoded_cap===4194304&&windows.original_global_encoded_characters===6732888&&windows.original_global_predicate_passed===false&&windows.host_received_complete_reports===false&&windows.original_failure_reclassified===false&&windows.complete_windows.length===2,"unchanged global refusal and new windows");
return {schema:"heptatorch.main3908.original48.root-official-log-receipt.v1",status:"PASS_COMPLETE_OFFICIAL_LOG_AND_ORIGINAL96_CASE_SUMMARIES_ONLY",checks,complete_input_identities:Object.fromEntries(Object.entries(input).map(([k,v])=>[k,I.identity(v)])),run:run.id,head:run.head_sha,job:j.id,complete_official_artifact:artifact,complete_original_case_summaries:cases,complete_original_comparison_summaries:comparisons,complete_original_application_terminal:final,complete_original_window_terminal:windows,all160_status_records_read:true,whole_job_log_received:true,whole_artifact_ZIP_received:false,whole_report_window_payloads_received:false,individual_case_report_bytes_recompared:false,native_or_Torch_reexecuted:false,performance_measured:false,full_pytorch_rewrite_qualified:false};
}