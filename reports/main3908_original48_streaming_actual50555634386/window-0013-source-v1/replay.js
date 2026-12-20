async function replayMain3908Window13Source(packet,readBlobRaw){
"use strict";
const cache=new Map(),reads=[],checks=[],need=(v,s)=>{if(!v)throw Error("W13 SOURCE replay: "+s);checks.push(s);};let U,T,G;
const pin=p=>({blob_sha:p.blob_sha,bytes:p.bytes,sha256:p.sha256});
function verify(raw,p){const a=U.identity(raw);need(a.bytes===p.bytes&&a.sha256===p.sha256&&G.gitBlob(T.encode(raw))===p.blob_sha,"entire original object "+p.blob_sha);}
async function get(p,role){need(p&&/^[0-9a-f]{40}$/.test(p.blob_sha)&&Number.isSafeInteger(p.bytes)&&p.bytes>=0&&p.bytes<=3145728&&/^[0-9a-f]{64}$/.test(p.sha256),"bounded source/metadata "+role);if(cache.has(p.blob_sha)){const raw=cache.get(p.blob_sha);if(G)verify(raw,p);return raw;}const raw=await readBlobRaw(p);need(typeof raw==="string","complete raw "+role);cache.set(p.blob_sha,raw);reads.push({role,...pin(p)});if(G)verify(raw,p);return raw;}
need(packet.schema==="heptatorch.main3908.fixed1071.window13.source-replay-input.v1"&&packet.source_only===true,"exact SOURCE-only replay");
const ir=await get(packet.utilities.identity,"identity"),tr=await get(packet.utilities.utf8,"UTF8"),gr=await get(packet.utilities.git,"Git identity");U=new Function(ir)();T=new Function(tr+";return createStrictUtf8();")();G=new Function("return ("+gr+");")()(T);for(const p of reads)verify(cache.get(p.blob_sha),p);
const P=new Function(await get(packet.utilities.json,"lossless JSON"))(),program=await get(packet.program,"source factory"),input=P(await get(packet.input,"fixed source input")).value;
const factory=new Function("return ("+program+");")()(U,T,G,P),result=await factory.prepare(input,p=>get(p,"factory SOURCE/metadata")),raw=JSON.stringify(result,null,2)+"\n",expected=await get(packet.expected,"complete earlier preparation");
need(raw===expected,"entire preparation byte equal");
need(result.complete_future_loader_input_raw===await get(packet.loader_template,"complete pending original-loader template"),"entire original-loader template byte equal");
const parentInput=P(await get(packet.parent_input,"complete null parent input")).value;
let forbidden=0;const deny=async()=>{forbidden++;throw Error("NON_NATIVE SOURCE control has no actual read");};
const pending=await factory.bindPublishedW12(parentInput,deny);
need(pending.status==="HOLD_REAL_PUBLISHED_W12_TERMINAL_REQUIRED"&&pending.metadata_reads===0&&pending.future_actual_loader_input===null&&pending.actual_GO_or_START_created===false&&forbidden===0,"missing actual W12 remains exact HOLD before every read");
const controls=[];
for(const [name,change]of [["non-SOURCE",{...parentInput,source_only:false}],["invalid publication",{...parentInput,W12_parent:{publication:"NON_NATIVE_INVALID",complete_terminal:null}}]]){
 let caught=false,error=null;try{await factory.bindPublishedW12(change,deny);}catch(e){caught=true;error={name:e.name,message:e.message};}
 need(caught&&forbidden===0,"pre-read rejection "+name);controls.push({scope:"NON_NATIVE",name,complete_input:change,complete_error:error,callback_reads:0,successful_actual_parent_synthesized:false});
}
return{schema:"heptatorch.main3908.fixed1071.window13.source-fresh-result.v1",status:"PASS_COMPLETE_W13_SOURCE_REPLAY_REAL_W12_PARENT_PENDING",complete_expected_result:packet.expected,complete_replayed_identity:U.identity(raw),source_checks:result.source_checks,existing_W11_metadata_checks:result.complete_existing_W11_metadata_binding.source_and_saved_metadata_checks,replay_checks:checks.length,complete_checks:checks,complete_pending_parent:pending,complete_NON_NATIVE_pre_read_controls:controls,complete_read_ledger:reads,whole_unique_blobs:reads.length,whole_bytes:reads.reduce((n,p)=>n+p.bytes,0),actual_parent_success_branch_executed:false,original_Plan_admit_calls:0,original_loader_calls:0,actual_executor_calls:0,original_log_API_calls:0,original_log_blob_reads:0,canonical_part_body_reads:0,codec_calls:0,actual_GO_or_START_created:false,refs_written:false};
}