return async function replayObservedMainF32Export(IO, H) {
  const reviewer = {"path":"continuation/actual_collector_terminal_recovery_v1/actual-main-f32-export-v1/review-observed-export.js","blob_sha":"2c4f1fe954c2eb7cd074929ab5d5eb54121a86ec","bytes":47801,"sha256":"e70c014ca8ca0f306664cf39d99d1eb0707e1c9eeb8b506fcbf2558b6c318198"};
  const finding = {"path":"continuation/actual_collector_terminal_recovery_v1/actual-main-f32-export-v1/observed-export-findings.json","blob_sha":"eb9caffac038b7579b1a418f43e13e6688cbea9d","bytes":266222,"sha256":"c3cd3d3b73a392e5afb33811a772ab885a33b079d194c06aa214f94448ea1057"};
  const identity = pin => ({blob_sha:pin.blob_sha,bytes:pin.bytes,sha256:pin.sha256});
  const raw = await IO.read(reviewer);
  if (JSON.stringify(H.identity(raw)) !== JSON.stringify(identity(reviewer))) throw new Error("complete fixed observation reviewer identity");
  const actual = await Function(raw)()(IO, H);
  const expectedRaw = await IO.read(finding);
  if (JSON.stringify(H.identity(expectedRaw)) !== JSON.stringify(identity(finding))) throw new Error("complete sealed observed finding identity");
  if (JSON.stringify(actual, null, 2) + "\n" !== expectedRaw) throw new Error("complete observed export finding differs from sealed bytes");
  return actual;
};
