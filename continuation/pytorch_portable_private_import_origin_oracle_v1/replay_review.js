return async function replayPrivateImportAuthority(IO, H) {
    const pins = {
      "review": {
        "path": "continuation/pytorch_portable_private_import_origin_oracle_v1/review.js",
        "blob_sha": "03c1240da723c57bd19d5772c88a5b5916313aa9",
        "bytes": 26477,
        "sha256": "81b1d1c254e5127169afc0a7210228ebf71292c510155499b3b11f4db9d1c186"
      },
      "input": {
        "path": "continuation/pytorch_portable_private_import_origin_oracle_v1/review-input.json",
        "blob_sha": "674af2d5a094edb7d56851f84463a643194d504f",
        "bytes": 3148,
        "sha256": "2aa5689faae42c1435b6ed8c0b95f5667e799c9aec00f1c8b717980093a092ab"
      },
      "finding": {
        "path": "continuation/pytorch_portable_private_import_origin_oracle_v1/findings.json",
        "blob_sha": "e1fcb8dee7f6b87a3dfe815bf447e58ff1797bf8",
        "bytes": 143539,
        "sha256": "1aafa2851a31ddd5e148fc6cd00476aa0910f0ac33233a2b0da073f71e9d4038"
      }
    };
    function identity(pin, raw) {
        const actual = H.identity(raw);
        for (const key of ["blob_sha", "bytes", "sha256"]) if (actual[key] !== pin[key]) throw new Error("complete entry input identity differs: " + pin.path);
    }
    const raw = await IO.read(pins.review); identity(pins.review, raw);
    const inputRaw = await IO.read(pins.input); identity(pins.input, inputRaw);
    const review = Function(raw + ";return reviewPrivateImportAuthority;")();
    const result = await review(IO, H, JSON.parse(inputRaw));
    const sealed = await IO.read(pins.finding); identity(pins.finding, sealed);
    if (JSON.stringify(result, null, 2) + "\n" !== sealed) throw new Error("complete private-import authority finding differs");
    return result;
};
