async function runI64PowerExact31aFunctionalReview(IO,H) {
  const program={"path":"continuation/i64_tensor_power_v1/functional-v1/review.js","blob_sha":"5dea8e1a7a41aaaf7fb1d93440a8dfa5bd18dfee","bytes":19882,"sha256":"196c3bbd172867aa750f3d2eb90170a11f1a8fe293b4a52b26beeb2d7383b2d6"};
  const input={"path":"continuation/i64_tensor_power_v1/functional-v1/review-input.json","blob_sha":"1fd2fb31056ce0a1210a835e1aa4bbe68868e253","bytes":1939,"sha256":"9f3b2d85f599c12b62f2b394c7d476b0a7ffc8656fb8a09f5154780156051286"};
  const sealed={"path":"continuation/i64_tensor_power_v1/functional-v1/complete-hosted-finding.json","blob_sha":"53ecdc3ad04f37a4bd1627e5de29ff1a39b2e179","bytes":156502,"sha256":"30b50457d71a41ae7f52e693985c6a3cc734580dd0ea439c8a2fd6a7bc874e51"};
  const same=(a,b)=>JSON.stringify(a)===JSON.stringify(b);
  function identity(p,raw){const actual=H.identity(raw);if(!same(actual,{blob_sha:p.blob_sha,bytes:p.bytes,sha256:p.sha256}))throw Error("complete entry file identity "+p.path);}
  const raw=await IO.read(program);identity(program,raw);
  const iraw=await IO.read(input);identity(input,iraw);
  const result=await Function(raw+";return reviewExactPowerFunctional")()(IO,H,JSON.parse(iraw));
  const canonical=v=>Array.isArray(v)?v.map(canonical):v&&typeof v==="object"?Object.fromEntries(Object.keys(v).sort().map(k=>[k,canonical(v[k])])):v;
  const actual=JSON.stringify(canonical(result),null,2)+"\n";
  const expected=await IO.read(sealed);identity(sealed,expected);
  if(actual!==expected)throw Error("complete finite exact31a functional source finding differs");
  return result;
}
