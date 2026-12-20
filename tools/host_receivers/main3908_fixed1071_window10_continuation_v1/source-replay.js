async function replayMain3908Window10ContinuationSource(packet,readBlobRaw){
"use strict";
const boot={blob_sha:"b941e0e007540b1c2e7e4badf2867f0d30449de3",bytes:2494,sha256:"df6157fb5c58533df8e1d3212c5b3d78f74c41ca80e0397bb9f048e261906565"},cache=new Map(),reads=[];
function need(v,m){if(!v)throw Error("W10 continuation source replay: "+m);}
const identityRaw=await readBlobRaw(boot),U=new Function(identityRaw)();
need(typeof identityRaw==="string"&&U.identity(identityRaw).bytes===boot.bytes&&U.identity(identityRaw).sha256===boot.sha256,"whole fixed identity bootstrap");
cache.set(boot.blob_sha,identityRaw);reads.push({role:"bootstrap",pin:boot});
let git=null;
async function get(p,role){
 need(p&&/^[0-9a-f]{40}$/.test(p.blob_sha)&&Number.isSafeInteger(p.bytes)&&p.bytes>=0&&p.bytes<=16777216&&/^[0-9a-f]{64}$/.test(p.sha256),"complete bounded source pin "+role);
 if(cache.has(p.blob_sha)){const raw=cache.get(p.blob_sha),a=U.identity(raw);need(a.bytes===p.bytes&&a.sha256===p.sha256,"cached whole immutable source "+role);return raw;}
 const raw=await readBlobRaw(p),a=U.identity(raw);need(typeof raw==="string"&&a.bytes===p.bytes&&a.sha256===p.sha256,"complete fetched source "+role);
 if(git)need(git(raw)===p.blob_sha,"complete source Git "+role);
 cache.set(p.blob_sha,raw);reads.push({role,pin:p});return raw;
}
const inputRaw=await get(packet.complete_source_review_input,"source-input-map"),input=JSON.parse(inputRaw);
need(input.schema==="heptatorch.main3908.window10.bounded-continuation-source-inputs.v1"&&input.source_only===true&&input.original_source_and_recovery_evidence_only===true,"fixed SOURCE map only");
const row=n=>input.complete_inputs.find(p=>p.role===n);
const utf8Raw=await get(row("original/utf8"),"utf8"),T=new Function(utf8Raw+";return createStrictUtf8();")();
const gitRaw=await get(row("new/git"),"git"),G=new Function("return ("+gitRaw+");")()(T);git=raw=>G.gitBlob(T.encode(raw));
for(const [sha,raw]of cache)need(git(raw)===sha,"entire initially read Git identity");
const bank={};for(const p of input.complete_inputs)bank[p.blob_sha]=await get(p,p.role);
const source=await get(packet.complete_source_reviewer,"complete-reviewer"),expected=await get(packet.complete_source_expected_result,"complete-expected-result");
const result=await new Function(source+";return reviewMain3908Window10ContinuationSource;")()(input,bank),raw=JSON.stringify(result,null,2)+"\n";
need(raw===expected,"entire fresh SOURCE review result byte-for-byte");
return{schema:"heptatorch.main3908.window10.bounded-continuation-source-replay.v1",status:"PASS_COMPLETE_FRESH_SOURCE_REPLAY_ONLY",complete_review_identity:{blob_sha:git(raw),...U.identity(raw)},whole_unique_source_reads:reads.length,complete_source_reads:reads,source_checks:result.source_checks,context_checks:result.context_checks,NON_NATIVE_controls:result.NON_NATIVE_control_checks,NON_NATIVE_cases:result.NON_NATIVE_control_cases,complete_output_byte_equal:true,actual_log_or_part_reads:0,actual_START_created:false,actual_original_stream_decodes:0,Git_or_ref_mutations:0,old_execution_status:"UNKNOWN"};
}
