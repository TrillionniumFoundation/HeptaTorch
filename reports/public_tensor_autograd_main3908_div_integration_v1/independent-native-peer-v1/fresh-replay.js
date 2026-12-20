async function replayDivFinalIntegrationPeer(inputRaw, readBlobRaw, capture) {
"use strict";
const F=JSON.parse(inputRaw),reads=[],cache=new Map(),checks=[],captured=[];
const need=(v,label)=>{checks.push({label,pass:!!v});if(!v)throw Error(label);};
need(F.schema==="heptatorch.div-integration-independent-fresh-input.v1"&&F.scope.SOURCE_only===true&&F.maximum_source_bytes===2000000,"fixed bounded SOURCE-only fresh replay");
const allowed=new Map();for(const p of [...Object.values(F.fixed),...F.complete_source_roster]){const old=allowed.get(p.blob_sha);need(!old||(old.bytes===p.bytes&&old.sha256===p.sha256),"no conflicting complete source pin "+p.blob_sha);allowed.set(p.blob_sha,p);}
let U=null,G=null;
function exact(pin,raw){const got=U.identity(raw);return got.bytes===pin.bytes&&got.sha256===pin.sha256&&G(raw,U)===pin.blob_sha;}
async function read(pin,label){need(allowed.has(pin.blob_sha)&&pin.bytes<=F.maximum_source_bytes,"only fixed bounded source read "+label);if(cache.has(pin.blob_sha))return cache.get(pin.blob_sha);
 const ordinal=reads.length;reads.push(null);const pending=(async()=>{const raw=await readBlobRaw(pin.blob_sha);if(typeof raw!=="string")throw Error("complete source body missing "+label);if(U&&G&&!exact(pin,raw))throw Error("complete immutable identity "+label);reads[ordinal]={ordinal,label,blob_sha:pin.blob_sha,bytes:pin.bytes,sha256:pin.sha256,identity_verified:!!(U&&G)};return raw;})();cache.set(pin.blob_sha,pending);return pending;
}
const identityRaw=await read(F.fixed.identity,"identity source"),gitRaw=await read(F.fixed.git,"Git identity source");
U=new Function(identityRaw)();G=new Function("return ("+gitRaw+");")();
need(exact(F.fixed.identity,identityRaw)&&exact(F.fixed.git,gitRaw),"both complete identity helper sources");reads[0].identity_verified=true;reads[1].identity_verified=true;
const entries=[["review",F.fixed.review],["input",F.fixed.input],["expected",F.fixed.expected]];
const got=await Promise.allSettled(entries.map(async([name,pin])=>({name,raw:await read(pin,name)}))),objects={};
for(let i=0;i<got.length;i++){if(got[i].status!=="fulfilled")throw got[i].reason;objects[got[i].value.name]=got[i].value.raw;need(exact(entries[i][1],got[i].value.raw),"complete fixed "+entries[i][0]);}
const fn=new Function("return ("+objects.review+");")();
const result=await fn(objects.input,async sha=>{const pin=allowed.get(sha);if(!pin||!F.complete_source_roster.some(p=>p.blob_sha===sha))throw Error("unplanned original source request");return await read(pin,"review source "+sha);},U,G);
const resultRaw=JSON.stringify(result,null,2)+"\n";
capture("complete_fresh_result",resultRaw);
captured.push({label:"complete_fresh_result",...U.identity(resultRaw),blob_sha:G(resultRaw,U)});
need(resultRaw===objects.expected,"entire independent SOURCE result is byte exact");
need(result.checks_passed===2312&&result.production_files===27&&result.ordered_edits===106&&result.scope.SOURCE_only===true,"exact independent final population");
need(result.scope.actual_CPythons_executed===0&&result.scope.actual_native_executed===0&&result.scope.actual_Torch_executed===0&&result.scope.actual_payloads_read===0&&result.scope.actual_logs_read===0&&result.scope.START_created===0&&result.scope.refs_written===false,"actual execution and publication limits retained");
for(const [i,row]of reads.entries())need(row&&row.ordinal===i&&row.identity_verified===true,"complete fresh reserved source read "+i);
return {schema:"heptatorch.div-integration-independent-fresh-receipt.v1",status:"PASS_COMPLETE_IMMUTABLE_SOURCE_FRESH_REPLAY_ONLY",fixed:F.fixed,source_reads:reads.length,source_bytes:reads.reduce((s,r)=>s+r.bytes,0),complete_read_roster:reads,complete_capture_roster:captured,complete_expected_identity:F.fixed.expected,result_byte_exact:true,independent_checks:result.checks_passed,checks_passed:checks.length,checks,scope:F.scope};
}
