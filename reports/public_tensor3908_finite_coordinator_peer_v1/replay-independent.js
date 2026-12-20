async function replayTensor188IndependentPeer(input,readWhole,onResult){
"use strict";
const U=new Function(input.identity_source)(),rows=[],cache=new Map();
const need=(v,m)=>{if(!v)throw Error("finite188 independent replay: "+m);};
need(input.schema==="heptatorch.finite188.independent-source-replay-input.v1"&&typeof readWhole==="function","exact independent SOURCE replay input");
async function batch(items){
 const offset=rows.length;for(let i=0;i<items.length;i++)rows.push({ordinal:offset+i,role:items[i].role,pin:items[i].pin,status:"PENDING"});
 const settled=await Promise.allSettled(items.map(async(item,i)=>{const p=item.pin;need(p.bytes<=2000000&&/^[0-9a-f]{40}$/.test(p.blob_sha),"bounded complete source pin");const raw=await readWhole(p,item.role),id=U.identity(raw);need(typeof raw==="string"&&id.bytes===p.bytes&&id.sha256===p.sha256,"complete source identity "+item.role);cache.set(p.blob_sha,raw);rows[offset+i].status="WHOLE_VERIFIED";return raw;}));
 const failed=[];for(let i=0;i<settled.length;i++)if(settled[i].status!=="fulfilled")failed.push({ordinal:offset+i,role:items[i].role,error:String(settled[i].reason)});
 if(failed.length){const e=Error("whole source batch failed");e.complete_reads=rows;e.complete_failures=failed;throw e;}
}
await batch([{role:"review-program",pin:input.program},{role:"review-input",pin:input.fixed},{role:"expected-entire-result",pin:input.expected}]);
const fixed=JSON.parse(cache.get(input.fixed.blob_sha));need(fixed.identity_source===input.identity_source,"same complete original identity source");
const items=Object.entries(fixed.sources).map(([role,pin])=>({role,pin}));
for(let at=0;at<items.length;at+=4)await batch(items.slice(at,at+4));
const T=new Function(cache.get(fixed.sources.utf8.blob_sha)+";return createStrictUtf8();")(),G=new Function(cache.get(fixed.sources.git_identity.blob_sha)+";return createReceiptGitBlobIdentity;")()(T);
for(const row of rows)need(G.gitBlob(T.encode(cache.get(row.pin.blob_sha)))===row.pin.blob_sha,"entire source Git identity "+row.role);
const run=new Function(cache.get(input.program.blob_sha)+";return reviewTensor188FiniteIndependent;")();
const result=await run(fixed,async p=>{need(cache.has(p.blob_sha),"only fixed complete source cache");return cache.get(p.blob_sha);});
const raw=JSON.stringify(result,null,2)+"\n",pin={blob_sha:G.gitBlob(T.encode(raw)),...U.identity(raw)};
if(onResult)await onResult(raw,pin,result);
need(raw===cache.get(input.expected.blob_sha),"entire independent full-range terminal188 result byte equal");
return{schema:"heptatorch.finite188.independent-source-fresh-receipt.v1",status:"PASS_ENTIRE_INDEPENDENT_RESULT_EQUAL",complete_read_roster:rows,complete_source_objects:rows.length,complete_source_bytes:rows.reduce((n,r)=>n+r.pin.bytes,0),complete_result:pin,checks:result.checks,SOURCE_checks:result.complete_checks.findIndex(x=>x.label.startsWith("explicit model only expected outcome")),NON_NATIVE_models:2,full_range_members:185,terminal_original_parent_boundary:188,stop_model_last_member:100,actual_member_or_GO_START_calls:0,actual_payload_or_log_reads:0,refs_written:false};
}
