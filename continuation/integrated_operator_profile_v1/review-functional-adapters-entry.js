(async function runIntegratedFunctionalAdapterReview(readWholePinnedBlob, identityUTF8) {
  const pin = {"path":"continuation/integrated_operator_profile_v1/review_functional_adapters.js","blob_sha":"776641ac5fe0e641dda43cb4eb8f1bd430bec0f1","bytes":14132,"sha256":"5206f9246486fd0142310567c3b2c1840ece9312c0979c89996c4b7ffca1288d"};
  const raw = await readWholePinnedBlob(pin);
  const actual = identityUTF8(raw);
  if (!["blob_sha", "bytes", "sha256"].every(key => actual[key] === pin[key]))
    throw Error("complete fixed functional adapter reviewer required");
  return await Function("return " + raw)()(readWholePinnedBlob, identityUTF8);
})
