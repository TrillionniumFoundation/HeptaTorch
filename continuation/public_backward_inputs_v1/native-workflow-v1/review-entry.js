async function runBackwardInputsNativeEntry(IO,H) {
  const program={"path":"continuation/public_backward_inputs_v1/native-workflow-v1/review_native_workflow.js","blob_sha":"947933b6cdcc199cd1d2c41ed490f9ab308e0649","bytes":15303,"sha256":"820e5201deafd4e0284b8e0ff30f46224a9f512e4d8228ea39a65728c0cb4603"};
  const input={"path":"continuation/public_backward_inputs_v1/native-workflow-v1/review-input.json","blob_sha":"b4044010fb6e2b03a7da7a5d113005470366d7f7","bytes":913,"sha256":"95cd67ba31e073ec86ce1eb0225a542ea882b5e46b6197de36c760030a86dbe3"};
  const finding={"path":"continuation/public_backward_inputs_v1/native-workflow-v1/complete-review.json","blob_sha":"4dd05d799a5a0ea215e8f1ee8328729e53f73bdc","bytes":265039,"sha256":"64aaa93a61b777af120152df020e05e6c903b34e9cac4e71e2b1d5a627b5a641"};
  const whole=async p=>{const raw=await IO.read(p),id=H.identity(raw);for(const key of ["blob_sha","bytes","sha256"])if(id[key]!==p[key])throw Error("entry whole identity "+p.path);return raw;};
  const code=await whole(program),spec=JSON.parse(await whole(input));
  const run=Function(code+";return reviewBackwardInputsNative")();
  const result=await run(IO,H,spec);
  const saved=await whole(finding);
  if(JSON.stringify(result,null,2)+"\n"!==saved)throw Error("complete sealed replay differs");
  return result;
}
