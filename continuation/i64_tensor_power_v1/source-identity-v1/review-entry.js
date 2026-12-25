async function runI64PowerSourceRepairReview(IO,H) {
  const review={"path":"continuation/i64_tensor_power_v1/source-identity-v1/review.js","blob_sha":"fbfc9107279a133c1b0fe487eaa7fe0a05c699a2","bytes":10200,"sha256":"ff190cec7cbe2baa3d1ebe58cdb66a6a33db70c1473904cb48d92628b11c58ce"};
  const input={"path":"continuation/i64_tensor_power_v1/source-identity-v1/review-input.json","blob_sha":"ac9c5db7465fd9eba06deb093847f352fa47aa67","bytes":1663,"sha256":"e51de8d5558938b7b25bb08044f7755f989b8f3a92a0ae3a96c08f1c6f589a27"};
  const sealed={"path":"continuation/i64_tensor_power_v1/source-identity-v1/complete-hosted-finding.json","blob_sha":"ba2f01ad2d57b5cdb0db2d5fb2d2d30a1536d22c","bytes":77971,"sha256":"c076faf8eac24117c0187a9343d836e1e7368e839ca0e35ab7f8c168de6e5e21"};
  const source=await IO.read(review), inputRaw=await IO.read(input), expected=await IO.read(sealed);
  const I=JSON.parse(inputRaw);
  if(JSON.stringify(I.review)!==JSON.stringify(review))throw Error("exact complete review program pin");
  const value=await Function(source+";return runPowerSourceContractReview")()(IO,H,I);
  const actual=JSON.stringify(value,null,2)+"\n";
  if(actual!==expected)throw Error("complete independent SOURCE repair finding differs");
  return {status:value.status,checks:value.check_count,whole_files:value.whole_file_count,
    whole_bytes:value.whole_file_bytes,finding_identity:H.identity(actual),
    exact_complete_sealed_finding_equal:true,complete_finding:value};
}
