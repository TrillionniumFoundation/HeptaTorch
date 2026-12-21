function reviewRoot78TypedStateDelta(C,ParentC,parsed,readRaw,U,G,S,patch,unitDelta,reuse,reconciliation){
"use strict";
const checks=[];const need=(v,label)=>{checks.push({label,passed:!!v});if(!v)throw Error(label);};
const id=s=>({blob_sha:G(s),...U.identity(s)});
const eq=(a,b)=>JSON.stringify(a)===JSON.stringify(b);
need(patch.edits.length===2&&patch.full_inverse===true,"two explicit complete dtype edits");
let next=patch.before;
for(const e of patch.edits){need(next.split(e.before).length===2,"unique edit "+e.label);next=next.replace(e.before,e.after);}
need(next===patch.after,"whole state function forward derivation");
let back=patch.after;
for(const e of patch.edits.slice().reverse()){need(back.split(e.after).length===2,"unique inverse "+e.label);back=back.replace(e.after,e.before);}
need(back===patch.before,"whole state function inverse");
need(unitDelta.units.length===1&&unitDelta.whole_inverse===true,"single entire changed unit");
const d=unitDelta.units[0],old=ParentC.complete_units.find(p=>p.name===d.name),now=C.complete_units.find(p=>p.name===d.name);
need(d.name==="main_callforward_3908_v1_59"&&old&&now,"fixed unit59 placement");
for(const [raw,p,label]of[[d.complete_before,old,"before"],[d.complete_after,now,"after"]]){
const pin=id(raw);need(pin.blob_sha===p.blob_sha&&pin.bytes===p.bytes&&pin.sha256===p.sha256,"complete unit59 "+label);
}
need(d.complete_after===readRaw(now),"new unit body is the exact publication body");
need(d.complete_before.split(patch.before).length===2&&d.complete_after.split(patch.after).length===2,"single whole function occurrence in both units");
need(d.complete_after.replace(patch.after,patch.before)===d.complete_before,"entire changed unit differs only in this function");
const oldParsed=S.parse(d.complete_before),nowParsed=parsed[C.complete_units.findIndex(p=>p.name===d.name)];
const oldF=oldParsed.rows.find(r=>r.name==="optimizer_state60202_command"),newF=nowParsed.rows.find(r=>r.name==="optimizer_state60202_command");
need(eq(oldF.ABI,newF.ABI),"complete state function ABI unchanged");
need(eq([...new Set(oldF.calls)].sort(),[...new Set(newF.calls)].sort()),"complete function-call adjacency unchanged; no new recursion edge");
need(newF.calls.length===oldF.calls.length+1,"one extra typed metadata call");
for(const row of oldParsed.rows.filter(r=>!r.external&&r.name!=="optimizer_state60202_command")){
const n=nowParsed.rows.find(r=>r.name===row.name&&!r.external);
need(n&&eq(n.ABI,row.ABI)&&S.body(d.complete_after,n)===S.body(d.complete_before,row),"every other unit59 function exact "+row.name);
}
need(reuse.functions.length===27&&reconciliation.complete_adam_comparisons.length===27,"all27 independent main reconciliation rows");
for(const r of reuse.functions){
const i=C.complete_units.findIndex(p=>p.name===r.unit),p=parsed[i],f=p.rows.find(x=>x.name===r.name&&!x.external),original=reconciliation.complete_adam_comparisons.find(x=>x.name===r.name);
need(f&&original&&S.body(readRaw(C.complete_units[i]),f)===r.complete_body&&r.complete_body===original.own_body,"entire lower Adam body retained "+r.name);
}
need(eq(C.limits,ParentC.limits),"all original limits unchanged");
need(C.input_ABI.parameter_dtypes.SGD.join(",")==="0"&&C.input_ABI.parameter_dtypes.AdamW.join(",")==="0,4","separate SGD and AdamW parameter admission");
need(C.input_ABI.step_dtype.codes.join(",")==="0,4"&&C.input_ABI.moment_dtype==="exact parameter dtype, including all initialized AMSGrad fields","independent scalar-step policy with exact moments");
need(C.native_execution_enabled===false&&C.native_image===null,"new typed image remains unqualified");
return {schema:"heptatorch.root78.typed60202.exact-delta-review.v1",status:"PASS_SOURCE_ONLY",checks,check_count:checks.length,two_function_edits:true,other3951_native_bodies_unchanged:true,all27_Adam_bodies_retained:true,complete_function_adjacency_unchanged:true,actual_CPython:false,actual_native:false,actual_Torch:false};
}