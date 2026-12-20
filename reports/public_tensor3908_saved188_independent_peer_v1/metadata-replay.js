async function replayTensor3908Saved188MetadataPeer(packet,readRaw){
"use strict";
const cache=new Map(),reads=[],checks=[],need=(v,s)=>{if(!v)throw Error("saved188 independent replay: "+s);checks.push(s);};let U,T,G;
function check(raw,p){const q=U.identity(raw);need(typeof raw==="string"&&q.bytes===p.bytes&&q.sha256===p.sha256&&G(raw)===p.blob_sha,"entire read identity "+p.blob_sha);}
async function get(p,role){need(p&&/^[0-9a-f]{40}$/.test(p.blob_sha)&&Number.isSafeInteger(p.bytes)&&p.bytes>=0&&p.bytes<=2097152&&/^[0-9a-f]{64}$/.test(p.sha256),"bounded source/metadata pin "+role);if(cache.has(p.blob_sha)){const raw=cache.get(p.blob_sha);if(G)check(raw,p);return raw;}const raw=await readRaw(p);need(typeof raw==="string","complete input "+role);cache.set(p.blob_sha,raw);reads.push({role,blob_sha:p.blob_sha,bytes:p.bytes,sha256:p.sha256});if(G)check(raw,p);return raw;}
need(packet.schema==="heptatorch.public.tensor3908.saved188-independent-metadata-replay-input.v1"&&packet.SOURCE_only===true,"source-only replay");
const ir=await get(packet.utilities.identity,"identity"),tr=await get(packet.utilities.utf8,"UTF8"),gr=await get(packet.utilities.git_publisher,"Git identity");
U=new Function(ir)();T=new Function(tr+";return createStrictUtf8();")();G=new Function(gr+";return createMain3908MetadataPublisher;")()(U,T,{},()=>undefined,()=>undefined).gitBlobSha;for(const p of reads)check(cache.get(p.blob_sha),p);
const pr=await get(packet.utilities.lossless_json,"lossless JSON"),P=new Function(pr)(),input=JSON.parse(await get(packet.input,"fixed input")),program=await get(packet.program,"independent reviewer"),raws={};
const entries=Object.entries(input.sources);
for(let i=0;i<entries.length;i+=4){const batch=entries.slice(i,i+4),done=await Promise.allSettled(batch.map(async([role,p])=>({role,raw:await get(p,role)})));for(let k=0;k<done.length;k++){const x=done[k];need(x.status==="fulfilled","complete source read "+batch[k][0]);raws[x.value.role]=x.value.raw;}}
const result=new Function("return ("+program+");")()(input,raws,U,T,G,P),whole=JSON.stringify(result,null,2)+"\n",expected=await get(packet.expected,"entire prior result");
need(whole===expected,"entire independent result byte equal");
return{schema:"heptatorch.public.tensor3908.saved188-independent-metadata-fresh.v1",status:"PASS_COMPLETE_SOURCE_METADATA_PEER_REPLAY_ONLY",complete_result:packet.expected,complete_result_identity:U.identity(whole),source_checks:result.source_checks,replay_checks:checks.length,complete_checks:checks,complete_read_ledger:reads,whole_unique_blobs:reads.length,whole_bytes:reads.reduce((n,p)=>n+p.bytes,0),capture_failure_blocker_remains_separate:true,author_suite_reexecuted:false,actual_tools_beyond_fixed_Git_reads:0,actual_original_log_or_ZIP_payload_reads:0,actual_member_decodes:0,actual_GO_or_START_created:false,refs_written:false};
}
