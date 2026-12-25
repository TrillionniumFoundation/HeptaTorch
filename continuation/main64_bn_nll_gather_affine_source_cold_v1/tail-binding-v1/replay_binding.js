return async function replayColdOuterBinding(IO,H){
  const reviewer={"path":"continuation/main64_bn_nll_gather_affine_source_cold_v1/tail-binding-v1/review_binding.js","blob_sha":"2925b3d59cf14bbdccb9a6483310318d3955fff2","bytes":10202,"sha256":"14a4f2b728d9087614c0b4305fa5384f03bf09d6abd999fcd1afc7b7a6ddc4ff"},finding={"path":"continuation/main64_bn_nll_gather_affine_source_cold_v1/tail-binding-v1/findings.json","blob_sha":"df878f39b40698a97268bddb9f0d09563ae7e125","bytes":102025,"sha256":"18f395096c687d5baa909d46b18b941d8fd63efcfa612fe8d9a7bcbff262c680"};
  function check(raw,p){const a=H.identity(raw);if(a.blob_sha!==p.blob_sha||a.bytes!==p.bytes||a.sha256!==p.sha256)throw Error("complete entry authority mismatch");}
  const program=await IO.read(reviewer);check(program,reviewer);
  const actual=await Function("return ("+program+"\n)")()(H).review(IO);
  const sealed=await IO.read(finding);check(sealed,finding);
  if(JSON.stringify(actual,null,2)+"\n"!==sealed)throw Error("whole sealed tail finding differs");
  return actual;
};
