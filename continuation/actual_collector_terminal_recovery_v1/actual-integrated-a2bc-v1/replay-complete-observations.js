return async function replayCompleteOldIntegratedObservations(IO,H){
  const reviewer={"path":"continuation/actual_collector_terminal_recovery_v1/actual-integrated-a2bc-v1/review-complete-observations.js","blob_sha":"01133446ab4bc70971b65781d041c32a1d34ec97","bytes":39156,"sha256":"bafa631f2bf03a04b0eedb4794ea4470adc8954cd6f00fe3d085cb58cd6fc9c5"};
  const finding={"path":"continuation/actual_collector_terminal_recovery_v1/actual-integrated-a2bc-v1/complete-observed-findings.json","blob_sha":"5c1e38c40d03ab142587ecc18acfb391c733c5ba","bytes":951106,"sha256":"8c7c32e85be9486ad9f2e371f06d8e6b6f2e12339cef5680d7ebe0b98442ae6f"};
  const source=await IO.read(reviewer),expected=await IO.read(finding);
  for(const [raw,pin] of [[source,reviewer],[expected,finding]]){const got=H.identity(raw);if(!["blob_sha","bytes","sha256"].every(k=>got[k]===pin[k]))throw Error("whole fixed observation replay input identity");}
  const observed=await Function(source)()(IO,H);
  const actual=JSON.stringify(observed,null,2)+"\n";
  if(actual!==expected)throw Error("complete old integrated observation replay differs from sealed finding");
  return observed;
};
