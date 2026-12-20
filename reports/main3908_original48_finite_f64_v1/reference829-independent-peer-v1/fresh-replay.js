async function replayF64Reference829Independent(inputRaw,readBlobRaw,capture){
"use strict";
const I=JSON.parse(inputRaw),reads=[],checks=[];let U,G;
function reserve(label){const n=checks.length;checks.push({ordinal:n,label,pass:null});return n;}
function resolve(n,v){checks[n].pass=!!v;if(!v){const e=new Error("F64 reference829 independent fresh: "+checks[n].label);e.complete_checks=checks;e.complete_read_roster=reads;throw e;}}
function need(v,label){resolve(reserve(label),v);}
function good(raw,p){if(typeof raw!=="string")return false;const x=U.identity(raw);return x.bytes===p.bytes&&x.sha256===p.sha256&&G(raw,U)===p.blob_sha;}
async function get(p,label,boot){
 const n=reads.length;reads.push({ordinal:n,label,blob_sha:p.blob_sha,bytes:p.bytes,sha256:p.sha256});
 const a=reserve("complete source text "+label),b=boot?null:reserve("entire source bytes/SHA/Git "+label);
 const raw=await readBlobRaw(p.blob_sha);resolve(a,typeof raw==="string");if(b!==null)resolve(b,good(raw,p));return raw;
}
const u=await get(I.identity,"identity",true),g=await get(I.git,"git",true);U=new Function(u)();G=new Function("return ("+g+");")();
need(good(u,I.identity),"complete bootstrap identity");need(good(g,I.git),"complete bootstrap Git");
need(I.schema==="heptatorch.finite-F64.reference829-independent-fresh-input.v1"&&I.SOURCE_only===true&&I.actual_execution_allowed===false&&I.original_payload_reads_allowed===false,"fixed SOURCE-only replay scope");
const program=await get(I.program,"independent reviewer"),sourceInput=await get(I.input,"complete fixed input"),expected=await get(I.expected_result,"complete expected result");
const allowed=new Map(I.source_objects.map(p=>[p.blob_sha,p]));
need(allowed.size===34&&I.source_objects.length===34,"exact34 fixed source/metadata pins");
const callbackCalls=[];
const result=await new Function("return ("+program+");")()(sourceInput,async sha=>{
 need(allowed.has(sha),"callback only fixed SOURCE pin "+sha);callbackCalls.push(sha);return get(allowed.get(sha),"source "+sha);
},U,G);
const raw=JSON.stringify(result,null,2)+"\n";
if(capture)await capture("complete_fresh_result",raw);
need(raw===expected,"entire independent result byte equality after full capture");
need(result.source_checks===911&&result.complete_source_reads===34&&result.scope.actual_STARTs===0&&result.scope.actual_payload_reads===0&&result.scope.actual_claims===0,"exact independent census; no actual operation");
need(result.independent_pending_execution.actual_IO_accesses.length===0&&result.independent_pending_execution.saved_complete_loader_result_exact===true,"real pending executor retained zero IO and complete result");
need(checks.every(x=>x.pass===true),"every reserved deterministic check completed");
return{
schema:"heptatorch.finite-F64.reference829-independent-fresh-receipt.v1",
status:"PASS_COMPLETE_FRESH_SOURCE_REPLAY_REFERENCE829_ONLY",
program:I.program,input:I.input,expected_result:I.expected_result,
check_count:checks.length,complete_checks:checks,
whole_reads:reads.length,unique_whole_blobs:new Set(reads.map(x=>x.blob_sha)).size,
whole_read_bytes:reads.reduce((n,p)=>n+p.bytes,0),complete_read_roster:reads,
complete_callback_calls:callbackCalls,
complete_result_identity:U.identity(raw),full_result_byte_exact:true,
independent_source_checks:911,original_receipt_predicates:69,
real_original_executor_pending_only:true,actual_IO_accesses:0,actual_STARTs:0,
actual_original_payload_reads:0,original_log_or_archive_reads:0,
old_full_preparation_reruns:0,native_or_Torch_calls:0,refs_written:false,
global_qualification:"HOLD"
};
}
