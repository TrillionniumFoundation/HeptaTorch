return async function replayParseReuseColdAndWorkflowPeer(IO,H) {
  const reviewer={"path":"continuation/main64_source_batch_parse_reuse_v1/peer-native-activation-cascade-v1/review.js","blob_sha":"21c3482095693d54d0e542a622fd1cdc9d7be560","bytes":39802,"sha256":"eccc3a3ac4b9a16b14c8c60dee4ea2e6250ce926ede6e847cd8eda90f18024ca"};
  const finding={"path":"continuation/main64_source_batch_parse_reuse_v1/peer-native-activation-cascade-v1/findings.json","blob_sha":"0365392266e56979bd1e85bc8062058db68c9f33","bytes":147600,"sha256":"2e440d68b990b8a4781630b45cb8da312e61862252a793b441824b97a78a2d92"};
  const id=p=>({blob_sha:p.blob_sha,bytes:p.bytes,sha256:p.sha256});
  const equal=(a,b)=>a.blob_sha===b.blob_sha&&a.bytes===b.bytes&&a.sha256===b.sha256;
  const source=await IO.read(reviewer);
  if(!equal(H.identity(source),id(reviewer)))throw Error("Whole finite reviewer identity differs");
  const result=await Function("return "+source)()(IO,H);
  const raw=JSON.stringify(result,null,2)+"\n";
  const sealed=await IO.read(finding);
  if(!equal(H.identity(sealed),id(finding))||raw!==sealed)throw Error("Complete independent downstream finding differs");
  return result;
}
