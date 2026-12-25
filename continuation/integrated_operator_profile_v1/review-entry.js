(async function runIntegratedOperatorProfileReview(readWholePinnedBlob, identityUTF8) {
  const pin = {"path":"continuation/integrated_operator_profile_v1/review.js","blob_sha":"5779a01207d1f73bb91b14ab972444d5a13b79ff","bytes":24983,"sha256":"e1287380bd247f18ba0e208bcf0d2a6e240c7a7ac323d693cf7fb3c32ae4650f"};
  const raw = await readWholePinnedBlob(pin);
  const actual = identityUTF8(raw);
  if (!["blob_sha", "bytes", "sha256"].every(key => actual[key] === pin[key]))
    throw Error("complete fixed integrated review program required");
  return await Function("return " + raw)()(readWholePinnedBlob, identityUTF8);
})
