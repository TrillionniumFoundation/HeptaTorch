return async function replayOriginalObjectDomain(IO, H) {
  const P = {
  "review": {
    "path": "continuation/main64_object_layout_observation_v1/original-object-domain-v1/review_domain.js",
    "blob_sha": "89627da5c6d0ba84b8af5c988a03ae2c32bbae70",
    "bytes": 18613,
    "sha256": "05de5f03f3f7065f9ebedd8c218b2a38f93a76504111aeca85c641826af89a02"
  },
  "input": {
    "path": "continuation/main64_object_layout_observation_v1/original-object-domain-v1/review-input.json",
    "blob_sha": "4fa0532d7c96e440382e54d9fdbccb52d3c1a813",
    "bytes": 8770,
    "sha256": "98e30a0db079e5c8392c0ac23a88a40e837c7633b06d10ed672a7240dda7c2de"
  },
  "finding": {
    "path": "continuation/main64_object_layout_observation_v1/original-object-domain-v1/findings.json",
    "blob_sha": "800b031debd797ee1916dd37af8a731a7a577e16",
    "bytes": 181259,
    "sha256": "6ff543ae08546a0ce4228bbb1d57dda2b4dd45ac934b39ff1d63be1f1955867b"
  }
};
  const id3 = p => ({blob_sha:p.blob_sha, bytes:p.bytes, sha256:p.sha256});
  const raws = await Promise.all([IO.read(P.review), IO.read(P.input), IO.read(P.finding)]);
  for (let i = 0; i < raws.length; ++i) {
    const pin = [P.review, P.input, P.finding][i];
    if (JSON.stringify(H.identity(raws[i])) !== JSON.stringify(id3(pin)))
      throw new Error("complete original-object review binding mismatch");
  }
  const result = await Function(raws[0])()(IO, H, JSON.parse(raws[1]));
  if (JSON.stringify(result, null, 2) + "\n" !== raws[2])
    throw new Error("complete deterministic original-object domain finding differs");
  return result;
};
