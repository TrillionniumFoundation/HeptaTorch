function deriveCumsumF64BinaryChainFix(before,U,G){
 const prior='  branch v9 yes() unary(kind_s,kind_node,v4,v7)\n';
 const after=String.raw`  branch v9 yes() binary_select(kind_s,kind_node,v4,v7)
block binary_select(binary_s:mutbuf,binary_node:u64,binary_p:u64,binary_op:u64)
  binary_valid:u64 = call(binary_s,binary_node) {"function":"f64binaryad_node_valid"}
  binary_one:u64 = const() {"value":1}
  binary_selected:bool = compare.eq(binary_valid,binary_one)
  branch binary_selected binary_saved(binary_s,binary_node) unary(binary_s,binary_node,binary_p,binary_op)
block binary_saved(saved_binary_s:mutbuf,saved_binary_node:u64)
  saved_binary_result:u64 = call(saved_binary_s,saved_binary_node) {"function":"f64binaryad_saved_check"}
  ret(saved_binary_result)
`;
 const at=before.indexOf(prior);
 if(at<0||before.indexOf(prior,at+prior.length)>=0)throw Error("unique complete original binary chain routing anchor");
 const current=before.slice(0,at)+after+before.slice(at+prior.length);
 const restored=current.slice(0,at)+prior+current.slice(at+after.length);
 if(restored!==before)throw Error("entire binary chain literal inverse");
 const identity=raw=>({blob_sha:G(raw,U),...U.identity(raw)});
 return {
 schema:"heptatorch.f64-cumsum.binary-parent-chain-fix.v1",
 status:"SOURCE_ONLY_PRE_NATIVE_REVIEW",
 name:"f64ad_chain_check",complete_before:before,complete_after:current,
 before_identity:identity(before),after_identity:identity(current),
 edits:[{label:"delegate admitted binary parent to its complete original dual-Saved validator",
 offset:at,before:prior,after,complete_before:identity(before),complete_after:identity(current)}],
 complete_inverse:true,entire_unchanged_prefix_bytes:at,
 entire_unchanged_suffix_bytes:before.length-at-prior.length,
 ABI:{parameters:["mutbuf","u64"],results:["u64"],effects:["read","write","trap"]},
 calls_added:["f64binaryad_node_valid","f64binaryad_saved_check"],
 original_other_routes_byte_unchanged:true,
 previous_component:"8a8f001e49e3be0fb2775b688f0465b30a948e73",
 actual_native:false,actual_CPython:false,actual_Torch:false,original_qualifications_inherited:false
 };
}
