"use strict";
function buildF64CachedSources(inputs) {
  const original = Object.fromEntries(Object.entries(inputs.original_functions).map(([n,r])=>[n,r.source]));
  const names = Object.fromEntries(Object.keys(original).map(n=>[n,n.replace("rankn_f64_binary_","r56_sgd_rankn_f64_cached_")+"_v4"]));
  function one(text,oldText,newText,label) {
    if (text.split(oldText).length!==2) throw Error("non-unique edit: "+label);
    return text.replace(oldText,newText);
  }
  function rename(text) {
    for (const [oldName,newName] of Object.entries(names)) text=text.replaceAll(oldName,newName);
    return text;
  }
  const output={};
  output[names.rankn_f64_binary_layout]=rename(original.rankn_f64_binary_layout);
  output[names.rankn_f64_binary_reorder]=rename(original.rankn_f64_binary_reorder);
  let permutation=rename(original.rankn_f64_binary_permutation);
  const oldBegin="block begin_sort(be_s:mutbuf,be_left:u64,be_right:u64,be_rank:u64,be_shape:u64,be_perm:u64)\n  be_one:u64 = const() {\"value\":1}\n  jump position(be_s,be_left,be_right,be_rank,be_shape,be_perm,be_one)\n";
  const newBegin="block begin_sort(be_s:mutbuf,be_left:u64,be_right:u64,be_rank:u64,be_shape:u64,be_perm:u64)\n"+
    "  be_one:u64 = const() {\"value\":1}\n"+
    "  needs_comparison:bool = compare.gt(be_rank,be_one)\n"+
    "  branch needs_comparison snapshot(be_s,be_left,be_right,be_rank,be_shape,be_perm,be_one) done()\n"+
    "block snapshot(sp_s:mutbuf,sp_left:u64,sp_right:u64,sp_rank:u64,sp_shape:u64,sp_perm:u64,sp_position:u64)\n"+
    "  left_descriptor:u64 = call(sp_s,sp_left) {\"function\":\"dptr\"}\n"+
    "  left_rank:u64 = call(sp_s,left_descriptor) {\"function\":\"getw\"}\n"+
    "  left_shape:u64 = call(sp_s,sp_left) {\"function\":\"rankn_shape_base\"}\n"+
    "  left_strides:u64 = call(sp_s,sp_left) {\"function\":\"rankn_stride_base\"}\n"+
    "  right_descriptor:u64 = call(sp_s,sp_right) {\"function\":\"dptr\"}\n"+
    "  right_rank:u64 = call(sp_s,right_descriptor) {\"function\":\"getw\"}\n"+
    "  right_shape:u64 = call(sp_s,sp_right) {\"function\":\"rankn_shape_base\"}\n"+
    "  right_strides:u64 = call(sp_s,sp_right) {\"function\":\"rankn_stride_base\"}\n"+
    "  jump position(sp_s,left_rank,left_shape,left_strides,right_rank,right_shape,right_strides,sp_rank,sp_shape,sp_perm,sp_position)\n";
  permutation=one(permutation,oldBegin,newBegin,"permutation guarded metadata snapshot");
  const tailStart=permutation.indexOf("block position(");
  let head=permutation.slice(0,tailStart),tail=permutation.slice(tailStart);
  for(const p of ["po","pr","cp","ex","bg","ad"]) {
    tail=tail.replaceAll(p+"_left:u64,"+p+"_right:u64",["lrank","lshape","lstrides","rrank","rshape","rstrides"].map(x=>p+"_"+x+":u64").join(","));
    tail=tail.replaceAll(p+"_left,"+p+"_right",["lrank","lshape","lstrides","rrank","rshape","rstrides"].map(x=>p+"_"+x).join(","));
  }
  output[names.rankn_f64_binary_permutation]=head+tail;
  const compare=String.raw`fn r56_sgd_rankn_f64_cached_compare_v4(s:mutbuf,left_rank:u64,left_shape:u64,left_strides:u64,right_rank:u64,right_shape:u64,right_strides:u64,rank:u64,shape:u64,first:u64,second:u64) -> (u64) effects(read,write,trap) entry(start)
block start(s:mutbuf,left_rank:u64,left_shape:u64,left_strides:u64,right_rank:u64,right_shape:u64,right_strides:u64,rank:u64,shape:u64,first:u64,second:u64)
  left_decision:u64 = call(s,left_rank,left_shape,left_strides,rank,shape,first,second) {"function":"r56_sgd_rankn_f64_cached_operand_compare_v4"}
  zero:u64 = const() {"value":0}
  decided:bool = compare.ne(left_decision,zero)
  branch decided done(left_decision) other(s,right_rank,right_shape,right_strides,rank,shape,first,second)
block other(ot_s:mutbuf,ot_rank_value:u64,ot_shape_value:u64,ot_strides_value:u64,ot_rank:u64,ot_shape:u64,ot_first:u64,ot_second:u64)
  right_decision:u64 = call(ot_s,ot_rank_value,ot_shape_value,ot_strides_value,ot_rank,ot_shape,ot_first,ot_second) {"function":"r56_sgd_rankn_f64_cached_operand_compare_v4"}
  ret(right_decision)
block done(done_decision:u64)
  ret(done_decision)
end
`;
  output[names.rankn_f64_binary_compare]=compare;
  let operand=rename(original.rankn_f64_binary_operand_compare);
  operand=one(operand,"fn "+names.rankn_f64_binary_operand_compare+"(s:mutbuf,node:u64,rank:u64,shape:u64,first:u64,second:u64)","fn "+names.rankn_f64_binary_operand_compare+"(s:mutbuf,node_rank:u64,node_shape:u64,node_strides:u64,rank:u64,shape:u64,first:u64,second:u64)","operand signature");
  operand=one(operand,"block start(s:mutbuf,node:u64,rank:u64,shape:u64,first:u64,second:u64)","block start(s:mutbuf,node_rank:u64,node_shape:u64,node_strides:u64,rank:u64,shape:u64,first:u64,second:u64)","operand entry");
  operand=one(operand,"call(s,node,rank,shape,first)","call(s,node_rank,node_shape,node_strides,rank,shape,first)","first byte stride");
  operand=one(operand,"call(s,node,rank,shape,second)","call(s,node_rank,node_shape,node_strides,rank,shape,second)","second byte stride");
  output[names.rankn_f64_binary_operand_compare]=operand;
  const byteStride=String.raw`fn r56_sgd_rankn_f64_cached_byte_stride_v4(s:mutbuf,node_rank:u64,node_shape:u64,node_strides:u64,orank:u64,oshape:u64,axis:u64) -> (u64) effects(read,write,trap) entry(start)
block start(s:mutbuf,node_rank:u64,node_shape:u64,node_strides:u64,orank:u64,oshape:u64,axis:u64)
  shift:u64 = int.sub.wrap(orank,node_rank)
  present:bool = compare.ge(axis,shift)
  branch present input_axis(s,node_shape,node_strides,oshape,axis,shift) zero()
block input_axis(in_s:mutbuf,in_shape:u64,in_strides:u64,in_oshape:u64,in_axis:u64,in_shift:u64)
  relative:u64 = int.sub.wrap(in_axis,in_shift)
  width:u64 = const() {"value":8}
  input_delta:u64 = int.mul.wrap(relative,width)
  output_delta:u64 = int.mul.wrap(in_axis,width)
  shape_at:u64 = int.add.wrap(in_shape,input_delta)
  output_at:u64 = int.add.wrap(in_oshape,output_delta)
  extent:u64 = call(in_s,shape_at) {"function":"getw"}
  output_extent:u64 = call(in_s,output_at) {"function":"getw"}
  one:u64 = const() {"value":1}
  singleton:bool = compare.eq(extent,one)
  expanded:bool = compare.ne(output_extent,one)
  broadcasted:bool = bool.and(singleton,expanded)
  branch broadcasted zero() stride(in_s,in_strides,input_delta)
block stride(st_s:mutbuf,st_strides:u64,st_delta:u64)
  at:u64 = int.add.wrap(st_strides,st_delta)
  elements:u64 = call(st_s,at) {"function":"getw"}
  eight:u64 = const() {"value":8}
  bytes:u64 = int.mul.wrap(elements,eight)
  ret(bytes)
block zero()
  absent:u64 = const() {"value":0}
  ret(absent)
end
`;
  output[names.rankn_f64_binary_byte_stride]=byteStride;
  const callers={};
  for(const [name,row]of Object.entries(inputs.v4_callers))
    callers[name]=one(row.source,'{"function":"rankn_f64_binary_layout"}','{"function":"'+names.rankn_f64_binary_layout+'"}',"v4-only caller "+name);
  return {schema:"heptatorch.rankn.v4.f64_sort_cache.sources.v1",names,functions:output,callers,
    permutation_metadata_snapshot:{old:oldBegin,new:newBegin,tail_parameter_prefixes:["po","pr","cp","ex","bg","ad"]},
    scope:{source_candidate_only:true,old_shared_functions_unchanged:true,public_interfaces_unchanged:true,full_owner_preconditions_proven:false,original_vm_executed:false,python_or_native_executed:false,resource_caps_changed:false}
  };
}
