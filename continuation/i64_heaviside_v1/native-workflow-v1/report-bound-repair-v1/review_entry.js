async function runHeavisideSourceReportBoundReview(IO,H){
  const program={"path":"continuation/i64_heaviside_v1/native-workflow-v1/report-bound-repair-v1/review_complete.js","blob_sha":"f6bd083079fb9a6af47a13589c9a8803f21016ef","bytes":13384,"sha256":"57b6412cb82b541e13462f7b0a4f9391935e3bbabcd9312cba4bbd3f329397f9"};
  const input={"path":"continuation/i64_heaviside_v1/native-workflow-v1/report-bound-repair-v1/review-input.json","blob_sha":"6203eb4b0b57d63623cedd0b2714d692e6d50571","bytes":913,"sha256":"3963f6c4e6216d7044e48dbee60d686dfb21ec783293de328bd7ac7a036a4ee0"};
  const expected={"path":"continuation/i64_heaviside_v1/native-workflow-v1/report-bound-repair-v1/review-result.json","blob_sha":"d674fbb31cd5a160fd3b059491f0929487c05c0a","bytes":117910,"sha256":"950ad075ee15feedfb33873579e01066fdd4085e09b5e3fefd755d1fb5b63b62"};
  const stable=v=>Array.isArray(v)?v.map(stable):v&&typeof v==="object"?Object.fromEntries(Object.keys(v).sort().map(k=>[k,stable(v[k])])):v;
  const value=await Function(await IO.read(program)+";return reviewHeavisideSourceReportBound;")()(IO,H,JSON.parse(await IO.read(input)));
  const raw=JSON.stringify(stable(value),null,2)+"\n";
  if(raw!==await IO.read(expected))throw Error("whole sealed report-bound review differs");
  const identity=H.identity(raw);
  for(const key of["blob_sha","bytes","sha256"])if(identity[key]!==expected[key])throw Error("whole sealed report-bound identity differs");
  return value;
}
