(async function runIntegratedTwoJobWorkflowReview(readWholePinnedBlob, identityUTF8) {
  const pin = {"path":"continuation/integrated_operator_profile_v1/review_two_job_workflow.js","blob_sha":"96a978c4a73f4bce7a12ba4aa98af2514cbda480","bytes":12280,"sha256":"e872183f1e017dfc45e24c4ed148d57b9264e9b77ac9c68d6e79ee55a568fcec"};
  const raw = await readWholePinnedBlob(pin);
  const actual = identityUTF8(raw);
  if (!["blob_sha", "bytes", "sha256"].every(key => actual[key] === pin[key])) throw Error("whole fixed two-job reviewer required");
  return await Function("return " + raw)()(readWholePinnedBlob, identityUTF8);
})
