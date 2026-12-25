return async function replaySharedUABatchMaterializerPeer(IO,H) {
  const reviewer={"path":"continuation/main64_shared_ua_source_cold_v1/peer-source33-batch-materializer-v1/review.js","blob_sha":"183d0a71ab6eae194f77ae33f525a886fe8ac3fc","bytes":45676,"sha256":"1c41762b00e138f647fe63c25a18e676efa85fa914d862647bc05740c5f27387"};
  const finding={"path":"continuation/main64_shared_ua_source_cold_v1/peer-source33-batch-materializer-v1/findings.json","blob_sha":"3bd99e5da28692ef3818fbc0b4a6260499cb0a6d","bytes":178615,"sha256":"f7f9e150e15c68f142bf1e21b797bd30ae2b2284308093ae2fe0e84a0ffa5fe3"};
  const raw=await IO.read(reviewer);
  const expected={blob_sha:reviewer.blob_sha,bytes:reviewer.bytes,sha256:reviewer.sha256};
  if(JSON.stringify(H.identity(raw))!==JSON.stringify(expected)) throw new Error('whole fixed reviewer identity');
  const value=await Function('return '+raw)()(IO,H);
  const sealed=await IO.read(finding);
  const expectedFinding={blob_sha:finding.blob_sha,bytes:finding.bytes,sha256:finding.sha256};
  if(JSON.stringify(H.identity(sealed))!==JSON.stringify(expectedFinding)) throw new Error('whole fixed finding identity');
  if(JSON.stringify(value,null,2)+'\n'!==sealed) throw new Error('independent limited peer whole finding byte equality');
  return value;
};
