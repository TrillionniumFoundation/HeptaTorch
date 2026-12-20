async function replayExp42IndependentPeer(fixed, readWholeSource, U, Git) {
"use strict";
const rows=[],raws=Object.create(null),allowed=new Set();
const pin=x=>({blob_sha:x.blob_sha,bytes:x.bytes,sha256:x.sha256});
const id=x=>({blob_sha:Git(x,U),...U.identity(x)});
const equal=(a,b)=>JSON.stringify(a)===JSON.stringify(b);
function need(v,s){if(!v)throw Error("Exp42 independent replay: "+s);}
need(fixed.schema==="heptatorch.Exp42.independent-peer-fixed-input.v1"&&fixed.source_only===true,"exact SOURCE-only input");
need(fixed.actual_log_reads_allowed===false&&fixed.actual_payload_reads_allowed===false&&fixed.ref_writes_allowed===false,"no actual capabilities");
async function read(p,role){
 need(/^[0-9a-f]{40}$/.test(p.blob_sha)&&p.bytes>0&&p.bytes<=2000000,"bounded immutable source");
 const raw=await readWholeSource(pin(p));
 need(typeof raw==="string"&&equal(id(raw),pin(p)),"whole source identity "+role);
 rows.push({role,...pin(p)});return raw;
}
const program=await read(fixed.reviewer,"reviewer"),inputRaw=await read(fixed.author_input,"complete fixed author input"),input=JSON.parse(inputRaw);
need(input.complete_read_plan.length===96,"complete96 original source declarations");
for(const s of input.complete_storage_manifests)need(!input.complete_read_plan.some(x=>x.blob_sha===s.whole.blob_sha),"no logical aggregate requested "+s.key);
for(const p of input.complete_read_plan){need(!allowed.has(p.blob_sha),"unique input");allowed.add(p.blob_sha);}
for(let at=0;at<input.complete_read_plan.length;at+=4){
 const group=input.complete_read_plan.slice(at,at+4),done=await Promise.allSettled(group.map(p=>read(p,"SOURCE "+p.index)));
 const bad=[];for(let j=0;j<done.length;j++){if(done[j].status==="fulfilled")raws[group[j].blob_sha]=done[j].value;else bad.push({source:pin(group[j]),original_throw:done[j].reason});}
 if(bad.length){const e=new Error("complete SOURCE read batch failed");e.complete_failures=bad;e.complete_rows_before_failure=rows;throw e;}
}
const review=new Function("return ("+program+");")(),result=review(input,raws,U,Git),raw=JSON.stringify(result,null,2)+"\n";
need(equal(id(raw),fixed.complete_expected_result),"entire independent result identity");
const expected=await read(fixed.complete_expected_result,"entire saved result");need(raw===expected,"entire byte equality");
return{schema:"heptatorch.Exp42.independent-peer-fresh-replay.v1",status:"PASS_COMPLETE_SOURCE_BOUND_REPLAY",complete_result_identity:id(raw),complete_read_rows:rows,complete_source_bindings:rows.length,checks:result.checks,NON_NATIVE_controls:result.complete_NON_NATIVE_controls.length,entire_result_byte_equal:true,actual_CPython_native_Torch:false,actual_log_reads:0,actual_payload_reads:0,decoder_calls:0,START_created:false,refs_written:false,complete_result:result};
}