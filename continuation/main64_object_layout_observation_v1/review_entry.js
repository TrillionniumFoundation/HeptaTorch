return async function replay(IO,H) {
 const REVIEW={"path":"continuation/main64_object_layout_observation_v1/review_source.js","blob_sha":"25884472cb5ff3e74406709b07cec3053a67741b","bytes":17259,"sha256":"73c77584d2908d10408fda2845efa15d719a0735972424926e550df1296f65c9"};
 const FINDING={"path":"continuation/main64_object_layout_observation_v1/complete-source-review.json","blob_sha":"1959bdb04474d41fcd16beb87a55d5bb31de4ea4","bytes":106694,"sha256":"edae6bd0c42dc85b15a7918c4505cd2ac6cc0d63c44084299b26b0b7f0aedbaf"};
 const key=p=>({blob_sha:p.blob_sha,bytes:p.bytes,sha256:p.sha256});
 const source=await IO.read(REVIEW),sealed=await IO.read(FINDING);
 if(JSON.stringify(H.identity(source))!==JSON.stringify(key(REVIEW)))throw Error("complete review identity");
 if(JSON.stringify(H.identity(sealed))!==JSON.stringify(key(FINDING)))throw Error("complete finding identity");
 const result=await Function(source)()(IO,H);
 if(JSON.stringify(result,null,2)+"\n"!==sealed)throw Error("complete independent object-layout finding differs");
 return result;
};
