(async function runPinnedReview(readWholePinnedBlob, identityUTF8) {
  const pin = {"path":"continuation/integrated_operator_profile_v1/actual-heaviside-v1/review_workflow.js","blob_sha":"6d3816b2fba946e9479f3351f3a9c86fa8719cea","bytes":20155,"sha256":"08502a724993e58cf220622bbd64b7095f033b8924306b9979455eaed0495826"};
  const raw = await readWholePinnedBlob(pin), got = identityUTF8(raw);
  for (const key of ["blob_sha", "bytes", "sha256"]) if (got[key] !== pin[key]) throw Error("whole review program " + key);
  return await Function("return " + raw)()(readWholePinnedBlob, identityUTF8);
})
