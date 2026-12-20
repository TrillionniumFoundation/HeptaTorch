async function replayDivComponentIndependent(configRaw,readBlobRaw,U,G){
"use strict";
const config=JSON.parse(configRaw),checks=[],reads=[];
function need(ok,label){checks.push({label,pass:!!ok});if(!ok)throw Error(label);}
const same=(a,b)=>JSON.stringify(a)===JSON.stringify(b);
need(config.schema==="heptatorch.division-independent-component-replay-input.v1","fixed replay input schema");
need(typeof readBlobRaw==="function","read-only complete source callback");
async function get(pin,role){const ordinal=reads.length,slot=checks.length;reads.push(null);checks.push(null,null,null);function fixed(n,ok,label){checks[slot+n]={label,pass:!!ok};if(!ok)throw Error(label);}const raw=await readBlobRaw(pin.blob_sha);fixed(0,typeof raw==="string",role+" complete raw string");fixed(1,same(U.identity(raw),{bytes:pin.bytes,sha256:pin.sha256}),role+" whole byte and SHA256 match");fixed(2,G(raw,U)===pin.blob_sha,role+" whole Git identity");reads[ordinal]={ordinal,role,blob_sha:pin.blob_sha,bytes:pin.bytes,sha256:pin.sha256};return raw;}
const inputRaw=await get(config.fixed_input,"complete fixed input"),input=JSON.parse(inputRaw);
const programRaw=await get(config.review_program,"independent reviewer"),numericRaw=await get(config.finite_fixture_program,"independent finite source formula");
need(same(input.review_program,config.review_program),"fixed input reviewer is exact");
need(same(input.finite_fixture_program,config.finite_fixture_program),"fixed input finite formula is exact");
const texts={};
for(let i=0;i<input.complete_inputs.length;i+=4){
 const group=input.complete_inputs.slice(i,i+4),results=await Promise.allSettled(group.map(p=>get(p,p.role)));
 for(let j=0;j<results.length;j++){const row=results[j];need(row.status==="fulfilled","entire source read completed "+group[j].role);if(row.status!=="fulfilled")throw row.reason;texts[group[j].role]=row.value;}
}
const review=new Function("return ("+programRaw+");")(),numeric=new Function("return ("+numericRaw+");")();
const completeResult=review(input,texts,U,G,numeric),completeRaw=JSON.stringify(completeResult,null,2)+"\n";
need(completeResult.status==="PASS_INDEPENDENT_DIV_COMPONENT_SOURCE_AND_FINITE_EXPECTATIONS_ONLY","finite independent source review passed");
need(completeResult.check_count===completeResult.complete_checks.length,"complete check census exact");
const expected=await get(config.complete_expected_result,"complete original independent result");
need(completeRaw===expected,"fresh full result is byte-for-byte equal");
need(reads.every((r,i)=>r&&r.ordinal===i),"all source read slots deterministic");
return{schema:"heptatorch.division-independent-component-fresh-replay.v1",status:"PASS_FRESH_COMPLETE_SOURCE_AND_FINITE_FIXTURE_REPLAY_ONLY",complete_checks:checks,check_count:checks.length,complete_read_roster:reads,complete_read_bytes:reads.reduce((n,p)=>n+p.bytes,0),complete_result_identity:U.identity(completeRaw),complete_result:completeResult,scope:{read_only_source_callback:true,source_inputs_only:true,original_job_logs_read:0,actual_payloads_read:0,actual_native_executions:0,actual_Python_executions:0,actual_Torch_executions:0,actual_decoder_calls:0,START_created:0,refs_written:0,consumer_integration_qualified:false}};
}
