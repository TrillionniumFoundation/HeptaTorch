(async function reviewEntry(readWholePinnedBlob, identityUTF8) {
  const pin = {"path":"continuation/integrated_operator_profile_v1/native-power-v1/review_native.js","blob_sha":"d3950de09449ecdc976247ea3ed38497e4fa0a61","bytes":12307,"sha256":"f306d253e335a229b8b45e7679f88784ac2ade015254dce41883c6f1162614d9"};
  const raw = await readWholePinnedBlob(pin), actual = identityUTF8(raw);
  for (const key of ["blob_sha", "bytes", "sha256"])
    if (actual[key] !== pin[key]) throw Error("whole fixed native review program " + key);
  return await Function("return " + raw)()(readWholePinnedBlob, identityUTF8);
})
