async function runPortablePowerActionsReview(IO,H) {
  const review={"path":"continuation/i64_tensor_power_v1/portable-metadata-actions-v1/review.js","blob_sha":"2ac054921cab88d32cc79719a132e70c5a6b0f54","bytes":16903,"sha256":"f0ac4a64d88a1f6126aa155e371c2923097bfb014af6f4a56b7a7f46130a08c1"},input={"path":"continuation/i64_tensor_power_v1/portable-metadata-actions-v1/review-input.json","blob_sha":"85b158e5d474667b91e21bdff49ef0010d75e85e","bytes":1996,"sha256":"fd52fc5dbcd79e21523636b2f8c1e5a0257a2c48d5243c1ea95283ec0bd81326"},finding={"path":"continuation/i64_tensor_power_v1/portable-metadata-actions-v1/complete-review.json","blob_sha":"98ceb288ea078554c6c376a245c6890d543225e6","bytes":192266,"sha256":"484d55f3c18a82f78c39c4c5c142bbbd13a2917b667c9c3ecff140959231883f"};
  const raw=await IO.read(review),iraw=await IO.read(input),expected=await IO.read(finding);
  for(const [p,body] of [[review,raw],[input,iraw],[finding,expected]]) {
    const id=H.identity(body);
    for(const name of ["blob_sha","bytes","sha256"])if(id[name]!==p[name])throw Error("complete fixed review input identity");
  }
  const result=await Function(raw+";return reviewPortablePowerActions")()(IO,H,JSON.parse(iraw));
  const canonical=x=>Array.isArray(x)?x.map(canonical):x&&typeof x==="object"?Object.fromEntries(Object.keys(x).sort().map(k=>[k,canonical(x[k])])):x;
  const encoded=JSON.stringify(canonical(result),null,2)+"\n";
  if(encoded!==expected)throw Error("complete independently reconstructed actions finding differs");
  const id=H.identity(encoded);
  for(const name of ["blob_sha","bytes","sha256"])if(id[name]!==finding[name])throw Error("complete independent actions finding identity");
  return result;
}
