async function replayTensorFiniteCallerRepairPeer(input,readWhole,onResult){
"use strict";
const U=new Function(input.identity_source)(),git=new Function("return ("+input.git_source+");")(),G=raw=>git(raw,U),cache=new Map(),reads=[];
const need=(v,m)=>{if(!v)throw Error("finite caller repair replay: "+m);};
async function batch(entries){
 const at=reads.length;for(const [role,pin] of entries)reads.push({ordinal:reads.length,role,pin,status:"PENDING"});
 const a=await Promise.allSettled(entries.map(async([role,p],n)=>{need(p.bytes<=2000000,"bounded whole SOURCE");const raw=await readWhole(p,role),id=U.identity(raw);need(typeof raw==="string"&&id.bytes===p.bytes&&id.sha256===p.sha256&&G(raw)===p.blob_sha,"whole SOURCE "+role);cache.set(p.blob_sha,raw);reads[at+n].status="WHOLE_VERIFIED";}));
 const fail=a.map((x,n)=>x.status==="rejected"?{ordinal:at+n,reason:String(x.reason)}:null).filter(Boolean);if(fail.length){const e=Error("complete SOURCE batch failed");e.complete_reads=reads;e.complete_failures=fail;throw e;}
}
need(input.schema==="heptatorch.finite.Root-caller-repair-peer.replay-input.v1","fixed replay schema");
await batch([["program",input.program],["fixed",input.fixed],["expected",input.expected]]);
const fixed=JSON.parse(cache.get(input.fixed.blob_sha));need(fixed.identity_source===input.identity_source&&fixed.git_source===input.git_source,"unchanged complete helpers");
await batch(Object.entries(fixed.sources));
const run=new Function(cache.get(input.program.blob_sha)+";return reviewTensorFiniteRootCallerRepair;")();
const result=await run(fixed,async p=>{need(cache.has(p.blob_sha),"only fixed SOURCE cache");return cache.get(p.blob_sha);}),raw=JSON.stringify(result,null,2)+"\n",pin={blob_sha:G(raw),...U.identity(raw)};
if(onResult)await onResult(raw,pin,result);
need(raw===cache.get(input.expected.blob_sha),"entire corrected caller independent result exact");
return{schema:"heptatorch.finite.Root-caller-repair-peer.fresh-receipt.v1",status:"PASS_ENTIRE_RESULT_BYTE_EQUAL",complete_read_roster:reads,complete_source_objects:reads.length,complete_source_bytes:reads.reduce((n,r)=>n+r.pin.bytes,0),complete_result:pin,checks:result.checks,source_edits:result.complete_source_edits.length,explicit_NON_NATIVE_cases:result.complete_independent_cases.length,actual_GO_START_member_ref_or_original_payload_calls:0};
}
