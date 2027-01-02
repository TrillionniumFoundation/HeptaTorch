function buildRepeatPatch(inputs) {
"use strict";
const copies=[];
const oldPrefix="sum32_broadcast_logical_",newPrefix="sum32_repeat_logical_";
for(const before of inputs.providers){
 const oldName=before.match(/^fn (\w+)/)[1],name=oldName.replace(oldPrefix,newPrefix),map=[],lines=before.trimEnd().split("\n");let block=null;
 for(const line of lines){
  let next=line.replaceAll(oldPrefix,newPrefix);
  const bm=line.match(/^block (\w+)\(([^)]*)\)$/);
  if(line.startsWith("fn "))next=next.replace(") ->",",entry_ctx_origin:u64,entry_ctx_perm:u64) ->");
  else if(bm){block=bm[1];next=next.slice(0,-1)+(bm[2]?",":"")+block+"_ctx_origin:u64,"+block+"_ctx_perm:u64)";}
  else if(/^  (jump|branch) /.test(line)){next=next.replace(/(\w+)\(([^()]*)\)/g,(_,n,args)=>n+"("+args+(args?",":"")+block+"_ctx_origin,"+block+"_ctx_perm)");}
  else if(line.includes('{"function":"tget"}')){
   const mt=line.match(/^  (\w+):u64 = call\(([^)]+)\) \{"function":"tget"\}$/);if(!mt)throw Error("whole tget statement");const a=mt[2].split(",");if(a.length!==3)throw Error("tget arity");const ix="repeat_index_"+mt[1];
   next="  "+ix+":u64 = int.add.wrap("+block+"_ctx_origin,"+a[2]+")\n  "+mt[1]+":u64 = call("+a[0]+","+a[1]+","+ix+","+block+'_ctx_perm) {"function":"sum32_repeat_element_v1"}';
  }else if(line.includes('"function":"'+oldPrefix)){
   next=next.replace(/\) \{"function"/,","+block+"_ctx_origin,"+block+"_ctx_perm) {\"function\"");
  }
  map.push({before:line+"\n",after:next+"\n"});
 }
 const after=map.map(x=>x.after).join("");if(map.map(x=>x.before).join("")!==before)throw Error("provider whole bytes");
 const floats=s=>s.split("\n").filter(l=>l.includes('"function":"native_softmax_exact_add"'));
 if(JSON.stringify(floats(before))!==JSON.stringify(floats(after)))throw Error("float arithmetic changed");
 copies.push({name,original_provider:oldName,before,after,line_relation:map,all_original_floating_calls_and_operand_order_byte_equal:true});
}
const before=inputs.reduce;const edits=[
 {before:"  branch sum32_dense_ok sum32_scalar_calculate(sum32_ls,sum32_lop,sum32_lx,sum32_ly,sum32_ln,sum32_lzero,sum32_one) b7(sum32_ls,sum32_lop,sum32_lx,sum32_ly,sum32_ln,sum32_lzero,sum32_lzero)\n",after:"  branch sum32_dense_ok sum32_scalar_calculate(sum32_ls,sum32_lop,sum32_lx,sum32_ly,sum32_ln,sum32_lzero,sum32_one) sum32_repeat_admit(sum32_ls,sum32_lop,sum32_lx,sum32_ly,sum32_ln,sum32_lzero)\n"},
 {before:"  branch br_rank_ok sum32_broadcast_shape(br_s,br_op,br_x,br_y,br_n,br_zero,br_p) b7(br_s,br_op,br_x,br_y,br_n,br_zero,br_zero)\n",after:"  branch br_rank_ok sum32_broadcast_shape(br_s,br_op,br_x,br_y,br_n,br_zero,br_p) sum32_repeat_admit(br_s,br_op,br_x,br_y,br_n,br_zero)\n"}
];
const appended="block sum32_repeat_admit(repeat_as:mutbuf,repeat_aop:u64,repeat_ax:u64,repeat_ay:u64,repeat_an:u64,repeat_az:u64)\n  repeat_admitted:u64 = call(repeat_as,repeat_ax) {\"function\":\"sum32_repeat_eligible_v1\"}\n  repeat_one:u64 = const() {\"value\":1}\n  repeat_ok:bool = compare.eq(repeat_admitted,repeat_one)\n  branch repeat_ok sum32_repeat_calculate(repeat_as,repeat_aop,repeat_ax,repeat_ay,repeat_an) b7(repeat_as,repeat_aop,repeat_ax,repeat_ay,repeat_an,repeat_az,repeat_az)\nblock sum32_repeat_calculate(repeat_cs:mutbuf,repeat_cop:u64,repeat_cx:u64,repeat_cy:u64,repeat_cn:u64)\n  repeat_value:u64 = call(repeat_cs,repeat_cx,repeat_cn) {\"function\":\"sum32_repeat_sum_v1\"}\n  jump b9(repeat_cs,repeat_cop,repeat_cx,repeat_cy,repeat_cn,repeat_value)\n";
let after=before;for(const e of edits){if(after.split(e.before).length!==2)throw Error("unique branch");after=after.replace(e.before,e.after);}if(!after.endsWith("end\n"))throw Error("terminator");after=after.slice(0,-4)+appended+"end\n";
let inverse=after.replace(appended,"");for(const e of[...edits].reverse()){if(inverse.split(e.after).length!==2)throw Error("unique inverse");inverse=inverse.replace(e.after,e.before);}if(inverse!==before)throw Error("whole reduce inverse");
const callseq=s=>Array.from(s.matchAll(/"function":"([^"]+)"/g),m=>m[1]);const oldcalls=callseq(before),newcalls=callseq(after);if(JSON.stringify(newcalls)!==JSON.stringify([...oldcalls,"sum32_repeat_eligible_v1","sum32_repeat_sum_v1"]))throw Error("exact additional two call sites");
return {schema:"heptatorch.f32-repeat-rank34.full-function-patch.v1",parent_runtime:{bytes:16237479,sha256:"240d43410815cfb9c57d0c18c70e176330b4a2b5bcec9bf3c1fc62978e9d74b7"},parent_profile:{bytes:86249,sha256:"c22febfb63f43bd021b8f3d3d921a0c61bc217c029eabe3b31492ced3d2a6314"},unit:"source82/tools/current_runtime/source/units/scan3920v1_19.hepta",changed_functions:[{name:"reduce",before,after,exact_branch_edits:edits,appended_blocks:appended,old_calls:oldcalls,new_calls:newcalls,whole_inverse_equal:true}],private_clones:copies,new_geometry_functions:inputs.integer_functions,added_functions:[...inputs.integer_functions.map(s=>s.match(/^fn (\w+)/)[1]),...copies.map(x=>x.name)],scope:{dtype:0,operation:7,ranks:[3,4],nonempty:true,requires_at_least_one_axis_size_gt_one_and_stride_zero:true,max_element_stride:"2305843009213693951",other_domains:"Unchanged original paths, including all rank2 providers and branch.",address_provider:"Complete original tget after exact TensorIterator permutation-index mapping.",negative_stride_admission:false,arithmetic_provider:"Complete original native_softmax_exact_add; all three original cascade/lane/vector templates retain floating calls and operand order.",physical_alias_precondition:"Existing valid_f32, to_view_refresh and successful distinct scalar tnew; input descriptor and metadata are read-only throughout new helpers.",native_executed:false,original_source_VM_executed:false,complete113_source_gate_executed:false,whole_Owner_proof:false}};
}

