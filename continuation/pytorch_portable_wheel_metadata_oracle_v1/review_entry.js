async function runPortableMetadataAuthorityReview(IO, H) {
  const program = {
  "path": "continuation/pytorch_portable_wheel_metadata_oracle_v1/review.js",
  "blob_sha": "8908b8d4eede8b21eeb3a319bdbdc6ce778c8283",
  "bytes": 17484,
  "sha256": "7d3a17b8e92df6b4523460da4339c98227c6266bb3c3aa03c1574dde6d3c90ac"
};
  const input = {
  "path": "continuation/pytorch_portable_wheel_metadata_oracle_v1/review-input.json",
  "blob_sha": "80db36bc46588e78d18c5e1b7e308cfd7db88735",
  "bytes": 2325,
  "sha256": "e0d8ed4015d7caf59346cd162aaa70957cefb23cd33e6c0597d5d90e63598668"
};
  const expected = {
  "path": "continuation/pytorch_portable_wheel_metadata_oracle_v1/hosted-finding.json",
  "blob_sha": "bf2c4525fd9053c1b34857e66a3aceda0357a845",
  "bytes": 180882,
  "sha256": "95f5e1064f8ef48af13e9e66169add6abf8116d60110555c29796c83fc7fbd67"
};
  const canonical = v => Array.isArray(v) ? v.map(canonical) : v && typeof v === "object" ?
    Object.fromEntries(Object.keys(v).sort().map(k=>[k,canonical(v[k])])) : v;
  const id = p => ({blob_sha:p.blob_sha,bytes:p.bytes,sha256:p.sha256});
  async function whole(p) {
    const raw = await IO.read(p);
    if(JSON.stringify(canonical(H.identity(raw))) !== JSON.stringify(canonical(id(p))))
      throw new Error("complete entry dependency identity: " + p.path);
    return raw;
  }
  const source = await whole(program), configuration = JSON.parse(await whole(input));
  const result = await Function(source + ";return reviewPortableMetadataAuthority")()(IO,H,configuration);
  const expectedRaw = await whole(expected);
  if(JSON.stringify(canonical(result),null,2)+"\n" !== expectedRaw)
    throw new Error("complete deterministic metadata-authority finding differs");
  return result;
}
