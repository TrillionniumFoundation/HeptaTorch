"use strict";
const REVIEW={"path":"continuation/current_operator_inputs_union_v1/empty-page-reclaim-cold-workflow-v1/review_cold.js","blob_sha":"13fe59d7c470f3e0c3b4a15cf4727a78e90d0d0a","bytes":16395,"sha256":"0a4c6e92c32b227a253313cc4c924844f3ea26a680a66995d48cfee19ddcae4a"};
const FINDING={"path":"continuation/current_operator_inputs_union_v1/empty-page-reclaim-cold-workflow-v1/hosted-complete-cold-finding.json","blob_sha":"1c508bec5e80f3dbf806d1f6def54e3e4167157b","bytes":520887,"sha256":"e83594a58c9c5e01a0f83a39b69ba7b76e09c36544e5a5bfd918cfd02516b823"};

async function runCombinedEmptyPageColdEntry(IO,H){
  function canonical(v){if(Array.isArray(v))return v.map(canonical);if(v&&typeof v==="object"){const o={};for(const k of Object.keys(v).sort())o[k]=canonical(v[k]);return o;}return v;}
  function encode(v){return JSON.stringify(canonical(v),null,2)+"\n";}
  function same(a,b){return encode(a)===encode(b);}
  const source=await IO.read(REVIEW);
  if(!same(H.identity(source),{blob_sha:REVIEW.blob_sha,bytes:REVIEW.bytes,sha256:REVIEW.sha256}))
    throw Error("complete fixed ordinary cold reviewer");
  const actual=await Function(source+";return runCombinedEmptyPageColdReview")()(IO,H);
  const original=await IO.read(FINDING);
  if(!same(H.identity(original),{blob_sha:FINDING.blob_sha,bytes:FINDING.bytes,sha256:FINDING.sha256})
     ||encode(actual)!==original)throw Error("entire ordinary cold review differs from sealed finding");
  return {status:"PASS_COMPLETE_REPLAY_EQUALS_SEALED_COMBINED_EMPTY_PAGE_COLD_FINDING",
    complete_finding:FINDING,checks:actual.check_count,whole_inputs:actual.whole_input_count,
    whole_input_bytes:actual.whole_input_bytes,complete_result:actual,
    actual_CPython:false,actual_HIA_compilation:false,actual_HIA_execution:false,
    actual_Torch:false,native_numeric_qualification:false,compatibility_qualification:false,
    new_protocol_or_memory_tests_added:false};
}
