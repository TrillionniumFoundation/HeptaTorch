async function replayAdam16OriginalZipRelaySources(packet, readBlobRawString, onProgress){
"use strict";
const U=new Function(packet.complete_identity_source)();
const need=(v,m)=>{if(!v)throw Error("fixed Adam16 source replay: "+m);};
const pin=raw=>U.identity(raw),same=(a,b)=>JSON.stringify(a)===JSON.stringify(b);
need(same(pin(packet.complete_identity_source),{bytes:2494,sha256:"df6157fb5c58533df8e1d3212c5b3d78f74c41ca80e0397bb9f048e261906565"}),"complete independent identity source");
need(packet.schema==="heptatorch.adam16.actual50498695624.relay-replay-packet.v1","exact replay packet");
const cached=new Map(),unique=new Map(),readOrder=[];
async function read(p,label){
need(p&&typeof p.blob_sha==="string"&&/^[0-9a-f]{40}$/.test(p.blob_sha),"one immutable locator "+label);
let raw=cached.get(p.blob_sha);
if(raw===undefined){raw=await readBlobRawString(p.blob_sha);need(typeof raw==="string","complete raw blob response "+label);cached.set(p.blob_sha,raw);unique.set(p.blob_sha,pin(raw));readOrder.push({label,blob_sha:p.blob_sha,...pin(raw)});}
need(same(pin(raw),{bytes:p.bytes,sha256:p.sha256}),"whole immutable identity "+label);return raw;
}
const firstReads=await Promise.allSettled([
read(packet.complete_input,"complete generation input"),read(packet.complete_generator,"complete generator"),
read(packet.complete_reviewer,"complete finite reviewer"),read(packet.complete_expected_review,"entire expected source result")]);
const readFailures=firstReads.map((value,index)=>value.status==="fulfilled"?null:{index,error:String(value.reason)}).filter(Boolean);
need(readFailures.length===0,"all initial independent whole reads: "+JSON.stringify(readFailures));
const [inputRaw,generator,reviewer,expectedRaw]=firstReads.map(value=>value.value);
const input=JSON.parse(inputRaw);
for(const [name,r]of Object.entries(input.base))need(await read(r,"original base "+name)===r.raw,"complete original base source "+name);
for(const [name,r]of Object.entries(input.original_sources))need(await read(r,"original failed application "+name)===r.raw,"complete failed application source "+name);
for(const name of ["original_run","original_jobs","original_artifacts"])need(await read(input[name],name)===input[name].raw,"whole official raw "+name);
const stdoutRaw=await read(input.complete_original_archive_stdout_pin,"original archive stdout source");
need(stdoutRaw===input.complete_original_archive_stdout,"complete original stdout provenance");
const log=await read(input.original_complete_job_log,"whole original failed application log");
const stdout=JSON.parse(stdoutRaw);
need(stdout.archive_received===false&&stdout.native_or_Torch_reexecuted===false,"stdout provenance not mistaken for archive receipt");
for(const line of stdout.selected_complete_original_lines){
need(log.slice(line.start_offset,line.end_offset)===line.complete_original_line,"exact full original log interval");
need(log.slice(0,line.start_offset).split("\n").length===line.line_number,"exact original line ordinal");
const start=line.complete_original_line.indexOf("{");
need(start>=0&&same(JSON.parse(line.complete_original_line.slice(start)),line.parsed_complete_stdout),"complete original archive JSON stdout");
}
cached.delete(input.original_complete_job_log.blob_sha);
if(onProgress)await onProgress({phase:"all-original-sources-and-official-failure-bound",unique_blobs:unique.size});
const generated=new Function("return ("+generator+");")()(input,U);
need(generated.schema==="heptatorch.adam16.actual50498695624.complete-relay-production.v1","complete generated namespace");
need(generated.actual_archive_received===false&&generated.native_or_Torch_reexecuted===false,"source-only generated outcome");
const expectedRoster=JSON.parse(await read(packet.complete_production_roster,"complete production roster"));
need(expectedRoster.length===23&&Object.keys(generated.files).length===23,"whole final production count");
for(const row of expectedRoster){const raw=await read(row,row.path);need(raw===generated.files[row.path],"whole file byte equality "+row.path);}
const report=new Function("return ("+reviewer+");")()(input,generated,U);
const resultRaw=JSON.stringify(report,null,2)+"\n";
need(resultRaw===expectedRaw,"entire independent finite source result byte equality");
for(const row of packet.additional_complete_evidence)await read(row,row.path);
const rootReceipt={
schema:"heptatorch.adam16.actual50498695624.complete-source-replay.v1",
status:"PASS_COMPLETE_SOURCE_REPLAY_ONLY",
source_checks:report.checks,targeted_metadata_refusals:report.targeted_actual_metadata_refusals.length,
complete_expected_review:pin(resultRaw),production_files:expectedRoster,
complete_immutable_read_count:unique.size,complete_immutable_read_bytes:[...unique.values()].reduce((n,p)=>n+p.bytes,0),
complete_immutable_inputs:readOrder.slice().sort((a,b)=>a.blob_sha.localeCompare(b.blob_sha)),complete_original_failure_log_bound:true,
complete_original_cases_source_preserved:true,original_run_conclusion:"failure",
original_job_conclusion:"failure",original_archive_received:false,Python_executed:false,
native_or_Torch_reexecuted:false,numeric_failure_cause:null
};
if(onProgress)await onProgress({phase:"complete-production-and-review-equal",checks:report.checks,production_files:23});
return rootReceipt;
}