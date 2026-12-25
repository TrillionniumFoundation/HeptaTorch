return async function replay(IO,H) {
  const REVIEW={"path":"continuation/main64_object_layout_observation_v1/source-binding-v1/review_source.js","blob_sha":"0e5b51b5b11db6501bbc2022260c29e924d68763","bytes":23991,"sha256":"2dcafb520f0da6e78d409646988a61573ada16338a9c8adbe8af69fdae7fa62f"};
  const FINDING={"path":"continuation/main64_object_layout_observation_v1/source-binding-v1/findings.json","blob_sha":"1102cb98840430bff28bf81349668a41bb259d4c","bytes":183015,"sha256":"a2fc19f2294b8d0507460ae60f9a754e5087b19382dd667d8ec40e5828a5aa76"};
  const review=await IO.read(REVIEW),sealed=await IO.read(FINDING);
  for(const [raw,pin] of [[review,REVIEW],[sealed,FINDING]]){
    const got=H.identity(raw);
    if(["blob_sha","bytes","sha256"].some(k=>got[k]!==pin[k]))
      throw Error("complete fixed replay dependency differs");
  }
  const result=await Function(review)()(IO,H);
  const raw=JSON.stringify(result,null,2)+"\n";
  if(raw!==sealed)throw Error("complete independent source-binding finding differs");
  return result;
};
