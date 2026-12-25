async function runPortableAcquisitionReview(IO, H) {
  const program = {
  "path": "continuation/pytorch_portable_source_oracle_v1/acquisition-v1/review.js",
  "blob_sha": "01a8a48f5de2754fdb1acf827541433425b2ed9c",
  "bytes": 13575,
  "sha256": "70ab19b81d26bb5cd904987275592a43705e9bf67d8755fba7923b60338d423b"
};
  const input = {
  "path": "continuation/pytorch_portable_source_oracle_v1/acquisition-v1/review-input.json",
  "blob_sha": "e4a793bbebbaccca21c191182da659f9122471a6",
  "bytes": 1727,
  "sha256": "51b96207336b27685422dc2acd3164cfc9e9f24fa12f46f942bdebb42c2b6cc6"
};
  const expected = {
  "path": "continuation/pytorch_portable_source_oracle_v1/acquisition-v1/hosted-finding.json",
  "blob_sha": "a2c6b05ec015b6a8198292448d2edc2e34d70e7c",
  "bytes": 72562,
  "sha256": "5aa90faaf835d36f20028e57f53ffe66aa40aaa8e5d8641873d73e10f3f3caf1"
};
  const canonical = value => Array.isArray(value) ? value.map(canonical) : value && typeof value === "object" ? Object.fromEntries(Object.keys(value).sort().map(k => [k, canonical(value[k])])) : value;
  const identity = p => ({blob_sha:p.blob_sha, bytes:p.bytes, sha256:p.sha256});
  async function whole(p) {
    const raw = await IO.read(p);
    if (JSON.stringify(canonical(H.identity(raw))) !== JSON.stringify(canonical(identity(p))))
      throw new Error("whole entry dependency identity: " + p.path);
    return raw;
  }
  const source = await whole(program), configuration = JSON.parse(await whole(input));
  const result = await Function(source + ";return reviewPortableAcquisition")()(IO, H, configuration);
  const expectedRaw = await whole(expected);
  const actualRaw = JSON.stringify(canonical(result), null, 2) + "\n";
  if (actualRaw !== expectedRaw) throw new Error("complete deterministic acquisition finding differs");
  return result;
}
