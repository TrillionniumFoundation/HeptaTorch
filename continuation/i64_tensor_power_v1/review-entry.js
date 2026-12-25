async function runI64TensorPowerReview(IO,H){
  const review={"path":"continuation/i64_tensor_power_v1/review.js","blob_sha":"1051c31f03a55bd71fca8122b6552b4b0809d1b9","bytes":14006,"sha256":"9ed118e151f869ea6c53433c0920879879b6525a7dca44f9f6cb0d9d1b7f406e"};
  const input={"path":"continuation/i64_tensor_power_v1/review-input.json","blob_sha":"a8597241da661f5a2c3aec1edd98841955958b61","bytes":1125,"sha256":"089f620d01d7be2149bbfc1f0c90761f4ec236a5d09d04f102211d4fe83ec6df"};
  const expected={"path":"continuation/i64_tensor_power_v1/complete-hosted-finding.json","blob_sha":"8cd32a894b80c979cc2cbb247244d61c14d6d3ca","bytes":32451,"sha256":"44180d4ae43ea17291cd46af35d47966e7cb79a1e4a45d66363e70e332260725"};
  const source=await IO.read(review), rawInput=await IO.read(input), rawExpected=await IO.read(expected);
  const result=await Function(source+";return reviewI64TensorPower")()(IO,H,JSON.parse(rawInput));
  function canonical(value){if(Array.isArray(value))return value.map(canonical);if(value&&typeof value==="object")return Object.fromEntries(Object.keys(value).sort().map(key=>[key,canonical(value[key])]));return value;}
  const encoded=JSON.stringify(canonical(result),null,2)+"\n";
  if(encoded!==rawExpected)throw Error("complete independent I64 Tensor/Tensor power finding differs");
  return {result,identity:H.identity(encoded),complete_byte_equality:true};
}
