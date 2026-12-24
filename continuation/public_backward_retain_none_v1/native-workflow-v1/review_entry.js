async function runBackwardWorkflowReview(IO, H) {
  const program = {"path":"continuation/public_backward_retain_none_v1/native-workflow-v1/review_complete.js","blob_sha":"f7ed1a838ea7200bb9f5b91001448d8a5e3de447","bytes":21947,"sha256":"9b61ca71bb9ced30fbf76c2341e2e18e25d6947280b1717e19323095b788bd6c"};
  const input = {"path":"continuation/public_backward_retain_none_v1/native-workflow-v1/review-input.json","blob_sha":"9f86fb7616c45dbf1fb871a586892540e3257765","bytes":6712,"sha256":"f4c4e5c2b05c567cc80209a8546eb9169f0e243b15dbc0fb41fd70ac40813ea9"};
  const expected = {"path":"continuation/public_backward_retain_none_v1/native-workflow-v1/construction-review.json","blob_sha":"2f8242ab57e19ebe129c025828eb3c47278858c3","bytes":176717,"sha256":"d3a2d35a9cff083fded34dc54b4ec769a6fb2472be6f73953bd6e52c8c997cb6"};
  const code = await IO.read(program), specification = JSON.parse(await IO.read(input));
  const result = await Function(code + ";return reviewBackwardWorkflow;")()(IO, H, specification);
  const complete = JSON.stringify(result, null, 2) + "\n";
  if (complete !== await IO.read(expected)) throw Error("sealed complete review replay differs");
  const actual = H.identity(complete);
  if (actual.blob_sha !== expected.blob_sha || actual.bytes !== expected.bytes || actual.sha256 !== expected.sha256) throw Error("sealed complete review identity differs");
  return result;
}
