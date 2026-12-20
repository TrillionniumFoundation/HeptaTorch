async function replayOriginal35IndependentFourSourcePeer(packet,readBlobRaw){
"use strict";
const checks=[],rows=[],cache=new Map(),pins=new Map();
function need(v,s){checks.push({label:s,passed:!!v});if(!v)throw Error("Original35 independent peer fresh: "+s);}
for(const p of [packet.identity,packet.git_identity,packet.program,packet.input,packet.expected_result])pins.set(p.blob_sha,p);
let U,G;
async function take(p){if(cache.has(p.blob_sha))return cache.get(p.blob_sha);const slot=rows.length;rows.push(null);const raw=await readBlobRaw(p.blob_sha);need(typeof raw==="string","complete immutable source text "+p.blob_sha);cache.set(p.blob_sha,raw);rows[slot]={blob_sha:p.blob_sha,raw};return raw;}
const first=await Promise.allSettled([packet.identity,packet.git_identity].map(take));
for(const r of first)if(r.status!=="fulfilled")throw r.reason;
U=new Function(first[0].value)();G=new Function("return ("+first[1].value+");")();
function verify(raw,p){const value={blob_sha:G(raw,U),...U.identity(raw)};need(value.blob_sha===p.blob_sha&&value.bytes===p.bytes&&value.sha256===p.sha256,"whole byte/SHA/Git source binding "+p.blob_sha);return value;}
verify(first[0].value,packet.identity);verify(first[1].value,packet.git_identity);
async function get(p){const raw=await take(p);verify(raw,p);return raw;}
const prior=await Promise.allSettled([packet.program,packet.input,packet.expected_result].map(get));
for(const r of prior)if(r.status!=="fulfilled")throw r.reason;
const input=JSON.parse(prior[1].value);need(input.source_only===true&&input.read_policy.original_log_blob_get_forbidden===true&&input.read_policy.application_payload_forbidden===true,"SOURCE-only fixed input boundary");
for(const p of input.complete_source_inputs){if(pins.has(p.blob_sha)){const old=pins.get(p.blob_sha);need(old.bytes===p.bytes&&old.sha256===p.sha256,"duplicate identity agreement");}pins.set(p.blob_sha,p);}
need(packet.identity.blob_sha===input.identity.blob_sha&&packet.git_identity.blob_sha===input.git_identity.blob_sha,"exact integrity helpers retained");
const run=new Function(prior[0].value+"\nreturn reviewOriginal35FourSourceRepair;")();
const out=await run(input,async sha=>{need(pins.has(sha),"explicit fixed source GET only "+sha);return get(pins.get(sha));});
const result=JSON.stringify(out,null,2)+"\n";need(result===prior[2].value,"complete1830-check independent output byte-for-byte equal");
need(out.check_count===1830&&out.complete_source_read_count===61&&out.complete_source_read_bytes===4845256&&out.production_file_count===20,"independent complete scope census");
const completeReads=rows.map(row=>{need(row!==null,"all reserved whole reads filled");return verify(row.raw,pins.get(row.blob_sha));});
return{schema:"heptatorch.original35.final-composition-independent-fresh.v1",status:"PASS_COMPLETE_SOURCE_PEER_FRESH_BYTE_EQUAL_ONLY",complete_checks:checks,check_count:checks.length,complete_read_roster:completeReads,whole_read_count:completeReads.length,whole_read_bytes:completeReads.reduce((n,p)=>n+p.bytes,0),complete_inner_result_identity:U.identity(result),inner_check_count:out.check_count,inner_result_exact: true,review_result_pin:packet.expected_result,source_only:true,CPython_executed:false,native_executed:false,Torch_executed:false,original_job_log_read:false,application_payload_read:false,archive_decoded:false,START_created:false,refs_written:false};
}