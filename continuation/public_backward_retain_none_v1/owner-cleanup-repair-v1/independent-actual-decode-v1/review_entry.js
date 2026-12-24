/* Re-run the complete immutable captured Owner decode and compare the full sealed finding. */
async function runCompleteOwnerDecodeEntry(IO,H) {
  const PROGRAM={
  "path": "continuation/public_backward_retain_none_v1/owner-cleanup-repair-v1/independent-actual-decode-v1/review_owner.js",
  "blob_sha": "aa358ccfc0197f1c4b19fad0e0e77bd95bfdfd31",
  "bytes": 30489,
  "sha256": "5e4ce0a26bf8eca2c26fb91f1d2144c54b4d3518bcfab1abf81e7e0a229fb73b"
};
  const FINDING={
  "path": "continuation/public_backward_retain_none_v1/owner-cleanup-repair-v1/independent-actual-decode-v1/complete-findings.json",
  "blob_sha": "31e5e8b3843bd43ebffc231b1d7a5a468c55c570",
  "bytes": 291446,
  "sha256": "b53cd452e1c7adc1980f35e4208b70ce6bf1ce7c2303fa157784fcf0ec4ca63e"
};
  function canonical(x){return Array.isArray(x)?x.map(canonical):x&&typeof x==="object"?Object.fromEntries(Object.keys(x).sort().map(k=>[k,canonical(x[k])])):x;}
  function check(raw,pin){const id=H.identity(raw);if(id.blob_sha!==pin.blob_sha||id.bytes!==pin.bytes||id.sha256!==pin.sha256)throw Error("whole entry input identity");}
  const body=await IO.read(PROGRAM);check(body,PROGRAM);
  const result=await Function(body+";return runCompleteOwnerDecodeReview")()(IO,H);
  const expected=await IO.read(FINDING);check(expected,FINDING);
  const actual=JSON.stringify(canonical(result),null,2)+"\n";
  if(actual!==expected)throw Error("complete Owner findings must replay byte-for-byte");
  return {schema:"heptatorch.complete-captured-owner.review-entry.v1",status:"PASS_COMPLETE_CAPTURED_OWNER_ENTRY",
    program:PROGRAM,finding:FINDING,checks:result.checks,whole_inputs:result.complete_inputs.length,
    whole_input_bytes:result.complete_inputs.reduce((n,x)=>n+x.bytes,0),
    complete_owner:result.complete_owner.identity,complete_gzip:result.gzip.identity,
    exact_eight_table_counts:result.eight_table_counts,
    complete_sealed_finding_byte_equal:true,actual_CPython:false,actual_HIA_reexecuted:false,repair_qualification:false};
}
