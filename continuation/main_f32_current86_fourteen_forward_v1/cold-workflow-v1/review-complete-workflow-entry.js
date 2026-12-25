return async function runMain4395ColdWorkflowReview(IO,H) {
"use strict";
const review={"path":"continuation/main_f32_current86_fourteen_forward_v1/cold-workflow-v1/review-complete-workflow.js","blob_sha":"9fc79499e35048276dbbdda1e0e71c8c1c00fa26","bytes":35905,"sha256":"7c7aec0074877828d92b53ead0c774a789ed942401dddaa7305b5f9406b04695"}, finding={"path":"continuation/main_f32_current86_fourteen_forward_v1/cold-workflow-v1/complete-hosted-review.json","blob_sha":"f0ce3c0164a205272d9f5dc348516a37b91f626a","bytes":866890,"sha256":"4a7fff055151add897e1952b960f1d48476f29c52a2f707001f9cc939635f5a0"};
const triple=p=>({blob_sha:p.blob_sha,bytes:p.bytes,sha256:p.sha256});
async function whole(p){const got=await IO.read(p),s=typeof got==="string"?got:got.raw;if(typeof s!=="string")throw Error("whole UTF8 body required: "+p.path);const a=H.identity(s),b=triple(p);if(Object.keys(b).some(k=>a[k]!==b[k]))throw Error("whole identity refused: "+p.path);return s;}
const reviewRaw=await whole(review), expected=await whole(finding);
const result=await Function("return "+reviewRaw)()(IO,H);
const actual=JSON.stringify(result,null,2)+"\n";
if(actual!==expected)throw Error("entire deterministic4395 finding differs");
const a=H.identity(actual),b=triple(finding);if(Object.keys(b).some(k=>a[k]!==b[k]))throw Error("entire finding identity differs");
return result;
}
