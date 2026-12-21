function linearSourceReviewTools(U,T,H){
"use strict";
const checks=[];
const stable=x=>JSON.stringify(x);
function need(ok,label,detail){const row={label,pass:!!ok};if(detail!==undefined)row.detail=detail;checks.push(row);if(!ok){const e=Error(label);e.complete_SOURCE_checks=checks;throw e;}}
function identity(raw){const b=T.encode(raw);return {blob_sha:H(b,U),...U.identity(b)};}
function content(raw){const p=identity(raw);return {bytes:p.bytes,sha256:p.sha256};}
function pin(raw,p,label){const got=identity(raw);need(got.blob_sha===p.blob_sha&&got.bytes===p.bytes&&got.sha256===p.sha256,label,{expected:p,observed:got});return got;}
function same(a,b,label){need(stable(a)===stable(b),label);}
function chain(before,after,edits,field,label){
let x=before;for(let i=0;i<edits.length;i++){const e=edits[i],at=e[field];need(Number.isSafeInteger(at)&&at>=0&&x.slice(at,at+e.before.length)===e.before,label+" forward "+i);x=x.slice(0,at)+e.after+x.slice(at+e.before.length);}
need(x===after,label+" whole forward");for(let i=edits.length-1;i>=0;i--){const e=edits[i],at=e[field];need(x.slice(at,at+e.after.length)===e.after,label+" inverse "+i);x=x.slice(0,at)+e.before+x.slice(at+e.after.length);}need(x===before,label+" whole inverse");
return {edits:edits.length,before:identity(before),after:identity(after),whole_forward_inverse:true};}
function contains(raw,parts,label){for(const p of parts)need(raw.includes(p),label+" "+p);}
function result(phase,value){return {schema:"heptatorch.linear3924.author.SOURCE-review.v1",phase,status:"PASS_SOURCE_ONLY_ACTUAL_PENDING",checks:checks.length,complete_checks:checks,...value,actual_CPython:false,actual_native:false,actual_Torch:false,actual_new_HIA_graph_execution:false};}
return {need,identity,content,pin,same,chain,contains,result};
}
