"use strict";
function checkNanTailMutants(input,generated,parent,check){
 const clone=x=>JSON.parse(JSON.stringify(x)),helper="r56_sgd_nan_tail_value_v1",rows=[];
 const baseline=check(input,generated,parent,generated.candidate_unit);if(!baseline.status.startsWith("PASS_"))throw Error("positive whole baseline");
 const specs=[
 ["u64-sign-mask",helper,'{"value":9223372036854775807}','{"value":9223372036854775806}'],
 ["u64-quiet-bit",helper,'{"value":2251799813685248}','{"value":2251799813685249}'],
 ["u32-sign-mask",helper,'{"value":2147483647}','{"value":2147483646}'],
 ["u32-infinity-threshold",helper,'{"value":2139095040}','{"value":2139095041}'],
 ["dtype-category",helper,"compare.ne(nan_dtype,r46_zero)","compare.eq(nan_dtype,r46_zero)"],
 ["tail-mask-width",helper,"select(r46_is_f32,r46_fifteen,r46_seven)","select(r46_is_f32,r46_seven,r46_fifteen)"],
 ["tail-start-boundary",helper,"compare.ge(nan_index,r46_prefix)","compare.gt(nan_index,r46_prefix)"],
 ["quad-order-boundary",helper,"compare.lt(nan_index,r46_quads_end)","compare.le(nan_index,r46_quads_end)"],
 ["last-of-three",helper,"bool.and(r46_is_last,r46_three_tail)","bool.or(r46_is_last,r46_three_tail)"],
 ["enabled-gate",helper,"bool.and(r46_has_decay,r46_nan_override)","bool.or(r46_has_decay,r46_nan_override)"],
 ["potential-new-trap",helper,"int.sub.wrap(nan_count,r46_one)","int.div.checked(nan_count,r46_one)"],
 ["literal-overflow",helper,'{"value":9223372036854775807}','{"value":18446744073709551616}'],
 ["fill-enable-ignored","r56_sgd_shared_fill_loop_v1",'element_count,element_index,x8,element_has_decay) {"function":"r56_sgd_nan_tail_value_v1"}','element_count,element_index,x8,r46_one) {"function":"r56_sgd_nan_tail_value_v1"}'],
 ["add-computed-payload","r56_sgd_shared_add_loop_v1",'element_count,element_index,x19,r46_one) {"function":"r56_sgd_nan_tail_value_v1"}','element_count,element_index,element_index,r46_one) {"function":"r56_sgd_nan_tail_value_v1"}']
 ];
 for(const[name,target,from,to]of specs){
  const next=clone(generated),before=next.functions[target];if(before.split(from).length!==2)throw Error("one full source mutation "+name);
  const at=before.indexOf(from),after=before.slice(0,at)+to+before.slice(at+from.length);next.functions[target]=after;
  next.candidate_unit=generated.candidate_unit.replace(before,after);
  if(next.candidate_unit===generated.candidate_unit)throw Error("actual whole-unit mutation");
  let error=null;try{check(input,next,parent,next.candidate_unit);}catch(e){error=String(e);}
  if(!error)throw Error("accepted actual source mutant "+name);
  const reverse=after.slice(0,at)+from+after.slice(at+to.length);if(reverse!==before)throw Error("complete mutation inverse");
  rows.push({name,target,byte_offset:at,before,after,actual_refusal:error,whole_inverse_equal:true});
 }
 return{schema:"heptatorch.sgd_nan_tail_actual_source_mutants.v1",status:"PASS_ALL_14_REAL_SOURCE_MUTANTS_REFUSED",count:rows.length,rows,scope:{all_input_bitpatterns_proof_checked_not_replaced_by_samples:true,no_native_or_VM_execution:true}};
}
