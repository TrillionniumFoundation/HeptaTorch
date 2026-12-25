return async function runPowerArtifactReportInterfacePeer(IO,H) {
  const reviewPin={"path":"continuation/power_result_artifact_recovery_v1/peer-source33-report-interface-v1/review.js","blob_sha":"45aa49500bd5ec668b2706db84a4dcfbbd96fe79","bytes":23875,"sha256":"76a4d51d71b499c6def19eef073872867009afbf0c5901330199df4b15871b20"};
  const findingPin={"path":"continuation/power_result_artifact_recovery_v1/peer-source33-report-interface-v1/findings.json","blob_sha":"2e3d1cd1f9020cbf4031d04df4d7016d84aa4ab6","bytes":141659,"sha256":"849efc978f94a078204d6665766011a05ad5a9564e73aece20346a920b38d8d2"};
  const raw=await IO.read(reviewPin);
  const actual=H.identity(raw);
  for (const k of ["blob_sha","bytes","sha256"]) if(actual[k]!==reviewPin[k]) throw Error("whole fixed peer code "+k);
  const result=await Function(raw+";return reviewPowerArtifactRecovery")()(IO,H);
  const sealed=await IO.read(findingPin);
  const findingIdentity=H.identity(sealed);
  for (const k of ["blob_sha","bytes","sha256"]) if(findingIdentity[k]!==findingPin[k]) throw Error("whole fixed peer finding "+k);
  if (JSON.stringify(result,null,2)+"\n"!==sealed) throw Error("entire independent peer finding differs");
  return result;
};
