/* Root replays the complete immutable source/cold cascade and compares the sealed result. */
async function runBackwardInputsDTypeFixtureEntry(IO,H) {
  const REVIEW = {"path":"continuation/public_backward_inputs_v1/dtype-fixture-repair-v1/review.js","blob_sha":"ab0ea65b976f2d85818f783eeefdf2513804b50b","bytes":13293,"sha256":"96a1630570b0f84fad09ccf04f986187f5c52fa814a8333b96866f96be8e60b6"};
  const FINDING = {"path":"continuation/public_backward_inputs_v1/dtype-fixture-repair-v1/complete-review.json","blob_sha":"21aebea8ddd040e8fb550e70aa0655d2efa49fc6","bytes":143355,"sha256":"f14fe775bfe0f5b288ae7fe48ad07cf48820b8c9edc9d94468f504fa5876e89b"};
  function canonical(x){return Array.isArray(x)?x.map(canonical):x&&typeof x==="object"?Object.fromEntries(Object.keys(x).sort().map(k=>[k,canonical(x[k])])):x;}
  const raw = await IO.read(REVIEW);
  const actual = await Function(raw+";return runBackwardInputsDTypeFixtureReview")()(IO,H);
  const body = JSON.stringify(canonical(actual),null,2)+"\n";
  const expected = await IO.read(FINDING);
  if (body !== expected || H.identity(body).blob_sha !== FINDING.blob_sha
      || H.identity(body).bytes !== FINDING.bytes || H.identity(body).sha256 !== FINDING.sha256)
    throw Error("complete independently replayed SOURCE fixture finding differs");
  return {schema:"heptatorch.backward-inputs.dtype-fixture.review-entry.v1",
    status:"PASS_COMPLETE_HOSTED_DTYPE_FIXTURE_CASCADE_REPLAY_ONLY",
    complete_finding:FINDING,checks:actual.check_count,whole_files:actual.complete_file_count,
    whole_bytes:actual.complete_file_bytes,actual_CPython:false,actual_HIA:false,actual_Torch:false,
    native_numeric_qualification:false};
}
