async function replayMetadataPowerReview(IO,H) {
  const REVIEW={"path":"continuation/i64_tensor_power_v1/portable-metadata-workflow-v1/review_successor.js","blob_sha":"dce83a38c2cb7ab26c376570be7c38988ea53a70","bytes":18171,"sha256":"4154ba5da27652271b5e196a31f5d51aaacdc435e43d5158bac741aaf8851561"};
  const EXPECTED={"path":"continuation/i64_tensor_power_v1/portable-metadata-workflow-v1/complete-hosted-review.json","blob_sha":"5f961371a3bb457aa0860aa241f996dfffab71e1","bytes":398979,"sha256":"3ee7d561a131adce20f215f6e16d3f908d5c55ff7762ee48acb2cbb481fa07b8"};
  function samePin(raw,pin) { const id=H.identity(raw); return ["blob_sha","bytes","sha256"].every(k=>id[k]===pin[k]); }
  const raw=await IO.read(REVIEW);
  if(!samePin(raw,REVIEW))throw Error("whole fixed metadata power reviewer");
  const run=Function(raw+";return reviewMetadataPowerSuccessor")();
  const observed=await run(pin=>IO.read(pin),body=>H.identity(body));
  const saved=await IO.read(EXPECTED);
  if(!samePin(saved,EXPECTED))throw Error("whole sealed metadata power finding");
  if(JSON.stringify(observed,null,2)+"\n"!==saved)throw Error("complete metadata power finding bytes differ");
  return observed;
}
