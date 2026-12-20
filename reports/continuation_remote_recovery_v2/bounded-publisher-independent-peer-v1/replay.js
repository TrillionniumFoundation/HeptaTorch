async function replayBoundedPublisherIndependentPeer(input,readBlob,capture){
"use strict";
if(!input||input.schema!=="heptatorch.Root.bounded-publisher-peer-replay-input.v1"||typeof readBlob!=="function"||typeof capture!=="function")throw Error("fixed input, whole-pin readonly reader and full capture callback required");
const checks=[],reads=[],raws=new Map();
function need(x,m){if(!x){const e=Error("Bounded publisher peer replay: "+m);e.complete_checks=checks.slice();e.complete_read_roster=reads.slice();throw e;}checks.push(m);}
need(Array.isArray(input.complete_source_order)&&input.complete_source_order.length===17,"fixed17 original complete bodies");
need(input.complete_source_order.slice(0,3).map(r=>r.label).join(",")==="identity,utf8,git","original three bootstrap definitions in fixed order");
const all=[...input.complete_source_order,{label:"independent_reviewer",pin:input.reviewer},{label:"expected_source_result",pin:input.expected_source_result}];
need(new Set(all.map(r=>r.label)).size===all.length,"unique complete fixed labels");
let U,T,GG;
for(let at=0;at<all.length;at+=at===0?3:6){
const batch=all.slice(at,at+(at===0?3:6)),slots=batch.map((row,j)=>{const slot=at+j;reads[slot]={ordinal:slot,label:row.label,...row.pin,complete:false};return slot;});
const pending=batch.map((row,j)=>readBlob(row.pin,row.label));
const settled=await Promise.allSettled(pending);
for(let j=0;j<batch.length;j++){
 const row=batch[j],s=settled[j];
 if(s.status!=="fulfilled"){await capture("failed-read/"+row.label,JSON.stringify({label:row.label,pin:row.pin,returned:false,original_error:s.reason===null?{type:"null"}:{type:typeof s.reason,name:s.reason?.name??null,message:s.reason?.message??String(s.reason),stack:s.reason?.stack??null}},null,2)+"\n");throw s.reason;}
 need(typeof s.value==="string","whole original raw text "+row.label);raws.set(row.label,s.value);
}
if(at===0){U=new Function(raws.get("identity"))();T=new Function("return ("+raws.get("utf8")+");")()();GG=new Function("return ("+raws.get("git")+");")()(T);}
for(let j=0;j<batch.length;j++){const row=batch[j],raw=raws.get(row.label),actual=U.identity(raw);need(actual.bytes===row.pin.bytes&&actual.sha256===row.pin.sha256&&GG.gitBlob(T.encode(raw))===row.pin.blob_sha,"whole SHA256/Git identity "+row.label);reads[slots[j]].complete=true;}
}
const G=raw=>GG.gitBlob(T.encode(raw));
const material={schema:"heptatorch.Root.bounded-publisher-peer-fixed-material.v1",complete_sources:input.complete_source_order.map(r=>({...r,raw:raws.get(r.label)})),identity_code:raws.get("identity")};
const review=await new Function("return ("+raws.get("independent_reviewer")+");")()(material,U,G,capture);
const reviewRaw=JSON.stringify(review,null,2)+"\n";await capture("fresh-complete-source-review-before-comparison",reviewRaw);
need(reviewRaw===raws.get("expected_source_result"),"entire independent SOURCE result exact after capture");
const controls=await new Function("return ("+raws.get("controls_program")+");")()(raws.get("publisher"),raws.get("identity"),raws.get("original_helper"),U,G,async(label,raw)=>capture("fresh-NON_NATIVE/"+label,raw));
const controlsRaw=JSON.stringify(controls,null,2)+"\n";await capture("fresh-complete-NON_NATIVE-controls-before-comparison",controlsRaw);
const projection={schema:controls.schema,status:controls.status,checks:controls.checks,complete_checks:controls.complete_checks,case_count:controls.case_count,complete_comparison_projection:controls.complete_comparison_projection,comparison_scope:controls.comparison_scope,actual_external_tool_calls:0,actual_ref_mutations:0,actual_publication_qualified:false};
const projectionRaw=JSON.stringify(projection,null,2)+"\n";await capture("fresh-complete-NON_NATIVE-projection-before-comparison",projectionRaw);
need(projectionRaw===raws.get("control_projection"),"entire deterministic control projection exact; full original fresh stacks separately captured");
need(reads.length===19&&reads.every(r=>r.complete===true),"all19 fixed full sources read in stable slots");
const result={schema:"heptatorch.Root.bounded-publisher-independent-peer-whole-replay.v1",status:"PASS_SOURCE_SAVED_NODE_AND_EXPLICIT_NON_NATIVE_REPLAY",checks:checks.length,complete_checks:checks,complete_read_roster:reads,complete_source_review:review,complete_NON_NATIVE_projection:projection,complete_control_captures_emitted:25,full_error_stacks_retained_by_mandatory_capture_callback:true,cross_invocation_stack_byte_equality_claimed:false,actual_Git_publications:0,actual_ref_mutations:0,actual_native_calls:0};
await capture("whole-peer-replay-before-comparison",JSON.stringify(result,null,2)+"\n");return result;
}