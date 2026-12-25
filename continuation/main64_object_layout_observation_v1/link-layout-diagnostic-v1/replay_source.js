return async function replayFixedObjectLayoutSourceReview(IO,H) {
  "use strict";
  const REVIEW = {"path":"continuation/main64_object_layout_observation_v1/link-layout-diagnostic-v1/review_source.js","blob_sha":"a5bd588638bf27b662dd9d9d9c7a75d5fe0bb9bb","bytes":17455,"sha256":"8695d5fe9633d7a788e67c11eaf0facb866ddc5fb029b1ff704c52c3ac159ef5"};
  const INPUT = {"path":"continuation/main64_object_layout_observation_v1/link-layout-diagnostic-v1/input.json","blob_sha":"b217f55b541a9bdc65aad206643ba68b3788b76d","bytes":8323,"sha256":"944f2cffb75f4d5ed10adfe8233e76cce3de8d8b98f90cff07f88bc2dd2e4f14"};
  const FINDING = {"path":"continuation/main64_object_layout_observation_v1/link-layout-diagnostic-v1/source-findings.json","blob_sha":"2f2ed2b602ead76f32da3d90a7299e951338a6de","bytes":17943,"sha256":"ec75f49aecd684995237d8bf77bae591ceab2e3e35b2ca7971e8967bdad634d5"};
  function id(p){return {blob_sha:p.blob_sha,bytes:p.bytes,sha256:p.sha256};}
  function need(ok,message){if(!ok)throw Error("link-layout-source-replay: "+message);}
  const settled=await Promise.allSettled([IO.read(REVIEW),IO.read(FINDING)]);
  need(settled.every(x=>x.status==="fulfilled"),"whole small reviewer and finding");
  const [reviewRaw,findingRaw]=settled.map(x=>x.value);
  need(JSON.stringify(H.identity(reviewRaw))===JSON.stringify(id(REVIEW)),"reviewer three identity");
  need(JSON.stringify(H.identity(findingRaw))===JSON.stringify(id(FINDING)),"finding three identity");
  const result=await Function(reviewRaw+";return reviewLinkLayoutSource")()(IO,H,{input:INPUT});
  const raw=JSON.stringify(result,null,2)+"\n";
  need(raw===findingRaw,"complete source finding byte replay");
  return result;
};
