function deriveTypedPermuteActualSupport(I,B,H) {
"use strict"; const checks=[]; const check=(ok,label)=>{if(!ok)throw Error(label);checks.push({label,status:"PASS"});};
const equal=(a,b)=>["blob_sha","bytes","sha256"].every(k=>a[k]===b[k]);
check(I.schema==="heptatorch.typed-permute.native-support.literal-derivation-input.v1","fixed support input");check(I.sources.length===2,"two complete source families");
const files=[];for(const row of I.sources){const before=B[row.before.blob_sha];check(typeof before==="string"&&equal(H.identity(before),row.before),"whole parent "+row.role);let after=before;
for(const [i,e] of row.edits.entries()){check(Number.isSafeInteger(e.offset)&&e.offset>=0&&after.slice(e.offset,e.offset+e.before.length)===e.before,"literal original span "+row.role+"/"+i);after=after.slice(0,e.offset)+e.after+after.slice(e.offset+e.before.length);}
check(equal(H.identity(after),row.after),"complete derived output "+row.role);let inverse=after;for(const [i,e] of [...row.edits].reverse().entries()){check(inverse.slice(e.offset,e.offset+e.after.length)===e.after,"literal inverse span "+row.role+"/"+i);inverse=inverse.slice(0,e.offset)+e.before+inverse.slice(e.offset+e.after.length);}
check(inverse===before&&equal(H.identity(inverse),row.before),"entire exact parent inverse "+row.role);
files.push({role:row.role,before_pin:row.before,after_pin:row.after,complete_before:before,complete_after:after,complete_inverse:inverse,edits:row.edits});}
return{schema:"heptatorch.typed-permute.native-support.complete-derivation.v1",status:"PASS_FINITE_WHOLE_FORWARD_AND_INVERSE_ONLY",checks,check_count:checks.length,files,scope:I.scope};}
