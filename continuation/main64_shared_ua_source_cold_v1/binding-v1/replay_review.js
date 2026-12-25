return async function replaySharedUABatchMaterializerBinding(IO,H) {
 "use strict";
 const fixed={"reviewer":{"path":"continuation/main64_shared_ua_source_cold_v1/binding-v1/review_binding.js","blob_sha":"ae9f65dc25f552e1ec94b9abbfff415d1715303b","bytes":8160,"sha256":"e43f9ad3de160069150b157062b55077d39d7ecefcd179670c6237d5e9018d3d"},"input":{"path":"continuation/main64_shared_ua_source_cold_v1/binding-v1/review-input.json","blob_sha":"186254e9212c2b9a07772e01ad70b24f15f11b9d","bytes":9009,"sha256":"b2e83e35bba852a70dc1f6b8d8ad56ff2b61e0fe3d6e3c639268e9c8034ca9e7"},"finding":{"path":"continuation/main64_shared_ua_source_cold_v1/binding-v1/findings.json","blob_sha":"a032f8bf8d9814e0f56775987adc7f93105fb24d","bytes":637205,"sha256":"9a2e36fc2df6d5a38511cecb491b2e0f0eac3317e7d2d87d1da2749a663f8048"}};
 const identity=p=>({blob_sha:p.blob_sha,bytes:p.bytes,sha256:p.sha256});
 async function whole(p) {
  const text=await IO.read(p);
  const actual=H.identity(text),expected=identity(p);
  if(actual.blob_sha!==expected.blob_sha||actual.bytes!==expected.bytes||actual.sha256!==expected.sha256)
   throw Error("complete fixed entry input differs: "+p.path);
  return text;
 }
 const [reviewRaw,inputRaw,findingRaw]=await Promise.all([whole(fixed.reviewer),whole(fixed.input),whole(fixed.finding)]);
 const review=Function("return "+reviewRaw)();
 const result=await review(IO,H,JSON.parse(inputRaw));
 if(JSON.stringify(result,null,2)+"\n"!==findingRaw)
  throw Error("complete shared-UA Batch/M binding finding differs");
 return result;
};
