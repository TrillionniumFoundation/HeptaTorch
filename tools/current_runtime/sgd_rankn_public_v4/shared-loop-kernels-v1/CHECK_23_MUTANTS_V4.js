"use strict";
function runLoopMutants(input,generated,parentUnit,originalUnit,check){
 const copy=x=>JSON.parse(JSON.stringify(x)),rows=[];
 const baseline=check(input,generated,parentUnit,originalUnit);if(!baseline.status.startsWith("PASS_"))throw Error("positive baseline");
 function inverseSplices(before,from,to){
  if(from.length===0)throw Error("nonempty original splice");
  const edits=[];let cursor=0,delta=0;
  while(true){const at=before.indexOf(from,cursor);if(at<0)break;edits.push({before_offset:at,after_offset:at+delta,before:from,after:to});cursor=at+from.length;delta+=to.length-from.length;}
  let result=before.split(from).join(to),reverse=result;
  for(const e of [...edits].reverse()){if(reverse.slice(e.after_offset,e.after_offset+e.after.length)!==e.after)throw Error("exact inverse span");reverse=reverse.slice(0,e.after_offset)+e.before+reverse.slice(e.after_offset+e.after.length);}
  if(reverse!==before)throw Error("complete inverse source bytes");
  return{edits,exact_forward_and_reverse:true};
 }

 const specs=[
 ["legacy-wrapper-mode","r43_sgd_fill_v2",'{"value":2}','{"value":4}'],
 ["modern-wrapper-mode","r56_sgd_rankn_fill_v4",'{"value":4}','{"value":2}'],
 ["accessor-mode-predicate","r56_sgd_shared_mode_get_v1","compare.eq(mode_value,mode_four)","compare.ne(mode_value,mode_four)"],
 ["legacy-accessor-added-read","r56_sgd_shared_mode_get_v1",'  inherited:u64 = call(os,on,oi) {"function":"tget"}','  injected:u64 = call(os,on) {"function":"dptr"}\n  inherited:u64 = call(os,on,oi) {"function":"tget"}'],
 ["modern-accessor-bound","r56_sgd_shared_mode_get_v1","compare.le(rank,four)","compare.lt(rank,four)"],
 ["legacy-cache-selection","r56_sgd_shared_fill_loop_v1",'start_mode_four:u64 = const() {"value":4}','start_mode_four:u64 = const() {"value":2}'],
 ["legacy-cache-induction","r56_sgd_shared_fill_loop_v1",'start_legacy_zero:u64 = const() {"value":0}','start_legacy_zero:u64 = const() {"value":1}'],
 ["snapshot-order","r56_sgd_shared_fill_loop_v1",'call(start_snapshot_a0,start_snapshot_a2) {"function":"r56_sgd_rankn_active_rank_v4"}','call(start_snapshot_a0,start_snapshot_a3) {"function":"r56_sgd_rankn_active_rank_v4"}'],
 ["mode4-cache-forward","r56_sgd_shared_fill_loop_v1","start_snapshot_v0,start_snapshot_v1,start_snapshot_v2,start_snapshot_a10)","start_snapshot_v0,start_snapshot_v2,start_snapshot_v1,start_snapshot_a10)"],
 ["loop-index-step","r56_sgd_shared_fill_loop_v1","int.add.wrap(element_index,r46_one)","int.sub.wrap(element_index,r46_one)"],
 ["full-u64-NaN-mask","r56_sgd_shared_fill_loop_v1",'{"value":9223372036854775807}','{"value":9223372036854775808}'],
 ["full-NaN-gate","r56_sgd_shared_fill_loop_v1","bool.and(r46_has_decay,r46_nan_override)","bool.or(r46_has_decay,r46_nan_override)"],
 ["store-deletion","r56_sgd_shared_fill_loop_v1",'  x9:u64 = call(element_s,element_target,element_index,element_dtype,r46_value,element_cached_target,element_shared_mode) {"function":"r56_sgd_shared_mode_store_v1"}\n',""],
 ["first-read-order","r56_sgd_shared_fill_loop_v1",'  x6:u64 = call(element_s,element_gradient,element_index,element_dtype,element_cached_gradient,element_shared_mode) {"function":"r56_sgd_shared_mode_get_v1"}\n  x7:u64 = call(element_s,element_parameter,element_index,element_dtype,element_cached_parameter,element_shared_mode) {"function":"r56_sgd_shared_mode_get_v1"}','  x7:u64 = call(element_s,element_parameter,element_index,element_dtype,element_cached_parameter,element_shared_mode) {"function":"r56_sgd_shared_mode_get_v1"}\n  x6:u64 = call(element_s,element_gradient,element_index,element_dtype,element_cached_gradient,element_shared_mode) {"function":"r56_sgd_shared_mode_get_v1"}'],
 ["original-error-code","r56_sgd_shared_add_loop_v1",'{"value":611302}','{"value":611303}'],
 ["original-return","r56_sgd_shared_fill_loop_v1",'x12:u64 = const() {"value":1}','x12:u64 = const() {"value":0}'],
 ["unbound-access-mode","r56_sgd_shared_fill_loop_v1","element_cached_target,element_shared_mode) {\"function\":\"r56_sgd_shared_mode_store_v1\"}","element_cached_target,element_dtype) {\"function\":\"r56_sgd_shared_mode_store_v1\"}"],
 ["undeclared-host-callee","r56_sgd_shared_fill_loop_v1",'{"function":"r43_sgd_gradient_value_v2"}','{"function":"host_gradient_surrogate"}'],
 ["extra-uncovered-block","r56_sgd_shared_scale_loop_v1","end\n",'block hidden()\n  hidden_value:u64 = const() {"value":0}\n  ret(hidden_value)\nend\n'],
 ["retained-public-ABI","r43_sgd_scale_tensor_v2","start_alpha:u64","start_alpha:usize"]
 ];
 const rebuild=g=>{
  let unit=parentUnit;
  for(const n of g.removed_functions)unit=unit.replace(input.functions[n],"");
  for(const[n,b]of Object.entries(g.functions)){if(input.functions[n])unit=unit.replace(input.functions[n],b);else unit+=b;}
  const ex=parentUnit.match(/^exports\(([^\n]*)\)\n/m);if(!ex)throw Error("whole export header");
  const names=[...ex[1].split(",").filter(n=>!g.removed_functions.includes(n)),...Object.keys(g.functions).filter(n=>!input.functions[n])];
  return unit.replace(ex[0],"exports("+names.join(",")+")\n");
 };
 for(const[name,target,from,to]of specs){
  const g=copy(generated),before=g.functions[target];const expectedSites=name==="retained-public-ABI"?2:1;if(!before||before.split(from).length!==expectedSites+1)throw Error("exact mutant site count "+name);
  const after=before.split(from).join(to);g.functions[target]=after;
  let refused=false,error="";try{check(input,g,parentUnit,rebuild(g));}catch(e){refused=true;error=String(e);}
  if(!refused)throw Error("accepted actual mutant "+name);
  rows.push({name,target,before,after,...inverseSplices(before,from,to),actual_refusal:error});
 }
 const body=originalUnit.match(/^fn r43_sgd_mul_value_v2\([\s\S]*?^end\n/m)?.[0];
 const fromCall='call(f64_calculate_left,f64_calculate_right) {"function":"mul64"}',toCall='call(f64_calculate_left,f64_calculate_right) {"function":"add64"}';
 if(!body||body.split(fromCall).length!==2)throw Error("one unchanged helper effect mutation");
 const afterBody=body.replace(fromCall,toCall),altered=originalUnit.replace(body,afterBody);
 if(altered===originalUnit)throw Error("unchanged unrelated-unit mutation");
 let refused=false,error="";try{check(input,generated,parentUnit,altered);}catch(e){refused=true;error=String(e);}
 if(!refused)throw Error("accepted unrelated unit mutation");
 rows.push({name:"unrelated-complete-unit-body",target:"r43_sgd_mul_value_v2",before:body,after:afterBody,...inverseSplices(body,fromCall,toCall),actual_refusal:error});

 const oldExports=parentUnit.match(/^exports\([^\n]*\)\n/m)[0],newExports=originalUnit.match(/^exports\([^\n]*\)\n/m)[0];
 const exportCases=[["stale-original-export-header",oldExports],["missing-new-mode-export",newExports.replace("r56_sgd_shared_mode_get_v1,","")]];
 for(const[name,replacement]of exportCases){
  const alteredExport=originalUnit.replace(newExports,replacement);let error=null;
  try{check(input,generated,parentUnit,alteredExport);}catch(e){error=String(e);}
  if(!error)throw Error("accepted export mutation "+name);
  rows.push({name,before:newExports,after:replacement,exact_forward_and_reverse:alteredExport.replace(replacement,newExports)===originalUnit,actual_refusal:error});
 }
 return{schema:"heptatorch.shared_loop_source_mutants.v2",status:"PASS_ALL_23_REAL_SOURCE_MUTANTS_REFUSED",count:rows.length,rows,scope:{actual_same_complete_checker:true,native_started:false,Owner_qualified:false}};
}
