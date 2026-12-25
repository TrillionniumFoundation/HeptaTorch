return async function runBatchParseReuseReview(IO,H) {
  const REVIEW = {"path":"continuation/main64_source_batch_parse_reuse_v1/review_source.js","blob_sha":"dd9e35d955878b1305ddddecdbfec7cd4e406fb2","bytes":16389,"sha256":"9ce936a1e9671ffb9c1dca8793579776464ced5598a9ed6b2a16924d888f17ce"};
  const FINDING = {"path":"continuation/main64_source_batch_parse_reuse_v1/static-review.json","blob_sha":"1cf18e9c2d05c660aaa9846cb047b260d16ad0d0","bytes":16261,"sha256":"7fbf7dab4ec554a04adb0f86f6f6376b42f071040808b54424f7874236b3a9bf"};
  function verify(raw,pin) {
    const actual = H.identity(raw);
    for (const key of ["blob_sha","bytes","sha256"])
      if (actual[key] !== pin[key]) throw Error("complete entry identity " + key);
  }
  const raw = await IO.read(REVIEW);
  verify(raw, REVIEW);
  const review = Function(raw + ";return reviewBatchParseReuse")();
  const value = await review(IO,H);
  const serialized = JSON.stringify(value,null,2)+"\n";
  const expected = await IO.read(FINDING);
  verify(expected,FINDING);
  if (serialized !== expected) throw Error("complete sealed static finding differs");
  return value;
};
