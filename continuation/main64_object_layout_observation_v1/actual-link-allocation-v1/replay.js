return async function replayActualObserverLinkAllocation(IO,H) {
  const reviewer={"path":"continuation/main64_object_layout_observation_v1/actual-link-allocation-v1/review.js","blob_sha":"07c48eb617eb8c072557391a6c1dd92442fa5faf","bytes":26973,"sha256":"2171cd73f79af2d87bbbfa50ea6ba952275f9d4ce7de6cdfd321d600f3dee79d"};
  const finding={"path":"continuation/main64_object_layout_observation_v1/actual-link-allocation-v1/findings.json","blob_sha":"6cedc577879d5b8515cb7c3ecc4c17b83cd23e09","bytes":108351,"sha256":"41538009ae6caf64a74d6b01aeda92e719d663a8be4033cd88d04ab197d67db2"};
  const r=await IO.read(reviewer),f=await IO.read(finding);
  for(const [raw,p] of [[r,reviewer],[f,finding]]) {
    const q=H.identity(raw);
    if(q.blob_sha!==p.blob_sha||q.bytes!==p.bytes||q.sha256!==p.sha256) throw new Error("complete immutable artifact identity");
  }
  const result=await Function(r+";return reviewActualObserverLinkAllocation")()(IO,H);
  const full=JSON.stringify(result,null,2)+"\n";
  if(full!==f) throw new Error("complete deterministic actual-layout finding mismatch");
  return result;
};
