async function runUnifiedEmptyPageSourceEntry(IO, H) {
  const review = {"path":"continuation/current_operator_inputs_union_v1/empty-page-reclaim-source-v1/review_source.js","blob_sha":"ae31f0e83430e0d48c4a32a55468d15d25df9ae6","bytes":18538,"sha256":"766bd030d47b3f87ca4f92f8f01e011b1ea77b04a6874649a3ae9bc182f676b5"};
  const finding = {"path":"continuation/current_operator_inputs_union_v1/empty-page-reclaim-source-v1/hosted-complete-source-finding.json","blob_sha":"af58ef955abb899eb39171463204a103d131b0a9","bytes":113319,"sha256":"217d32122211395774aff296588b02169fc236e18fd87dbffa9101af745b7045"};
  const whole = await IO.read(review);
  const identity = p => ({blob_sha:p.blob_sha, bytes:p.bytes, sha256:p.sha256});
  const canonical = value => Array.isArray(value) ? value.map(canonical) :
    value && typeof value === "object" ? Object.fromEntries(Object.keys(value).sort().map(
      key => [key, canonical(value[key])])) : value;
  const same = (a,b) => JSON.stringify(canonical(a)) === JSON.stringify(canonical(b));
  if (!same(H.identity(whole), identity(review))) throw Error("whole fixed reviewer");
  const result = await Function(whole + ";return runUnifiedEmptyPageSourceReview")()(IO,H);
  const expected = await IO.read(finding);
  const encoded = JSON.stringify(canonical(result),null,2) + "\n";
  if (!same(H.identity(expected),identity(finding)) || encoded !== expected)
    throw Error("entire recomputed source finding differs from its sealed original");
  return {status:"PASS_EXACT_SEALED_OPERATOR_INPUTS_EMPTY_PAGE_SOURCE_REPLAY",
          complete_finding:finding, checks:result.checks,
          whole_inputs:result.complete_input_count, whole_input_bytes:result.complete_input_bytes,
          complete_result:result,
          actual_CPython:false, actual_HIA_compilation:false,
          actual_HIA_execution:false, native_numeric_qualification:false,
          branch_refs_changed:false};
}
