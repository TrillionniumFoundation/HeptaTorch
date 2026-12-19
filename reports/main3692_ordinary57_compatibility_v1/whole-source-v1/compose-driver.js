function composeBoundMain3692(input,onProgress){
 const I=new Function(input.complete_identity)();
 const same=(a,b)=>a.bytes===b.bytes&&a.sha256===b.sha256;
 const fixed={
  identity:{bytes:2494,sha256:"df6157fb5c58533df8e1d3212c5b3d78f74c41ca80e0397bb9f048e261906565"},
  parser:{bytes:8296,sha256:"e4102cbbb70a990ac9c29010553f6b72c66ba99802e8d2e6652fad78e2b9670f"},
  composer:{bytes:9388,sha256:"cde9de95a29714a8b499be3f8cd84dcc0e2151312bcaff28dcaa5097c2ffb7cf"},
  lock:{bytes:486002,sha256:"b5e32ba555dc024e896823f497fe63fcfb1ed4bef86e5c459bc8118541668d63"},
  caller_review:{bytes:13030,sha256:"9419b009c1b587f2a5988add9719021056a138a50fcbcf4eaecd0cabe2969d82"}
 };
 for(const [key,value]of Object.entries({identity:input.complete_identity,parser:input.complete_parser,composer:input.complete_composer,lock:input.complete_lock,caller_review:input.complete_caller_review})){
  if(typeof value!=="string"||!same(I.identity(value),fixed[key]))throw Error("whole composition fixed source "+key);
 }
 const P=new Function(input.complete_parser+"\nreturn makeRetainProductionReviewPrimitives;")()(I.identity);
 let large_hashes=0,large_hash_bytes=0;
 const monitoredIdentity=raw=>{
  const result=I.identity(raw);
  if(raw.length>=10000000){
   large_hashes++;large_hash_bytes+=result.bytes;
   if(onProgress&&(large_hashes===1||large_hashes%16===0))onProgress({phase:"original_whole_source_gate",large_hashes,large_hash_bytes,last_identity:result});
  }
  return result;
 };
 const C=new Function(input.complete_composer+"\nreturn createMain3692CompatibilityComposer;")()(monitoredIdentity,P);
 const result=C.compose(input.main,input.donor,JSON.parse(input.complete_lock));
 return {source:result.source,report:result.report,execution:{
  schema:"heptatorch.main3692.original-composer-execution.v1",
  status:"PASS_ORIGINAL_WHOLE_SOURCE_COMPOSER",
  fixed_code_inputs:fixed,
  complete_original_composer_unmodified:true,
  identity_progress_hook_changes_returned_identity:false,
  large_hashes,large_hash_bytes,
  source:result.report.source,functions:result.report.functions,
  HIA_VM_executed:false,Python_executed:false,native_executed:false,Torch_executed:false,
  latest_retained_layer_included:false,qualification:"HOLD"
 }};
}
