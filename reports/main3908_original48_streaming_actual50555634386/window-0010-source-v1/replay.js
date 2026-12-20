async function replayMain3908Window10Source(packet,readBlobRawString){
"use strict";
const checks=[],reads=[],cache=new Map(),allowed=new Map();let U,T,G;
function need(v,label){checks.push({label,passed:!!v});if(!v)throw Error("W10 SOURCE replay: "+label);}
const pin=p=>({blob_sha:p.blob_sha,bytes:p.bytes,sha256:p.sha256}),same=(a,b)=>JSON.stringify(pin(a))===JSON.stringify(pin(b));
need(packet.schema==="heptatorch.main3908.fixed1071.window10.replay-input.v1"&&packet.source_only===true,"explicit SOURCE-only replay");
for(const p of [packet.identity,packet.utf8,packet.git_identity,packet.program,packet.input,packet.expected_result,packet.expected_plan,packet.expected_template,packet.expected_derivation]){need(p&&/^[a-f0-9]{40}$/.test(p.blob_sha),"whole replay input pin");allowed.set(p.blob_sha,p);}
function verify(raw,p){const id=U.identity(raw);need(typeof raw==="string"&&id.bytes===p.bytes&&id.sha256===p.sha256&&G.gitBlob(T.encode(raw))===p.blob_sha,"whole source or metadata identity "+p.blob_sha);}
async function get(p){need(p&&allowed.has(p.blob_sha)&&same(p,allowed.get(p.blob_sha)),"exact replay whitelist "+(p&&p.blob_sha));if(cache.has(p.blob_sha))return cache.get(p.blob_sha);const raw=await readBlobRawString(p.blob_sha);need(typeof raw==="string","whole read string "+p.blob_sha);cache.set(p.blob_sha,raw);reads.push(pin(p));if(U&&T&&G)verify(raw,p);return raw;}
const ir=await get(packet.identity),tr=await get(packet.utf8),gr=await get(packet.git_identity);
U=new Function(ir)();T=new Function(tr+";return createStrictUtf8();")();G=new Function("return ("+gr+");")()(T);
for(const p of [packet.identity,packet.utf8,packet.git_identity])verify(cache.get(p.blob_sha),p);
const inputRaw=await get(packet.input),fixed=JSON.parse(inputRaw),sourceRaw=await get(packet.program);
const sourcePins=[fixed.complete_previous_ready,fixed.complete_previous_terminal,fixed.complete_previous_actual_input,fixed.complete_previous_source_template,fixed.complete_previous_strict_peer,fixed.complete_original_loader,fixed.complete_original_profile,fixed.complete_git_identity,fixed.complete_original_plan,fixed.complete_metadata_map,...Object.values(fixed.complete_unchanged_sources),...Object.values(fixed.historical_official_snapshot)];
for(const p of sourcePins){const previous=allowed.get(p.blob_sha);need(!previous||same(previous,p),"no conflicting fixed source pin "+p.blob_sha);allowed.set(p.blob_sha,p);}
need(same(fixed.complete_git_identity,packet.git_identity)&&same(fixed.complete_unchanged_sources.identity,packet.identity)&&same(fixed.complete_unchanged_sources.utf8,packet.utf8),"exact bootstrap source joins");
const prepare=new Function("return ("+sourceRaw+");")();
const result=await prepare(fixed,async sha=>{need(allowed.has(sha),"fixed source callback cannot read undeclared log or payload");return await get(allowed.get(sha));});
const raw=JSON.stringify(result,null,2)+"\n",expected=await get(packet.expected_result);
need(raw===expected,"complete W10 SOURCE output byte-for-byte equal");
need(JSON.stringify(result.complete_source_plan,null,2)+"\n"===await get(packet.expected_plan),"complete planned boundaries and lossless physical views exact");
need(result.complete_future_template_raw===await get(packet.expected_template),"whole future W10 input template exact");
need(JSON.stringify(result.complete_template_derivation,null,2)+"\n"===await get(packet.expected_derivation),"both complete template edits and reverse proof exact");
need(result.source_checks===413&&result.original_host_loader_called===false&&result.original_plan_admission_called===false&&result.original_log_API_calls===0&&result.original_job_log_reads===0&&result.original_payload_reads===0&&result.codec_decode_calls===0&&result.actual_START_created===false&&result.actual_publications===0&&result.refs_written===false,"exact limited SOURCE execution scope");
return{schema:"heptatorch.main3908.fixed1071.window10.fresh-source-replay.v1",status:"PASS_COMPLETE_SOURCE_REPLAY_ONLY_W10_ACTUAL_HOLD",source_checks:result.source_checks,replay_checks:checks.length,complete_checks:checks,complete_source_result:packet.expected_result,complete_source_result_identity:U.identity(raw),complete_unique_read_ledger:reads,complete_unique_reads:reads.length,complete_read_bytes:reads.reduce((n,p)=>n+p.bytes,0),complete_result_byte_equal:true,whole_plan_read:true,original_25MB_preparation_reexecuted:false,unchanged_executor_pending_interface_is_explicit_NON_NATIVE:true,original_host_loader_called:false,original_log_or_payload_reads:0,original_codec_or_receiver_calls:0,actual_START_created:false,actual_bytes_published:0,native_or_Torch_executed:false,full_application_qualified:false,refs_written:false};
}
