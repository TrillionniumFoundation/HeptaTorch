async function reviewCanonicalAdmissionDerivations(H,IO,C,W){
 const eq=(a,b)=>JSON.stringify(a)===JSON.stringify(b),proofs=[],checks=[];
 const need=(ok,name)=>{if(!ok)throw Error(name);checks.push({name,pass:true})};
 const sourceRoutes=[...C.code_derivation.object.complete_ancestry_routes,...C.code_derivation.object.complete_direct_parent_routes,C.source_derivation.object];
 const routes=[...sourceRoutes,W.workflow_derivation.object,W.gate_derivation.object,W.emitter_derivation.object];
 for(let ri=0;ri<routes.length;ri++){
  const r=routes[ri],before=await IO.read(r.before),after=await IO.read(r.after);let current=before;const events=[];
  for(const [ei,e]of r.edits.entries()){
   need(typeof e.old==="string"&&e.old.length>0&&typeof e.new==="string"&&Number.isSafeInteger(e.count)&&e.count>0,"literal shape "+ri+"/"+ei);
   need(current.split(e.old).length-1===e.count,"all literal occurrences "+ri+"/"+ei);let scan=0;
   for(let n=0;n<e.count;n++){const at=current.indexOf(e.old,scan);need(at>=0,"literal preimage "+ri+"/"+ei+"/"+n);events.push({at,before:e.old,after:e.new});current=current.slice(0,at)+e.new+current.slice(at+e.old.length);scan=at+e.new.length;}
  }
  need(current===after,"whole forward "+ri);
  for(const e of [...events].reverse()){need(current.slice(e.at,e.at+e.after.length)===e.after,"inverse anchor "+ri);current=current.slice(0,e.at)+e.before+current.slice(e.at+e.after.length);}
  need(current===before,"whole inverse "+ri);proofs.push({kind:"literal",before:r.before,after:r.after,groups:r.edits.length,occurrences:events.length,complete_forward_inverse:true});
 }
 for(const [role,r]of [["fixture",C.fixture_derivation.object],["component",C.component_derivation.object],["profile",C.profile_derivation.object],["workflow_input",W.input_derivation.object]]){
  const before=await IO.read(r.before),after=await IO.read(r.after);
  function safe(v){if(typeof v==="number")need(Number.isSafeInteger(v),"safe metadata integer "+role);else if(v&&typeof v==="object")for(const q of Object.values(v))safe(q);}
  safe(JSON.parse(before));safe(JSON.parse(after));
  const replay=Function(r.replay_algorithm+";return canonicalJSONDerivation")()(before,after);
  need(eq(replay.operations,r.operations),"all ordered JSON operations "+role);
  need(eq(replay.original_object_key_orders,r.original_object_key_orders),"all original JSON object orders "+role);
  need(replay.full_forward_inverse_verified===true,"entire JSON forward inverse "+role);
  proofs.push({kind:"JSON",role,before:r.before,after:r.after,operations:r.operations.length,original_object_key_orders:r.original_object_key_orders.length,complete_forward_inverse:true});
 }
 return {schema:"heptatorch.canonical-admission.root-complete-derivation-review.v1",status:"PASS_COMPLETE_WHOLE_LITERAL_AND_METADATA_ROUTES",proofs,checks,check_count:checks.length,actual_CPython:false,actual_native:false,native_activation:false};
}