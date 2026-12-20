async function replayExpRelocationReceiptRepair(fixed,readRaw,U,G,capture){
"use strict";
const checks=[],reads=[],seen=new Map();
const check=(ok,label)=>{if(!ok)throw Error("relocation repair replay: "+label);checks.push({label,ok:true});};
async function whole(pin,role){
 check(pin&&typeof pin.blob_sha==="string"&&/^[0-9a-f]{40}$/.test(pin.blob_sha),"fixed immutable pin "+role);
 const raw=await readRaw(pin);
 check(typeof raw==="string","complete raw text "+role);
 const id=U.identity(raw);check(id.bytes===pin.bytes&&id.sha256===pin.sha256&&G(raw,U)===pin.blob_sha,"complete read identity "+role);
 return {raw,record:{role,path:pin.path??null,blob_sha:pin.blob_sha,...id}};
}
async function batch(pairs){
 const rows=await Promise.allSettled(pairs.map(([pin,role])=>whole(pin,role)));
 const rejected=rows.map((r,i)=>({r,i})).filter(x=>x.r.status!=="fulfilled");
 for(let i=0;i<rows.length;i++)if(rows[i].status==="fulfilled"){reads.push(rows[i].value.record);seen.set(rows[i].value.record.blob_sha,true);}
 if(rejected.length){const failure={status:"FAIL_COMPLETE_SOURCE_READS",complete_settled:rows.map((r,i)=>r.status==="fulfilled"?{status:r.status,pin:pairs[i][0],record:r.value.record}:{status:r.status,pin:pairs[i][0],complete_error:{type:r.reason===null?"null":typeof r.reason,value:String(r.reason),stack:r.reason?.stack??null}}),actual:false};if(capture)await capture("source-read-failure.json",JSON.stringify(failure,null,2)+"\n");throw Error("one or more complete SOURCE reads failed");}
 return rows.map(r=>r.value.raw);
}
check(fixed.schema==="heptatorch.main3908.exp.relocation-repair-fresh-input.v1"&&fixed.actual_execution===false,"fixed SOURCE-only replay input");
const [programRaw,inputRaw,manifestRaw]=await batch([[fixed.program,"derivation-program"],[fixed.input,"fixed-complete-input"],[fixed.expected,"expected-result-manifest"]]);
const input=JSON.parse(inputRaw),manifest=JSON.parse(manifestRaw),raws={};
const entries=Object.entries(input.sources);
for(let at=0;at<entries.length;at+=4){const group=entries.slice(at,at+4),out=await batch(group.map(([role,pin])=>[pin,"input/"+role]));for(let i=0;i<group.length;i++)raws[group[i][0]]=out[i];}
check(entries.length===22,"all22 complete source/metadata inputs, no job-log or payload roles");
check(!entries.some(([role,pin])=>/\.log$|\/parts\/part-/.test(pin.path??"")),"no original log or transport payload reads");
const generated=new Function("return ("+programRaw+");")()(input,raws,U,G);
const output=JSON.stringify(generated,null,2)+"\n";
if(capture)await capture("complete-source-result.json",output);
check(manifest.schema==="heptatorch.complete-utf8-source-result-parts.v1"&&manifest.maximum_part_bytes===800000&&manifest.logical_whole_blob_created===false&&manifest.parts.length===4,"fixed four bounded expected SOURCE parts");
let expected="",offset=0;
for(let at=0;at<manifest.parts.length;at+=4){const group=manifest.parts.slice(at,at+4);const rows=await batch(group.map(p=>[p,"expected-part/"+p.index]));for(let i=0;i<group.length;i++){const p=group[i],raw=rows[i];check(p.index===at+i&&p.start===offset&&p.end-p.start===p.bytes&&0<p.bytes&&p.bytes<=800000,"exact contiguous expected SOURCE range "+p.index);expected+=raw;offset=p.end;}}
check(offset===manifest.whole.bytes&&U.identity(expected).sha256===manifest.whole.sha256&&G(expected,U)===manifest.whole.blob_sha,"complete expected original SOURCE result");
check(output===expected,"entire generated result byte-for-byte equal");
check(generated.checks_count===809&&generated.complete_non_native_controls.length===13&&generated.complete_production_roster.length===9,"complete finite check and product population");
check(generated.actual_CPython_controls_executed===false&&generated.native_executed===false&&generated.Torch_executed===false&&generated.original_job_log_reads===0&&generated.original_payload_reads===0&&generated.actual_decoder_calls===0&&generated.refs_changed===false,"no actual program, native, log, decoder or ref action");
return {schema:"heptatorch.main3908.exp.relocation-repair-fresh-receipt.v1",status:"PASS_COMPLETE_SOURCE_REPAIR_REPLAY_EXACT",program:fixed.program,input:fixed.input,expected:fixed.expected,complete_result:U.identity(output),complete_result_blob_identity:manifest.whole.blob_sha,complete_read_roster:reads,complete_reads:reads.length,unique_blobs:seen.size,total_complete_source_bytes:reads.reduce((n,r)=>n+r.bytes,0),checks,checks_count:checks.length,inner_checks:generated.checks_count,explicit_NON_NATIVE_controls:13,Python_executed:false,native_executed:false,Torch_executed:false,actual_log_or_payload_read:false,actual_decode_or_START:false,refs_changed:false};
}
