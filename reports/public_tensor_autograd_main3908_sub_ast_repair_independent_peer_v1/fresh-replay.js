async function replaySubAstRepairIndependent(inputRaw,readBlobRaw,capture){
"use strict";
const I=JSON.parse(inputRaw),reads=[],checks=[],data=new Map();let U,G;
function need(ok,label){checks.push({ordinal:checks.length,label,pass:!!ok});if(!ok){const e=new Error("Sub AST peer fresh: "+label);e.complete_checks=checks;e.complete_read_roster=reads;throw e;}}
async function get(pin,label,boot){const row={ordinal:reads.length,label,blob_sha:pin.blob_sha,bytes:pin.bytes,sha256:pin.sha256};reads.push(row);const raw=await readBlobRaw(pin.blob_sha);need(typeof raw==="string","complete text "+label);if(!boot)verify(raw,pin,label);return raw;}
function verify(raw,pin,label){const x=U.identity(raw);need(x.bytes===pin.bytes&&x.sha256===pin.sha256&&G(raw,U)===pin.blob_sha,"whole identity "+label);}
const ur=await get(I.identity,"identity helper",true),gr=await get(I.git,"Git helper",true);U=new Function(ur)();G=new Function("return ("+gr+");")();verify(ur,I.identity,"identity helper");verify(gr,I.git,"Git helper");
need(I.schema==="heptatorch.sub-AST-repair.independent-replay-input.v1"&&I.SOURCE_only===true,"fixed SOURCE-only replay input");
const pr=await get(I.program,"independent reviewer"),ir=await get(I.input,"complete fixed input"),er=await get(I.expected_complete_result,"complete expected result");
const allowed=new Map(I.permitted_source_objects.map(p=>[p.blob_sha,p]));
const result=await new Function("return ("+pr+");")()(ir,async sha=>{need(allowed.has(sha),"source-only exact whitelist "+sha);if(data.has(sha))return data.get(sha);const raw=await get(allowed.get(sha),"fixed source "+sha);data.set(sha,raw);return raw;},U,G);
const raw=JSON.stringify(result,null,2)+"\n";
if(capture)await capture("complete_fresh_independent_result",raw);
need(raw===er,"entire independent result byte exact after complete capture");
need(result.check_count===1822&&result.scope.SOURCE_only===true&&result.scope.Python_executed===false&&result.scope.native_executed===false&&result.scope.Torch_executed===false&&result.scope.START_created===false,"exact1822 checks and all actual qualifications false");
need(data.size===allowed.size,"every declared full source object freshly read");
return {schema:"heptatorch.sub-AST-repair.independent-fresh-receipt.v1",status:"PASS_COMPLETE_SOURCE_REPLAY_ONLY",complete_checks:checks,check_count:checks.length,complete_read_roster:reads,source_read_count:data.size,complete_result_identity:U.identity(raw),complete_result_blob:I.expected_complete_result.blob_sha,source_checks:result.check_count,complete_result_byte_exact:true,capture_before_compare:true,whole_large_lineage_GET:false,Python_executed:false,native_executed:false,Torch_executed:false,actual_log_read:false,actual_payload_read:false,START_created:false,refs_written:false};
}
