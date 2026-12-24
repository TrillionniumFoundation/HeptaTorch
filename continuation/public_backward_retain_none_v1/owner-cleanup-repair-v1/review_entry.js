async function runOwnerCleanupReview(IO,H) {
  const program={"path":"continuation/public_backward_retain_none_v1/owner-cleanup-repair-v1/review_complete.js","blob_sha":"8f9820ae7aa9414307369212ddaa4ef03b652ad0","bytes":14235,"sha256":"1b2e97023ad3c7e923b71c08fb9f82efc37d1a17d8e3c69d9e2cb033d1bb6b96"};
  const input={"path":"continuation/public_backward_retain_none_v1/owner-cleanup-repair-v1/review-input.json","blob_sha":"1fc828331d30e877cc6bd5443bb10be3aee900b9","bytes":2351,"sha256":"2193bad1e872acdcb78912f785a1b9cf091dec285ca8b1171ab7e6715d8d0ff0"};
  const expected={"path":"continuation/public_backward_retain_none_v1/owner-cleanup-repair-v1/complete-hosted-finding.json","blob_sha":"7bcea9d9cb557974174d1204f3a4ff01847b48fd","bytes":165362,"sha256":"9ed4b5cfedae568b9ebb83dcdb3d13ec5a4f708cd3a873cdee2b568e5e2d24a8"};
  const code=await IO.read(program),spec=JSON.parse(await IO.read(input));
  const value=await Function(code)()(IO,H,spec);
  const complete=JSON.stringify(value,null,2)+"\n";
  if(complete!==await IO.read(expected))throw Error("complete sealed owner-cleanup finding differs");
  const actual=H.identity(complete);
  for(const key of ["blob_sha","bytes","sha256"])if(actual[key]!==expected[key])throw Error("complete sealed owner-cleanup identity differs");
  return value;
}
return runOwnerCleanupReview;
