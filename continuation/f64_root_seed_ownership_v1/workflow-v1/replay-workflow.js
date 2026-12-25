(async function replayRootSeedWorkflow(readWholePinnedBlob,identityUTF8){
"use strict";
const program={"path":"continuation/f64_root_seed_ownership_v1/workflow-v1/review-workflow.js","blob_sha":"5cc5634544e46470255dbee5194e1c31790e2fd4","bytes":13245,"sha256":"f1f75251fe91b9d0f1f2f3c53407bff29688257e56f4b6508ee6f8c7cbd77b72"},expected={"path":"continuation/f64_root_seed_ownership_v1/workflow-v1/complete-hosted-workflow-review.json","blob_sha":"b0431d44d483447986b83d4b00906981deb902d9","bytes":183509,"sha256":"e43972d61c2815659852f4a26321b1f764de3fda78a099c2fd674ed736ea4cc8"};
const fields=p=>({blob_sha:p.blob_sha,bytes:p.bytes,sha256:p.sha256});
const body=await readWholePinnedBlob(program);
if(JSON.stringify(identityUTF8(body))!==JSON.stringify(fields(program)))throw Error("complete workflow review program identity");
const result=await Function("return "+body)()(readWholePinnedBlob,identityUTF8);
const sealed=await readWholePinnedBlob(expected);
if(JSON.stringify(identityUTF8(sealed))!==JSON.stringify(fields(expected))||JSON.stringify(result,null,2)+"\n"!==sealed)throw Error("complete sealed workflow finding differs");
return result;
})
