async function replayWindow10ContinuationIndependent(input,readBlobRaw){
"use strict";
if(typeof readBlobRaw!=="function")throw Error("independent SOURCE read callback required");
const rows=input.complete_unique_read_rows,settled=await Promise.allSettled(rows.map(row=>readBlobRaw(row.pin))),raws=new Map(),readRoster=[];
for(let i=0;i<rows.length;i++){
 const r=settled[i],p=rows[i].pin;
 if(r.status!=="fulfilled"||typeof r.value!=="string"){const e=Error("SOURCE full read failed at "+rows[i].role);e.complete_settled_read_statuses=settled.map((x,j)=>({ordinal:j,pin:rows[j].pin,status:x.status,whole_string:x.status==="fulfilled"&&typeof x.value==="string",error:x.status==="rejected"?String(x.reason):null}));throw e;}
 if(raws.has(p.blob_sha))throw Error("fixed unique source read roster contains duplicate SHA");
 raws.set(p.blob_sha,r.value);
}
const U=new Function(raws.get(input.identity.blob_sha))(),G=new Function("return ("+raws.get(input.git.blob_sha)+");")(),git=raw=>G(raw,U),checks=[];
function need(v,m){if(!v)throw Error("W10 independent fresh SOURCE: "+m);checks.push(m);}
function id(p,raw,role){const a=U.identity(raw);need(a.bytes===p.bytes&&a.sha256===p.sha256&&git(raw)===p.blob_sha,"entire immutable read "+role);return a;}
for(let i=0;i<rows.length;i++){const row=rows[i],a=id(row.pin,raws.get(row.pin.blob_sha),row.role);readRoster.push({ordinal:i,role:row.role,pin:row.pin,complete_identity:a});}
const p=JSON.parse(raws.get(input.profile.blob_sha)),allow=new Map([...Object.values(p.original_sources),...Object.values(p.programs),...Object.values(p.fixed),input.profile].map(pin=>[pin.blob_sha,pin])),pendingReads=[];
const readSource=async pin=>{
 const expected=allow.get(pin.blob_sha);
 need(expected&&expected.bytes===pin.bytes&&expected.sha256===pin.sha256,"pending callback only fixed SOURCE/evidence "+pendingReads.length);
 const raw=raws.get(pin.blob_sha);need(typeof raw==="string","whole admitted source body for pending "+pendingReads.length);
 pendingReads.push({ordinal:pendingReads.length,pin:{blob_sha:pin.blob_sha,bytes:pin.bytes,sha256:pin.sha256},source_only:true});return raw;
};
const prepare=new Function(raws.get(input.loader.blob_sha)+";return prepareMain3908Window10BoundedContinuation;")();
const pendingInput=JSON.parse(raws.get(input.pending_input.blob_sha)),prepared=await prepare(pendingInput,{readBlobRaw:readSource});
need(prepared.result.status==="HOLD_ROOT_REVIEWED_NEW_GO_AND_DURABLE_START_REQUIRED"&&pendingReads.length===28,"real pending28 source reads and explicitHOLD");
const parseJSON=new Function(raws.get(p.original_sources.json.blob_sha))(),core=new Function("return ("+raws.get(input.core_reviewer.blob_sha)+");")(),review=new Function("return ("+raws.get(input.whole_reviewer.blob_sha)+");")();
const by_sha=Object.fromEntries(raws),reviewInput={core_source_pins:input.core_source_pins,profile:input.profile,loader:input.loader,pending_input:input.pending_input,by_sha,complete_pending_result:prepared.result,complete_pending_read_roster:pendingReads};
const result=review(reviewInput,U,git,parseJSON,core),actual=JSON.stringify(result,null,2)+"\n",expected=raws.get(input.expected_result.blob_sha);
need(actual===expected,"complete independent inner210722B result byte-equal");
need(result.checks===566&&result.complete_core_result.checks===131&&result.complete_independent_pending.complete_context_admission.complete_checks.length===342,"exact566 independent whole131 independent core342 bounded pending");
need(result.actual_log_or_part_read===false&&result.actual_codec_called===false&&result.START_created===false&&result.refs_written===false,"complete no-actual boundary");
return{schema:"heptatorch.main3908.window10-continuation-independent-fresh-source.v1",status:"PASS_FULL_IMMUTABLE_SOURCE_REPLAY_ONLY",complete_expected_result:input.expected_result,complete_actual_result_identity:U.identity(actual),complete_inner_result_byte_equal:true,independent_whole_checks:566,independent_core_checks:131,bounded_pending_checks:342,fresh_checks:checks.length,complete_checks:checks,complete_read_roster:readRoster,complete_read_count:readRoster.length,complete_read_bytes:readRoster.reduce((s,r)=>s+r.pin.bytes,0),stable_order:"all parallel responses stored in input slots; checks and read roster appended only in fixed order after Promise.allSettled",complete_original_execution_status:"UNKNOWN",actual_continuation:null,actual_log_or_part_read:false,actual_codec_called:false,START_created:false,Git_mutations:false,refs_written:false};
}
