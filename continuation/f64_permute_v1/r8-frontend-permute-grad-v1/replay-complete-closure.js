function createPermuteGradientRepairClosure(U) {
  "use strict";
  const enc=x=>JSON.stringify(x,null,2)+"\n",same=(a,b)=>["blob_sha","bytes","sha256"].every(k=>a[k]===b[k]);
  async function run(I,readWhole){
    const checks=[],reads=[],R={};function need(ok,m){if(!ok)throw Error(m);checks.push(m);}
    need(I.schema==="heptatorch.permute-gradient-marker-repair-closure-input.v1","fixed full SOURCE repair closure input");
    const roles=Object.keys(I.sources).sort();
    const settled=await Promise.allSettled(roles.map(async role=>{const pin=I.sources[role],raw=await readWhole(pin);if(typeof raw!=="string"||!same(U.identity(raw),pin))throw Error("whole role "+role);return{role,pin,raw};}));
    for(let i=0;i<settled.length;i++){need(settled[i].status==="fulfilled","complete physical input "+roles[i]);const row=settled[i].value;R[row.role]=row.raw;reads.push({role:row.role,pin:row.pin});}
    const P=JSON.parse(R.parent_input),B={};
    const keys=Object.keys(P.inputs),pReads=await Promise.allSettled(keys.map(async role=>{const pin=P.inputs[role],raw=await readWhole(pin);if(typeof raw!=="string"||!same(U.identity(raw),pin))throw Error("whole old parent "+role);return{role,pin,raw};}));
    for(let i=0;i<pReads.length;i++){need(pReads[i].status==="fulfilled","complete unchanged old input "+keys[i]);const x=pReads[i].value;B[x.role]=x.raw;reads.push({role:"old113/"+x.role,pin:x.pin});}
    const original=Function(R.parent_generator+";return buildViewAuditPermuteRuntimeSuccessor")()(P,B,U);
    need(enc(original)===R.parent_return&&original.check_count===113&&original.previous_generator_check_count===62,"entire actual113 return and nested62 replay unchanged");
    need(enc(original.component)===R.parent_component,"entire original R8 component replay equality");
    need(original.runtime===R.before,"actual original113 candidate is the complete immediate parent");
    const result=Function(R.repair_generator+";return createPermuteGradientMarkerRepair")()(U,JSON.parse(R.edits)).run(R.before);
    need(enc(result)===R.repair_return&&result.check_count===77,"entire actual77 repair return");
    need(result.candidate_source===R.candidate&&result.complete_immediate_inverse_source===R.before,"actual whole candidate and complete immediate inverse");
    const O=JSON.parse(B.original_runtime_inverse),PC=JSON.parse(B.previous_component),routes=[];
    function swap(raw,before,after,label){need(raw.split(before).length===2,"exact whole inverse literal "+label);return raw.replace(before,after);}
    function keep(role,raw,expected){need(raw===expected,"complete inverse body "+role);routes.push({role,identity:U.identity(raw),complete_body:raw});}
    let current=R.candidate;
    for(const e of result.complete_inverse_edits)current=swap(current,e.replace,e.with,"new/"+e.role);
    keep("immediate_R8_permute_candidate",current,R.before);
    let r8=current;
    for(const[i,e]of original.component.unique_literal_edits.slice().reverse().entries())r8=swap(r8,e.after,e.before,"R8 methods/"+i);
    keep("actual_R8_public_runtime",r8,B.runtime);
    let r7=current;
    for(const[i,e]of original.component.protected_parent_differences.slice().reverse().entries())r7=swap(r7,e.after+"\n",e.before+"\n","R8 parent guards/"+i);
    keep("published_R7_permute_candidate",r7,B.previous_candidate);
    let originalCandidate=r7;
    for(const[i,e]of PC.protected_parent_differences.slice().reverse().entries())originalCandidate=swap(originalCandidate,e.after+"\n",e.before+"\n","R7 parent guards/"+i);
    need(originalCandidate===O.complete_after,"whole first original permute candidate recovered");
    for(const[i,e]of O.unique_literal_edits.slice().reverse().entries())originalCandidate=swap(originalCandidate,e.after,e.before,"original methods/"+i);
    keep("original_pre_Parameter_public_runtime",originalCandidate,O.complete_before);
    return {schema:"heptatorch.permute-gradient-marker-repair-closure.v1",status:"PASS_COMPLETE_SOURCE_ONLY_REPAIR_AND_HISTORICAL_INVERSE",complete_inputs:reads,complete_checks:checks,check_count:checks.length,whole_original113_return:U.identity(R.parent_return),original113_checks:original.checks,nested_original62_replayed:true,whole_new77_return:U.identity(R.repair_return),new77_checks:result.complete_checks,complete_original_parent_component:U.identity(R.parent_component),candidate:U.identity(R.candidate),complete_historical_inverse_routes:routes,complete_current_edits:result.complete_forward_edits,source_logic_guard_rows:2048,actual_CPython:false,actual_Torch:false,actual_native:false,installable:false,full_HIA_SOURCE_successor_joined:false,new_native_qualification:false};
  }
  return {run};
}
