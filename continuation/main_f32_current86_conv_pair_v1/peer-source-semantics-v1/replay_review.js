const REVIEW={"path":"continuation/main_f32_current86_conv_pair_v1/peer-source-semantics-v1/review_source.js","blob_sha":"9734b3683ad9edd9c354f4c6f82ba3ea1ff92952","bytes":65530,"sha256":"eab2d593983bdb6d4dda118effba7631bcedfcc14e63ebb03de219338cd2b5a5"};
const FINDING={"path":"continuation/main_f32_current86_conv_pair_v1/peer-source-semantics-v1/findings.json","blob_sha":"acd28d43802ab3f9fb8351565a74872934fe56cc","bytes":201320,"sha256":"d9dca3c3aad0857e4822a7699c77ae39c633efd87c1277e6a614eab5618e9d0f"};
return async function replay(IO,H){
  const code=await IO.read(REVIEW);
  const expected=await IO.read(FINDING);
  const result=await Function(code)()(IO,H);
  const raw=JSON.stringify(result,null,2)+'\n';
  if(raw!==expected)throw new Error('complete Conv source peer replay differs from sealed finding');
  return {status:'PASS_COMPLETE_SEALED_REPLAY',reviewer:REVIEW,finding:FINDING,checks:result.checks,whole_inputs:{count:result.whole_inputs.count,bytes:result.whole_inputs.bytes},finding_identity:H.identity(raw),qualification_transferred:false};
};
