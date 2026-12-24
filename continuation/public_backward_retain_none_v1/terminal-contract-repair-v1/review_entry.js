async function runBackwardTerminalContractReview(IO, H) {
  const program = {"path":"continuation/public_backward_retain_none_v1/terminal-contract-repair-v1/review_complete.js","blob_sha":"4ccea7ff8d07ae45d2e4a755b9202f9081162092","bytes":14262,"sha256":"0e44467a6996f609831852527ad15347bcb822c39bfb877b0cd526410ba963c0"};
  const input = {"path":"continuation/public_backward_retain_none_v1/terminal-contract-repair-v1/review-input.json","blob_sha":"96b82f36d20cd74fc603cafe8553e91bf46079fb","bytes":3248,"sha256":"c7a125d27c182a6065773f58439288596eb0f0e1d1d18e2fa1a1cab1ee232719"};
  const expected = {"path":"continuation/public_backward_retain_none_v1/terminal-contract-repair-v1/construction-review.json","blob_sha":"ebc15b2e4fc18ad7e5f192cfe9cd760b039f90af","bytes":119661,"sha256":"7fa4d5a031e637b8c7d25428958f158b53f18314d87851f014695e3efa953acf"};
  const code = await IO.read(program), spec = JSON.parse(await IO.read(input));
  const value = await Function(code + ";return reviewBackwardTerminalContract;")()(IO,H,spec);
  const raw = JSON.stringify(value,null,2) + "\n";
  if (raw !== await IO.read(expected)) throw Error("complete sealed terminal-contract replay differs");
  const actual = H.identity(raw);
  for (const key of ["blob_sha","bytes","sha256"]) if(actual[key] !== expected[key]) throw Error("complete sealed terminal-contract identity differs");
  return value;
}
