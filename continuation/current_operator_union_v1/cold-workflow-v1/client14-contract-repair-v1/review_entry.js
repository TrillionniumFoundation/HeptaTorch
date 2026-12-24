async function runUnionColdClient14RepairEntry(IO,H) {
  const program={"path":"continuation/current_operator_union_v1/cold-workflow-v1/client14-contract-repair-v1/review_complete.js","blob_sha":"a3032485072bc4bd02889269d77b950746a448c0","bytes":17326,"sha256":"7729cb3019d64e043d5947b724b88986ae13ea9a8582618a86b07832d00dadaa"};
  const sealed={"path":"continuation/current_operator_union_v1/cold-workflow-v1/client14-contract-repair-v1/complete-review.json","blob_sha":"2a502e25642a78cce275c9a66602c02b59da40d9","bytes":259222,"sha256":"afbaa647e6f5a5904d4a88396a184cd109559fa192886143c9cb367bb4b8743f"};
  const canonical=value=>Array.isArray(value)?value.map(canonical):value&&typeof value==="object"
    ?Object.fromEntries(Object.keys(value).sort().map(key=>[key,canonical(value[key])])):value;
  const raw=await IO.read(program);
  if(JSON.stringify(H.identity(raw))!==JSON.stringify({blob_sha:program.blob_sha,bytes:program.bytes,sha256:program.sha256}))
    throw Error("complete immutable review program identity");
  const run=Function(raw+";return runUnionColdClient14RepairReview")();
  const result=await run(IO,H);
  const encoded=JSON.stringify(canonical(result),null,2)+"\n";
  const saved=await IO.read(sealed);
  if(encoded!==saved || JSON.stringify(H.identity(encoded))!==JSON.stringify(
      {blob_sha:sealed.blob_sha,bytes:sealed.bytes,sha256:sealed.sha256}))
    throw Error("entire independent fresh review must equal the complete sealed finding");
  return {status:result.status,review_program:program,complete_finding:sealed,
    complete_fresh_finding_equal:true,checks:result.check_count,whole_objects:result.whole_read_count,
    whole_bytes:result.whole_read_bytes,actual_CPython:false,actual_HIA:false,
    native_numeric_qualification:false,complete_review:result};
}
