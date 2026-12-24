return async function replay(IO,H) {
  const inputPin={"path":"continuation/public_backward_inputs_v1/ordered-targets-v1/review-input.json","blob_sha":"c9cb3c260a37f4cb8479fbd8ea09e6f647a9f849","bytes":1201,"sha256":"8003ad8b7c995b0351ca711ae6d8dc64ae8368682bec58e902dafe98dcff5235"};
  const programPin={"path":"continuation/public_backward_inputs_v1/ordered-targets-v1/review_ordered_targets.js","blob_sha":"a253048ee3adffc991706c69882bf83c903ebbd7","bytes":9236,"sha256":"69ad02d60cfb9d275ed451d2e26cc17f7f470257a3cd5cab0786144e201cd2a4"};
  const findingPin={"path":"continuation/public_backward_inputs_v1/ordered-targets-v1/complete-review.json","blob_sha":"4ce565ffc13b2a32fc86db46cb082aee75d3d626","bytes":169966,"sha256":"8c11ed41e0438164fda3f9a4ff590ff4ec47c001fa0bfd1ee80498920d54c1ea"};
  const inputRaw=await IO.read(inputPin),programRaw=await IO.read(programPin),expectedRaw=await IO.read(findingPin);
  for(const [pin,raw] of [[inputPin,inputRaw],[programPin,programRaw],[findingPin,expectedRaw]]) {
    const actual=H.identity(raw);
    if(actual.blob_sha!==pin.blob_sha||actual.bytes!==pin.bytes||actual.sha256!==pin.sha256)
      throw Error("complete sealed replay endpoint identity");
  }
  const input=JSON.parse(inputRaw);
  if(JSON.stringify(input.program)!==JSON.stringify(programPin))throw Error("complete fixed review program");
  const actual=await Function(programRaw)()(IO,H,input);
  if(JSON.stringify(actual,null,2)+"\n"!==expectedRaw)throw Error("whole sealed hosted review differs");
  return actual;
};
