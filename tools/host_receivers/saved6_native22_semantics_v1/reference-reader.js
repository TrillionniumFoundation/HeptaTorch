function createSaved6ReferenceDataReview(D,P){
"use strict";
const{need,eq,FIELDS}=D;
const SOURCE={bytes:11342766,sha256:"79ff500283b3ef68021f6a0b2839f809e7c875a5efcae0fd4f4cc8cc286f6932"};
function referenceScope(report,receipt){
 need(report.schema==="heptatorch.rankn-f32-dag22-saved6-native3445.reference.v1"&&report.status==="PASS_ALL_TWENTYTWO_ACTUAL_PINNED_AVX2_REFERENCE_TRAJECTORIES"&&report.Torch_executed===true&&report.native_executed===false&&report.allow_unverified_local===false,"entire original reference completed");
 need(report.cpu_capability==="AVX2"&&report.c10_cpu_capability==="AVX2"&&receipt.cpu_capability==="AVX2"&&report.actual_threads===1&&report.actual_version==="2.15.0+cpu"&&report.actual_git_version==="d0f2af8b66b20da4baa50644c0cd3f887a2eae2e"&&report.complete_official_wheel_after_numerical_program===true,"actual pinned CPU reference identity");
}
function compareTrajectory(native,reference,item){
 const recipe=item.recipe,plan=item.plan,policy=P.selected(item);
 need(reference.schema==="heptatorch.rankn-f32-dag22-saved6.actual-reference-trajectory.v1"&&reference.actual_Torch_tensor_operations_executed===true&&reference.HIA_executed===false&&reference.native_executed===false&&reference.public_qualification==="HOLD"&&reference.no_Torch_error_codes_fabricated===true&&reference.source_model_or_reference_bits_not_substituted_for_actual_Torch===true,"whole actual reference trajectory boundary");
 need(native.name===reference.name&&native.name===recipe.name,"same named case");eq(native.recipe,recipe,"entire native recipe");eq(reference.recipe,recipe,"entire reference recipe");eq(native.source,SOURCE,"actual exact3445 source");
 const left=native.observations,right=reference.observations;
 eq(left.map(r=>r.label),plan.complete_tensor_observation_labels,"all native observation labels");eq(right.map(r=>r.label),plan.complete_tensor_observation_labels,"all reference observation labels");
 need(left.length===plan.tensors&&right.length===plan.tensors,"all observations without filtering");for(let i=0;i<left.length;i++)D.originalTensorEqual(left[i].comparison,right[i].tensor);
 const completed=!Object.hasOwn(recipe,"forward_refusal");need(native.forward_completed===completed&&reference.forward_completed===completed,"all original forward operations");
 if(completed){eq(native.nonleaf_retention_default_query,{status:"0",value:"0",whole_Owner_unchanged:true,enabled:false,setter93_called:false},"public94 default");eq(reference.actual_nonleaf_retention_default,{actual_retains_grad:false,setter_called:false},"Torch retention default");}
 const labels=[];if(!completed)labels.push("forward:"+recipe.forward_refusal.name);else{if(recipe.wrong_seed)labels.push("wrong-seed-atomic-refusal");labels.push(recipe.backward_expected_error?"backward-first-retained":"after-freed-ordinary57");}
 eq(reference.negative_events.map(e=>e.label),labels,"every original semantic exception in order");need(native.complete_saved6_negative_events.length===(policy?1:0),"only two selected prefix policies");
 const phases=new Map(native.complete_frames.map(row=>[row.label,row]));need(phases.size===native.complete_frames.length,"unique phase labels");
 const required=Object.keys(recipe.inputs).filter(n=>recipe.inputs[n].requires);
 for(const event of reference.negative_events){
  const phase=phases.get(event.label);need(phase&&phase.expected_status===event.expected_native_status,"same actual negative/status");
  const selected=policy&&event.label===policy.event_label;
  if(selected){
   const matched=native.complete_saved6_negative_events.filter(e=>e.label===event.label);need(matched.length===1&&phase.complete_Owner_unchanged===false&&phase.error_prefix_policy===policy.policy,"explicit original Saved6 committed-prefix branch");
   const ne=matched[0];for(const when of["before","after"]){const key="actual_leaf_gradients_"+when;eq(Object.keys(event[key]),["a","b","c"],"all reference leaf bindings "+when);eq(Object.keys(ne[key]),["a","b","c"],"all native leaf bindings "+when);
    for(const name of["a","b","c"]){const a=ne[key][name],b=event[key][name];if(b===null)need(a===null,"same null "+when+":"+name);else{need(a!==null&&typeof a==="object","same nonnull "+when+":"+name);D.originalTensorEqual(a,b);}}
   }
   need(Object.values(event.actual_leaf_gradients_before).every(v=>v===null)&&event.actual_leaf_gradients_after.a===null&&event.actual_leaf_gradients_after.b===null&&event.actual_leaf_gradients_after.c!==null,"original untouched error before/after: only c committed");
   need(event.actual_exception.type==="RuntimeError"&&typeof event.actual_exception.message==="string"&&event.native_status_not_invented_for_Torch===true&&event.actual_all_leaf_gradients_none===Object.values(event.actual_leaf_gradients_after).every(v=>v===null)&&event.actual_all_leaf_gradients_none===false&&ne.actual_all_leaf_gradients_none===false,"complete actual Torch error side effect preserved");
   P.gradient(event.actual_leaf_gradients_after.c,policy);P.gradient(ne.actual_leaf_gradients_after.c,policy);
   need(ne.transition.all_original_Saved_retained===true&&ne.transition.one_new_live_gradient_only===true&&ne.transition.work_Holds_released===true&&ne.complete_clear_proof.all_required_bindings_empty===true,"independently recomputed native prefix/held/clear lifecycle");
   continue;
  }
  need(phase.complete_Owner_unchanged===true,"all other complete Owner refusals atomic");
  if(event.wire_protocol_refusal_not_translated_to_Torch){need(!completed&&event.label==="forward:"+recipe.forward_refusal.name&&event.Torch_operation_executed_for_native_unsupported_scope===false,"original unsupported wire scope");}
  else{
   need(event.actual_exception.type==="RuntimeError"&&typeof event.actual_exception.message==="string"&&event.native_status_not_invented_for_Torch===true&&event.actual_all_leaf_gradients_none===true,"all27 original unselected runtime exceptions");
   for(const when of["before","after"]){const bindings=event["actual_leaf_gradients_"+when];eq(Object.keys(bindings),required,"all actual required leaf bindings "+when);need(Object.values(bindings).every(v=>v===null),"all original unselected bindings remain null "+when);}
  }
 }
 eq(native.complete_final_empty_Owner.live_nodes,[],"entire final Owner closure");
 return{name:recipe.name,compared_complete_tensors:left.length,original14_fields_and_history_and_device:true,complete_original_negative_events:reference.negative_events.length,all_unselected_native_Owner_atomicity_preserved:true,selected_Saved6_prefixes_compared:policy?1:0,current_native_full_PyTorch_qualification:false};
}
return Object.freeze({referenceScope,compareTrajectory});
}return createSaved6ReferenceDataReview;
