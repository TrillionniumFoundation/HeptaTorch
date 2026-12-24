async function runFrozenSourceOracleReviewEntry(IO,H) {
  const REVIEW={"path":"continuation/pytorch_frozen_source_oracle_v1/review.js","blob_sha":"2b7d24edd76040411de20db062b0eb0005bac8fc","bytes":16001,"sha256":"274a28e6a730293c95c9e4e97f63252ffa24ea3687fa742cbde00bd4b0dd949c"}, FINDING={"path":"continuation/pytorch_frozen_source_oracle_v1/review-finding.json","blob_sha":"0ba121618e0c1284eb17acbfd0135941b877c620","bytes":30172,"sha256":"61c53eebe9ea25c201e920f75873e8bd24775668fae8ae449b1be2f219ac0b1f"};
  function simple(p){return {blob_sha:p.blob_sha,bytes:p.bytes,sha256:p.sha256};}
  function canon(x){if(Array.isArray(x))return x.map(canon);if(x&&typeof x==="object"){const y={};for(const k of Object.keys(x).sort())y[k]=canon(x[k]);return y;}return x;}
  function same(a,b){return JSON.stringify(canon(a))===JSON.stringify(canon(b));}
  const program=await IO.read(REVIEW);
  if(!same(H.identity(program),simple(REVIEW)))throw Error("complete review program identity");
  const actual=await Function(program+";return runFrozenSourceOracleReview")()(IO,H);
  const saved=await IO.read(FINDING);
  if(!same(H.identity(saved),simple(FINDING)))throw Error("complete sealed finding identity");
  const encoded=JSON.stringify(canon(actual),null,2)+"\n";
  if(encoded!==saved)throw Error("entire independently replayed finding differs");
  return {status:"PASS_COMPLETE_FROZEN_SOURCE_ORACLE_REPLAY_AND_SEALED_EQUALITY",
    review:REVIEW,finding:FINDING,checks:actual.checks,complete_read_count:actual.complete_read_count,
    complete_read_bytes:actual.complete_read_bytes,complete_input_census:actual.complete_input_census,
    independent_prior_wheel_parts_reassembled:6,actual_CPython:false,actual_source_acquisition:false,
    actual_CPU_compilation:false,actual_Torch_executed:false,actual_HIA:false,
    native_numeric_qualification:false,full_PyTorch_qualification:false};
}
