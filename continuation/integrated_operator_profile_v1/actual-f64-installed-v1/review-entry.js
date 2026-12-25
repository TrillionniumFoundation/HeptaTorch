(async function runIntegratedF64WorkflowReview(readWholePinnedBlob, identityUTF8) {
  const pin = {"path":"continuation/integrated_operator_profile_v1/actual-f64-installed-v1/review.js","blob_sha":"d153b579197189681c8cf51b4b8d7bb2932fd52b","bytes":16434,"sha256":"726a9fc2b3e78fc782360022a55976677e6b0f42b1022c5191bd6a31e358aae2"};
  const raw = await readWholePinnedBlob(pin);
  const actual = identityUTF8(raw);
  if (!["blob_sha", "bytes", "sha256"].every(key => actual[key] === pin[key]))
    throw Error("complete fixed F64 workflow reviewer required");
  return await Function("return " + raw)()(readWholePinnedBlob, identityUTF8);
})
