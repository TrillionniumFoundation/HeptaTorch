async function replayFiniteF64GuardIndependent(inputRaw,readBlobRaw,capture){
"use strict";
const I=JSON.parse(inputRaw),reads=[],checks=[];let U,G;
function need(v,label){checks.push({ordinal:checks.length,label,pass:!!v});if(!v){const e=new Error("independent F64 guard fresh: "+label);e.complete_checks=checks;e.complete_read_roster=reads;throw e;}}
function verify(raw,p,label){const x=U.identity(raw);need(typeof raw==="string"&&x.bytes===p.bytes&&x.sha256===p.sha256&&G(raw,U)===p.blob_sha,"whole source byte/SHA/Git "+label);}
async function get(p,label,boot){reads.push({ordinal:reads.length,label,blob_sha:p.blob_sha,bytes:p.bytes,sha256:p.sha256});const raw=await readBlobRaw(p.blob_sha);need(typeof raw==="string","complete source text "+label);if(!boot)verify(raw,p,label);return raw;}
const u=await get(I.identity,"identity",true),g=await get(I.git,"git",true);U=new Function(u)();G=new Function("return ("+g+");")();verify(u,I.identity,"identity");verify(g,I.git,"git");
need(I.schema==="heptatorch.finite-F64.guard-independent-replay-input.v1"&&I.SOURCE_only===true,"fixed SOURCE replay only");
const code=await get(I.program,"reviewer"),sourceInput=await get(I.input,"fixed input"),expected=await get(I.expected_result,"complete expected result"),allowed=new Map(I.source_objects.map(p=>[p.blob_sha,p]));
const result=await new Function("return ("+code+");")()(sourceInput,async sha=>{need(allowed.has(sha),"exact small source whitelist");return get(allowed.get(sha),"source "+sha);},U,G);
const raw=JSON.stringify(result,null,2)+"\n";if(capture)await capture("complete_fresh_result",raw);
need(raw===expected,"full complete result byte equality after capture");need(result.check_count===149&&result.scope.actual_IO_or_state_calls===0&&result.scope.actual_STARTs===0,"exact source census and no actual execution");
return{schema:"heptatorch.finite-F64.guard-independent-fresh-receipt.v1",status:"PASS_COMPLETE_SOURCE_REPLAY_ONLY",complete_checks:checks,check_count:checks.length,complete_read_roster:reads,complete_result_identity:U.identity(raw),complete_result_blob:I.expected_result.blob_sha,source_checks:149,complete_saved_NON_NATIVE_cases:6,complete_saved_NON_NATIVE_checks:12,NON_NATIVE_controls_reexecuted_by_fresh:false,full_result_byte_exact:true,original_plan_body_not_read:true,actual_reference_body_not_read:true,actual_STARTs:0,actual_IO_or_state_calls:0,native_or_Torch_calls:0,refs_written:false};
}
