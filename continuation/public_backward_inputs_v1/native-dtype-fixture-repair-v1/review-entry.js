async function runBackwardInputsFixtureEntry(IO,H) {
  const program={"path":"continuation/public_backward_inputs_v1/native-dtype-fixture-repair-v1/review_cascade.js","blob_sha":"73dc2f76f926d5407abf80121923344db567e2fb","bytes":10791,"sha256":"09b26fc01a345a172f72bd4ebadcc809e1ce50f5dd261a45c3e74343471020c0"};
  const input={"path":"continuation/public_backward_inputs_v1/native-dtype-fixture-repair-v1/review-input.json","blob_sha":"a123b50abb54ceb7db880a16c1fefdf298407104","bytes":378,"sha256":"254b4d0d61cd070a91b919e1724f7d4a53f1ca09e123125554783f5ac7d1c2a4"};
  const finding={"path":"continuation/public_backward_inputs_v1/native-dtype-fixture-repair-v1/complete-review.json","blob_sha":"131a5cd36a9834c888052437e4b6a255d0ab1379","bytes":184235,"sha256":"1b6e339c12f078590f58d396dd9a415e6f5e3cb8f04e9879e04493b55de2ecbd"};
  async function read(p) {const raw=await IO.read(p),id=H.identity(raw);for(const k of ["blob_sha","bytes","sha256"])if(id[k]!==p[k])throw Error("whole sealed entry identity "+p.path);return raw;}
  const code=await read(program),spec=JSON.parse(await read(input));
  const result=await Function(code+";return reviewBackwardInputsFixtureCascade")()(IO,H,spec);
  if(JSON.stringify(result,null,2)+"\n"!==await read(finding))throw Error("entire sealed fixture cascade finding differs");
  return result;
}
