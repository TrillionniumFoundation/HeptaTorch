async function replayWindow13SavedFinishIndependent(S,readSHA,captureFresh){
"use strict";
if(typeof readSHA!=="function"||typeof captureFresh!=="function")throw Error("explicit immutable raw reader and complete capture callback required");
const forbidden=new Set(["c9524ed3a622ea546ef6f0f1388fa8bdac17e171","dfd10595330f1660877b1cea2be961b7fd1d65c3"]),rows=[],rawBySHA=new Map(),checks=[];
const fail=(m)=>{const e=Error("W13 independent replay: "+m);e.complete_read_roster=rows;e.complete_checks=checks;throw e;};
function need(v,m){if(!v)fail(m);checks.push(m);}
const id=p=>({bytes:p.bytes,sha256:p.sha256});
function same(a,b){return a.bytes===b.bytes&&a.sha256===b.sha256;}
const bootPins=[S.identity,S.utf8,S.git];
const boots=[];
for(let i=0;i<bootPins.length;i++){const p=bootPins[i];if(forbidden.has(p.blob_sha))fail("forbidden bootstrap");const raw=await readSHA(p.blob_sha);if(typeof raw!=="string")fail("whole bootstrap raw");boots.push(raw);rawBySHA.set(p.blob_sha,raw);}
const U=new Function(boots[0])(),T=new Function("return ("+boots[1]+");")()(),G=new Function("return ("+boots[2]+");")()(T),git=raw=>G.gitBlob(T.encode(raw));
for(let i=0;i<bootPins.length;i++){need(same(U.identity(boots[i]),bootPins[i])&&git(boots[i])===bootPins[i].blob_sha,"whole bootstrap "+i);rows.push({role:["identity","utf8","git"][i],complete_pin:bootPins[i],complete_identity:U.identity(boots[i]),complete_Git:git(boots[i]),full_read:true});}
const allowed=new Map([S.review_input,S.reviewer,S.expected_result,S.peer_correction,S.initial_failure].map(p=>[p.blob_sha,p]));
async function read(p,role){
 if(forbidden.has(p.blob_sha)||!allowed.has(p.blob_sha))fail("not in complete source allowlist");
 const slot=rows.length,row={role,complete_pin:p,complete_identity:null,complete_Git:null,full_read:false};rows.push(row);
 let raw=rawBySHA.get(p.blob_sha);
 if(raw===undefined)raw=await readSHA(p.blob_sha);
 if(typeof raw!=="string"||!same(U.identity(raw),p)||git(raw)!==p.blob_sha)fail("complete identity "+role);
 row.complete_identity=U.identity(raw);row.complete_Git=git(raw);row.full_read=true;rawBySHA.set(p.blob_sha,raw);
 if(rows[slot]!==row)fail("stable pre-reserved read slot");
 return raw;
}
const inputRaw=await read(S.review_input,"review-input"),I=JSON.parse(inputRaw);
need(I.schema==="heptatorch.main3908.window13.saved-finish-independent-peer-input.v1","fixed input schema");
for(const r of I.complete_sources){if(forbidden.has(r.blob_sha))fail("forbidden original log or unknown receipt");const prior=allowed.get(r.blob_sha);if(prior&&!same(prior,r))fail("inconsistent allowlist identity");allowed.set(r.blob_sha,r);}
const reviewerRaw=await read(S.reviewer,"reviewer"),expectedRaw=await read(S.expected_result,"complete-expected-result"),correctionRaw=await read(S.peer_correction,"whole-peer-correction"),failureRaw=await read(S.initial_failure,"whole-first-peer-failure");
const correction=JSON.parse(correctionRaw),failure=JSON.parse(failureRaw);
need(correction.complete_after===reviewerRaw&&correction.complete_edits.length===1,"exact reviewer correction afterimage");
need(JSON.stringify(correction.complete_original_failure)===JSON.stringify(failure),"whole first reviewer failure preserved");
const edit=correction.complete_edits[0];
need(correction.complete_before.split(edit.before).length===2&&correction.complete_before.replace(edit.before,edit.after)===reviewerRaw,"whole exact peer correction forward");
need(reviewerRaw.split(edit.after).length===2&&reviewerRaw.replace(edit.after,edit.before)===correction.complete_before,"whole exact peer correction inverse");
const R={};for(const p of I.complete_sources)R[p.role]=null;
for(let i=0;i<I.complete_sources.length;i+=5){
 const batch=I.complete_sources.slice(i,i+5),settled=await Promise.allSettled(batch.map(p=>read(p,p.role)));
 for(let j=0;j<batch.length;j++){if(settled[j].status!=="fulfilled")throw settled[j].reason;R[batch[j].role]=settled[j].value;need(typeof R[batch[j].role]==="string","complete fixed source "+batch[j].role);}
}
const captures=[];
const review=new Function("return ("+reviewerRaw+");")(),result=await review(I,R,U,T,G,async(label,raw)=>{await captureFresh(label,raw);captures.push({label,complete_identity:U.identity(raw),complete_Git:git(raw),captured_before_comparison:true});});
const completeRaw=JSON.stringify(result,null,2)+"\n";await captureFresh("complete-independent-source-result",completeRaw);
need(completeRaw===expectedRaw,"entire fresh independent review result byte-equal");
need(rows.every(r=>r.full_read)&&Object.keys(R).every((k,i)=>k===I.complete_sources[i].role),"every full read and dictionary order retained");
const resultValue={schema:"heptatorch.main3908.window13.saved-finish-independent-fresh-replay.v1",status:"PASS_SOURCE_REPLAY_ONLY_ACTUAL_HOLD",complete_reviewer:S.reviewer,complete_input:S.review_input,complete_expected:S.expected_result,checks:checks.length,complete_checks:checks,whole_read_count:rows.length,unique_blob_count:new Set(rows.map(r=>r.complete_pin.blob_sha)).size,whole_read_bytes:rows.reduce((n,r)=>n+r.complete_pin.bytes,0),complete_read_roster:rows,complete_captures:captures,complete_fresh_result:result,complete_fresh_result_identity:U.identity(completeRaw),complete_peer_correction:S.peer_correction,complete_initial_failure:S.initial_failure,live_actual_tools_used:0,original_payload_reads:0,old_c952_READ_or_CREATE_calls:0,original_log_reads:0,original_Plan_admit_calls:0,old_Window_or_CollectionJoin_executed:false,actual_GO_or_START_created:false,refs_written:false};
await captureFresh("complete-independent-fresh-envelope",JSON.stringify(resultValue,null,2)+"\n");
return resultValue;
}
