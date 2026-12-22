"use strict";
function buildF64SubComponent(input,U){
 const checks=[],rows=[],bodies={},headers={};
 function need(ok,label){checks.push({label,pass:!!ok});if(!ok){const e=Error(label);e.complete_partial_result={checks,rows};throw e;}}
 function same(a,b){return JSON.stringify(a)===JSON.stringify(b);}
 function edit(raw,before,after,label,edits){need(before.length>0&&raw.split(before).length===2,label+" unique before");const next=raw.replace(before,after);need(next.split(after).length===2,label+" unique after");need(next.replace(after,before)===raw,label+" immediate full inverse");edits.push({label,before,after});return next;}
 need(input.schema==="heptatorch.f64-sub.component-input.v1","exact input schema");
 need(input.functions.length===4,"four existing functions only");
 const wanted=["binary","f64binaryad_node_valid","f64binaryad_saved_check","f64binaryad_backward"];
 for(let j=0;j<wanted.length;j++){
  const row=input.functions[j];need(row.name===wanted[j],"exact function order "+j);
  need(same(U.identity(row.complete_before),row.before_identity),row.name+" complete before identity");
  need(row.complete_before.startsWith("fn "+row.name+"(")&&row.complete_before.endsWith("\nend\n"),row.name+" whole original function");
  const original=row.complete_before,edits=[];let after=original;
  if(row.name==="binary"){
   after=edit(after,
    '  v13:bool = bool.or(v10,v12)\n',
    '  sub_two:u64 = const() {"value":2}\n  sub_operation:bool = compare.eq(kind_operation,sub_two)\n  sub_add_or_mul:bool = bool.or(v10,v12)\n  v13:bool = bool.or(sub_add_or_mul,sub_operation)\n',
    "binary kind2 joins exact old dtype/dual-tracked domain",edits);
   after=edit(after,
    '  v47:u64 = const() {"value":1}\n  v48:bool = compare.eq(compute_operation,v47)\n',
    '  v47:u64 = const() {"value":3}\n  v48:bool = compare.ne(compute_operation,v47)\n',
    "binary operations1and2 reuse original addsub tensor",edits);
  }else if(row.name==="f64binaryad_node_valid"){
   after=edit(after,
    '  v213:bool = bool.or(v210,v212)\n',
    '  sub_two:u64 = const() {"value":2}\n  sub_operation:bool = compare.eq(v206,sub_two)\n  sub_add_or_mul:bool = bool.or(v210,v212)\n  v213:bool = bool.or(sub_add_or_mul,sub_operation)\n',
    "node exact kind2 accepted with all original fields",edits);
   after=edit(after,
    '  v322:u64 = const() {"value":1}\n  v323:bool = compare.eq(saved_op,v322)\n',
    '  v322:u64 = const() {"value":3}\n  v323:bool = compare.ne(saved_op,v322)\n',
    "sub requires both Saved slots and freed flag zero",edits);
  }else if(row.name==="f64binaryad_saved_check"){
   after=edit(after,
    '  v8:u64 = const() {"value":1}\n  v9:bool = compare.eq(v7,v8)\n',
    '  v8:u64 = const() {"value":3}\n  v9:bool = compare.ne(v7,v8)\n',
    "validated add/sub do not inspect absent Saved operands",edits);
  }else{
   after=edit(after,
    '  branch v43 add(operation_s,operation_node,operation_gradient,operation_retain,v38,v41) mul_left(operation_s,operation_node,operation_gradient,operation_retain,v38,v41)\n',
    '  branch v43 add(operation_s,operation_node,operation_gradient,operation_retain,v38,v41) sub_select(operation_s,operation_node,operation_gradient,operation_retain,v38,v41,v35)\n',
    "preserve original add branch and select sub before original mul",edits);
   const anchor='block mul_left(mul_left_s:mutbuf,mul_left_node:u64,mul_left_gradient:u64,mul_left_retain:u64,mul_left_left:u64,mul_left_right:u64)\n';
   after=edit(after,anchor,input.new_sub_blocks+anchor,
    "independent negative copy and original leaf accumulation",edits);
  }
  let reversed=after;
  for(const e of edits.slice().reverse()){need(reversed.split(e.after).length===2,row.name+" reverse occurrence "+e.label);reversed=reversed.replace(e.after,e.before);}
  need(reversed===original,row.name+" complete final inverse");
  const oldHeader=original.slice(0,original.indexOf("\n")),newHeader=after.slice(0,after.indexOf("\n"));
  need(oldHeader===newHeader,row.name+" original full ABI and effects");
  rows.push({name:row.name,source_unit:row.source_unit,start:row.start,end:row.end,before_identity:row.before_identity,after_identity:U.identity(after),complete_before:original,complete_after:after,literal_edits:edits,complete_inverse:reversed});
  bodies[row.name]=after;
 }
 for(const h of input.complete_call_headers){need(!headers[h.name],"unique actual header "+h.name);headers[h.name]={parameters:h.parameters,results:h.results};}
 const text=rows.map(r=>r.complete_after).join("\n");
 need((text.match(/^fn /gm)||[]).length===4,"four complete replacement definitions zero additions");
 need(text.includes('bit.xor(sub_word,sub_sign_mask)'),"true binary64 unary negation");
 need(!input.new_sub_blocks.includes('f64binaryad_sum_computed'),"incoming seed never used as mutable shared-sum destination");
 need(input.new_sub_blocks.includes('{"function":"f64inplacead_gradient_copy"}'),"independent negative temporary allocated before mutation");
 need(!input.new_sub_blocks.includes('{"function":"f64inplacead_record"}'),"gradient temporary does not acquire an AD record");
 return {schema:"heptatorch.f64-sub.complete-component.v1",status:"SOURCE_CANDIDATE_PENDING_COMPILER_NATIVE_TORCH",basis:input.basis,changed_functions:4,added_functions:0,original_function_count_preserved:true,scope:input.scope,complete_replacements:rows,complete_after_hepta:text,complete_after_hepta_identity:U.identity(text),complete_call_headers:input.complete_call_headers,source_checks:checks,source_check_count:checks.length,actual_CPython:false,actual_native:false,actual_Torch:false,qualification:"NONE",original_populations_unchanged:["public135","typed126","fixed_mse21","shared1","reductions19","scalar61","view5"]};
}
