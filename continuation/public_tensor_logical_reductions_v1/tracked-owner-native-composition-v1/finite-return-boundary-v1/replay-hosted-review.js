async function replayFiniteReturnSourceCandidate(H, IO, G) {
  const P = {
  "checker": {
    "path": "continuation/public_tensor_logical_reductions_v1/tracked-owner-native-composition-v1/finite-return-boundary-v1/review-source-candidate.js",
    "blob_sha": "4c1f9053f701c9890f48544189c2347ad8199621",
    "bytes": 24765,
    "sha256": "0d4d6d465ffe66091206c861976509fc8dd00679db1eb0c8004b8cdcde68bc08"
  },
  "input": {
    "path": "continuation/public_tensor_logical_reductions_v1/tracked-owner-native-composition-v1/finite-return-boundary-v1/review-input.json",
    "blob_sha": "f627c5f213917b8a60df22216290ed5e29b3e98a",
    "bytes": 44863,
    "sha256": "28f4748e5f470396dddfdd0b719c788b15e42f9bbbcbd0103ccaa852ee0e713f"
  },
  "expected_report": {
    "path": "continuation/public_tensor_logical_reductions_v1/tracked-owner-native-composition-v1/finite-return-boundary-v1/hosted-review.json",
    "blob_sha": "0b8e3057f49351d644e8e67b7faae07ab632cd23",
    "bytes": 568310,
    "sha256": "a3fe4d23f1b46003ba663de53a365bfdff34c8552259a05f40ea1d1425b10f5d"
  }
};
  const checker = await IO.read(P.checker);
  const inputRaw = await IO.read(P.input);
  const expected = await IO.read(P.expected_report);
  const run = Function('return (' + checker + ')')();
  const result = await run(H, IO, G, JSON.parse(inputRaw));
  const raw = JSON.stringify(result, null, 2) + '\n';
  if (raw !== expected) throw Error('complete hosted review replay bytes differ');
  const id = H.identity(raw);
  if (id.blob_sha !== P.expected_report.blob_sha || id.bytes !== P.expected_report.bytes || id.sha256 !== P.expected_report.sha256) throw Error('complete replay identity differs');
  return result;
}
