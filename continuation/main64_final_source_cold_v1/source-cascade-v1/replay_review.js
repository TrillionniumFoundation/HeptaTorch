"use strict";
return async function replayBatchBinding(IO, H) {
  const FIXED = {
  "reviewer": {
    "path": "continuation/main64_final_source_cold_v1/source-cascade-v1/review_binding.js",
    "blob_sha": "95082528911b6eff9195c4aec3f7230cbdcfc1a7",
    "bytes": 24396,
    "sha256": "59da770655e0c42458060d6262a67d42fdac291a1d9ff048c4649e45a4e9a2b5"
  },
  "input": {
    "path": "continuation/main64_final_source_cold_v1/source-cascade-v1/review-input.json",
    "blob_sha": "94ab64cdf771b9762af589ccc96308c1704fe2e9",
    "bytes": 3707,
    "sha256": "6359dc25bb926873e8370835415a955a3fa32b04da46bde46d9a0ab503d51a31"
  },
  "finding": {
    "path": "continuation/main64_final_source_cold_v1/source-cascade-v1/SOURCE-REVIEW.json",
    "blob_sha": "f0e0f082c8dc030e33b1391858818655fb8d247b",
    "bytes": 41755,
    "sha256": "83fba79aa81f132adcae0aaa5c0c0191383374a5fb7b5e006a1467bda21151f4"
  }
};
  async function complete(pin) {
    const raw = await IO.read(pin);
    const actual = H.identity(raw);
    if (actual.blob_sha !== pin.blob_sha || actual.bytes !== pin.bytes || actual.sha256 !== pin.sha256)
      throw new Error("complete batch review entry input identity differs: " + pin.path);
    return raw;
  }
  const reviewerRaw = await complete(FIXED.reviewer);
  const inputRaw = await complete(FIXED.input);
  const expectedRaw = await complete(FIXED.finding);
  const result = await Function(reviewerRaw)()(IO, H, JSON.parse(inputRaw));
  const encoded = JSON.stringify(result, null, 2) + "\n";
  if (encoded !== expectedRaw) throw new Error("complete sealed batch binding finding differs");
  return result;
};
