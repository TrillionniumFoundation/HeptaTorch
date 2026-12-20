async function replayMain3908ExpNativeRepair(input,readRaw,U,G){
"use strict";
const checks=[],roster=[],bySHA=new Map();
function need(ok,label){if(!ok)throw Error(label);checks.push({label,pass:true});}
const equal=(a,b)=>JSON.stringify(a)===JSON.stringify(b);
async function rows(list){
 const unique=[];for(const p of list)if(!bySHA.has(p.blob_sha)&&!unique.some(q=>q.blob_sha===p.blob_sha))unique.push(p);
 for(let start=0;start<unique.length;start+=6){
  const group=unique.slice(start,start+6),settled=await Promise.allSettled(group.map(p=>readRaw(p.blob_sha)));
  for(let i=0;i<group.length;i++){
   const p=group[i],r=settled[i];need(r.status==="fulfilled","whole immutable source read "+p.role);const raw=r.value;
   need(typeof raw==="string"&&equal(U.identity(raw),{bytes:p.bytes,sha256:p.sha256}),"whole source bytes/SHA "+p.role);
   need(G(raw,U)===p.blob_sha,"whole Git object "+p.role);
   bySHA.set(p.blob_sha,raw);roster.push({role:p.role,path:p.path||null,blob_sha:p.blob_sha,bytes:p.bytes,sha256:p.sha256});
  }
 }
}
need(input.schema==="heptatorch.main3908.exp-native-repair-replay-input.v1"&&input.SOURCE_only===true,"fixed source-only replay");
await rows(Object.entries(input.bootstrap).map(([role,p])=>({role,...p})));
const fixed=JSON.parse(bySHA.get(input.bootstrap.fixed_input.blob_sha));
need(fixed.actual===false&&fixed.modules.length===14&&Object.keys(fixed.roles).length===20,"exact fourteen modules/twenty source roles");
await rows([...Object.entries(fixed.roles).map(([role,p])=>({role,...p})),...fixed.modules.map(p=>({role:"module/"+p.name,...p}))]);
const raw=p=>{const x=bySHA.get(p.blob_sha);need(typeof x==="string","read-bound source pin "+p.blob_sha);return x;};
const raws={roles:Object.fromEntries(Object.entries(fixed.roles).map(([name,p])=>[name,raw(p)])),modules:Object.fromEntries(fixed.modules.map(p=>[p.name,raw(p)]))};
const result=new Function("return ("+raw(input.bootstrap.reviewer)+");")()(raws,fixed,U,G),pretty=new Function("return ("+raws.roles.pretty+");")(),resultRaw=pretty(result);
need(resultRaw===raw(input.bootstrap.expected_review),"entire1940 review output byte-equal");
need(result.scope.native_or_Torch_executed===false&&result.scope.full_frontend_qualified===false,"actual native/reference remains HOLD");
const history=JSON.parse(raw(input.bootstrap.preserved_review_input_history));
need(history.complete_input_before===raw(input.bootstrap.preserved_initial_input)&&history.complete_input_after===raw(input.bootstrap.fixed_input),"complete reviewer-input correction before/after");
const e=history.complete_single_input_edit,a=history.complete_input_before,b=history.complete_input_after;
need(a.slice(e.offset,e.offset+e.before.length)===e.before&&a.slice(0,e.offset)+e.after+a.slice(e.offset+e.before.length)===b,"exact input correction forward");
need(b.slice(e.offset,e.offset+e.after.length)===e.after&&b.slice(0,e.offset)+e.before+b.slice(e.offset+e.after.length)===a,"exact input correction inverse");
need(history.complete_failure.name==="TypeError"&&history.all_candidate_HIA_and_controls_unchanged===true&&history.mathematical_word_failure===false,"first reviewer input omission retained");
return{schema:"heptatorch.main3908.exp-native-repair-fresh-source.v1",status:"PASS_COMPLETE_SOURCE_REPLAY_ACTUAL_NATIVE_REGRESSIONS_HOLD",complete_loader_checks:checks,complete_read_roster:roster,complete_review:result,complete_expected_review_identity:U.identity(resultRaw),SOURCE_only:true,native_or_Torch_or_compiler_executed:false,original_logs_or_application_payload_read:false,actual_image_identity:null,whole_original_program_rebuilt:false,full_binary32_domain_proved:false,full_frontend_qualified:false,refs_changed:false};
}