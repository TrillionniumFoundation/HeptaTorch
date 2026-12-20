async function replayGlobalDurableIndependent(configRaw,readBlobRaw,U,G){
"use strict";
const c=JSON.parse(configRaw),checks=[],rows=[],eq=(a,b)=>JSON.stringify(a)===JSON.stringify(b);
const need=(v,m)=>{checks.push({ordinal:checks.length,label:m,pass:!!v});if(!v)throw Error(m);};
need(c.schema==="heptatorch.global-durable-independent.fresh-input.v1"&&c.actual===false&&c.original_preparation_reexecuted===false,"fixed source-only replay");
async function read(p,role){
 const slot=rows.length,check=checks.length;rows.push({ordinal:slot,role,...p,status:"PENDING"});checks.push({ordinal:check,label:"whole immutable source "+role,pass:false});
 const raw=await readBlobRaw(p.blob_sha);
 if(!(typeof raw==="string"&&eq({blob_sha:G(raw,U),...U.identity(raw)},{blob_sha:p.blob_sha,bytes:p.bytes,sha256:p.sha256})))throw Error("full byte/SHA/Git "+role);
 rows[slot].status="PASS";checks[check].pass=true;return raw;
}
const program=await read(c.program,"independent-reviewer"),inputRaw=await read(c.input,"fixed-input"),expected=await read(c.expected,"complete-expected-result");
const input=JSON.parse(inputRaw),raws={};
need(input.sources.length===24&&new Set(input.sources.map(x=>x.blob_sha)).size===24,"24 unique bounded source inputs");
for(let at=0;at<input.sources.length;at+=4){
 const out=await Promise.allSettled(input.sources.slice(at,at+4).map(async p=>({role:p.role,raw:await read(p,p.role)})));
 for(const r of out){if(r.status!=="fulfilled")throw r.reason;raws[r.value.role]=r.value.raw;}
}
const result=await new Function(program+";return reviewGlobalDurableRunnerIndependent;")()(input,raws,U,G),raw=JSON.stringify(result,null,2)+"\n";
need(raw===expected,"complete independent result byte-exact");
need(result.checks===243&&result.complete_finite_NON_NATIVE_controls.length===7,"all243 source checks and seven finite non-native controls");
need(result.scope.actual_original_executor_calls===0&&result.scope.actual_STARTs===0&&result.scope.actual_original_payload_reads===0&&result.scope.global_qualification==="HOLD","actual capabilities remain absent");
need(rows.length===27&&rows.every(x=>x.status==="PASS"),"all27 complete source reads");
return {schema:"heptatorch.global-durable-independent.fresh-complete.v1",status:"PASS_COMPLETE_SOURCE_REPLAY_AND_RESULT_EXACT",
 program:c.program,input:c.input,expected:c.expected,complete_read_roster:rows,complete_loader_checks:checks,
 complete_replayed_result:result,complete_result_identity:{blob_sha:G(raw,U),...U.identity(raw)},
 reads:rows.length,read_bytes:rows.reduce((n,x)=>n+x.bytes,0),loader_checks:checks.length,
 SOURCE_only:true,original25MB_preparation_reexecuted:false,author74_controls_reexecuted:false,
 actual_log_or_payload_read:false,actual_decoder_calls:0,actual_STARTs:0,refs_written:false};
}
