function reviewMain3777AdamPreflightHistory(history,input,generator,U){
"use strict";const checks=[],need=(v,label)=>{if(!v)throw Error("Adam preflight construction history: "+label);checks.push({label,passed:true});};
const id=U.identity,eq=(a,b)=>JSON.stringify(a)===JSON.stringify(b);
function apply(before,edits,expected,label){
 let current=before,ledger=[];
 for(const e of edits){need(typeof e.before==="string"&&typeof e.after==="string"&&current.split(e.before).length===2,label+" unique before "+e.label);const offset=current.indexOf(e.before);if(Object.hasOwn(e,"offset"))need(e.offset===offset,label+" exact recorded coordinate "+e.label);const next=current.slice(0,offset)+e.after+current.slice(offset+e.before.length);ledger.push({label:e.label,offset,before:e.before,after:e.after,whole_before:id(current),whole_after:id(next)});current=next;}
 need(current===expected,label+" complete forward");
 let inverse=current;for(const e of [...ledger].reverse()){need(inverse.split(e.after).length===2,label+" unique global inverse "+e.label);inverse=inverse.replace(e.after,e.before);}need(inverse===before,label+" whole global inverse");
 inverse=current;for(const e of [...ledger].reverse()){need(inverse.slice(e.offset,e.offset+e.after.length)===e.after&&eq(id(inverse),e.whole_after),label+" exact coordinate inverse before "+e.label);inverse=inverse.slice(0,e.offset)+e.before+inverse.slice(e.offset+e.after.length);need(eq(id(inverse),e.whole_before),label+" complete coordinate inverse after "+e.label);}need(inverse===before,label+" whole coordinate inverse");return ledger;
}
const p=history.producer;
need(eq(id(p.complete_before),p.before_identity)&&eq(id(p.complete_after),p.after_identity),"complete first producer revision pins");
const producer=apply(p.complete_before,p.edits,p.complete_after,"two precise producer source corrections");
need(p.edits.length===2,"actual plan string encoding and iterative DFS only");
need(p.edits[0].before.includes('parent.decode(plan["manifest_raw"])')&&p.edits[0].after.includes('.encode("ascii", "strict")'),"string-to-bytes decoder API correction");
need(p.edits[1].before.startsWith("def topology(")&&p.edits[1].after.startsWith("def topology(")&&p.edits[1].after.includes("stack.extend"),"whole topology helper iterative replacement");
const interpreter=apply(p.complete_after,[history.CPython_guard],input.complete_prepare,"explicit CPython implementation gate");
const first=history.first,second=history.second;
const firstLedger=apply(first.complete_before,first.edits,first.complete_after,"first construction source repairs");
need(first.edits.length===2&&first.complete_after===second.complete_before,"complete generator revision chain");
need(first.first_failure.blob===history.first_failure_blob.blob&&history.first_failure_blob.bytes===514113,"complete first real hosted construction failure retained");
need(second.failure.error==="Error: Adam preflight construction: global inverse occurrence independent source-preflight report schemas","complete actual second hosted construction failure retained");
need(second.failure.complete_generator===second.complete_before&&second.complete_after===generator,"second failure program and final generator byte bindings");
const a=second.complete_before,b=second.complete_after;
let prefix=0;while(prefix<a.length&&prefix<b.length&&a[prefix]===b[prefix])prefix++;
let suffix=0;while(suffix<a.length-prefix&&suffix<b.length-prefix&&a[a.length-1-suffix]===b[b.length-1-suffix])suffix++;
const before=a.slice(prefix,a.length-suffix),after=b.slice(prefix,b.length-suffix);
const reordering=apply(a,[{label:"move original schema/status substitution before insertion of the new namespace-aware after function",offset:prefix,before,after}],b,"second construction exact affected region");
need(before.includes("replace(")&&after.includes("replace("),"construction repair changes recorded source transform order");
need(history.production_Python_executed===false&&first.Python_executed===false,"all preserved failures are hosted construction facts, no Python result");
return {schema:"heptatorch.main3777-adam-order.complete-construction-history-review.v1",status:"PASS_SOURCE_ONLY",check_count:checks.length,complete_checks:checks,complete_transactions:{producer,interpreter,first_generator:firstLedger,second_generator:reordering},original_complete_producer:id(p.complete_before),final_complete_producer:id(input.complete_prepare),first_generator:id(first.complete_before),final_generator:id(generator),first_actual_failure:history.first_failure_blob,second_actual_failure:{error:second.failure.error,complete_source:id(second.failure.complete_generator),complete_input:id(JSON.stringify(second.failure.complete_input)+"\n")},production_Python_executed:false,qualification:"HOLD"};
}
