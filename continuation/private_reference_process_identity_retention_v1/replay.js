async function replayRetentionSource(IO,H){
  const reviewer={"path":"continuation/private_reference_process_identity_retention_v1/review_source.js","blob_sha":"7ed5d3d617263c0b9bca8ea0e48dfd790502682c","bytes":9884,"sha256":"8ce20aba76528c2dccfa3fa0aa24f3623c8e17b0c4b5f7e69ac83bf3ac243fbb"};
  const finding={"path":"continuation/private_reference_process_identity_retention_v1/source-review.json","blob_sha":"8b5c9dbc850e5957a2f77c6b16a1d71b0fabb166","bytes":17408,"sha256":"e7f6690a6cc4e2f8fadb98010f159058c7743ddb3543754c47b2e2a745e690a2"};
  const raw=await IO.read(reviewer);
  const value=await Function("return "+raw)()(IO,H);
  if(JSON.stringify(value,null,2)+"\n"!==await IO.read(finding))throw Error("source-only retention review differs from sealed full result");
  return value;
}
