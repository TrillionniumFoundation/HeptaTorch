async function runRootSeedPortablePowerActionsReview(IO,H) {
  const fixed={"review":{"path":"continuation/i64_tensor_power_v1/portable-root-seed-actions-v1/review.js","blob_sha":"f2eb0979d3ccc0a9a16e632782ac7eb5d7737929","bytes":25172,"sha256":"d5775af7201eccf28202e1a7ab99883831c7aa93f96134077d8f6a756f9dee63"},"input":{"path":"continuation/i64_tensor_power_v1/portable-root-seed-actions-v1/review-input.json","blob_sha":"124bc16858bd3b390727fc91fb97e779590803c3","bytes":2882,"sha256":"e4992b54be9c38b68a8cc4beab2184daa7fdf7aa2fe31c74b80a4eb3116ef984"},"finding":{"path":"continuation/i64_tensor_power_v1/portable-root-seed-actions-v1/complete-hosted-review.json","blob_sha":"aacd0309d31c9c2ebf402d6b48bff68348927cc4","bytes":363155,"sha256":"66ef81315f2254cff3b85e8ae80ed2fa3461594c50e3d36b147cd70c8e3ada58"}};
  async function read(pin) {
    const raw=await IO.read(pin),got=H.identity(raw);
    for(const k of ["blob_sha","bytes","sha256"])if(got[k]!==pin[k])throw Error("whole immutable entry identity: "+pin.path+" "+k);
    return raw;
  }
  const settled=await Promise.allSettled([read(fixed.review),read(fixed.input),read(fixed.finding)]);
  for(const row of settled)if(row.status!=="fulfilled")throw row.reason;
  const review=Function(settled[0].value+";return reviewRootSeedPortablePowerActions")();
  const result=await review(IO,H,JSON.parse(settled[1].value));
  const complete=JSON.stringify(result,null,2)+"\n";
  const actual=H.identity(complete);
  if(complete!==settled[2].value||actual.blob_sha!==fixed.finding.blob_sha||actual.bytes!==fixed.finding.bytes||actual.sha256!==fixed.finding.sha256)throw Error("complete independent root-seed Actions finding differs");
  return result;
}
