return async function(IO,H){
"use strict";
const REVIEW={"path":"continuation/power_result_artifact_recovery_v1/review_source.js","blob_sha":"859c9cc9ce0a083f2cb6541156aedad6c8d0431c","bytes":14191,"sha256":"91fcb34149f16701e90f2b70706aeb04c9260cbf1aca0849a9953d16821a7941"};
const DESIGN={"path":"continuation/power_result_artifact_recovery_v1/design-and-source-binding.json","blob_sha":"d1b22194befc41b20ba842d413fc07f4a3e60cd9","bytes":12410,"sha256":"399a909274fa1e791378395bcdb8a349c1c1507bee5f3781559613d5d646388d"};
const FINDING={"path":"continuation/power_result_artifact_recovery_v1/source-review.json","blob_sha":"5789dc50bdc7fa2a08fe2a7da2abbbbb8c5c7f96","bytes":16873,"sha256":"0d318be4acbe8008d3765a95670030281e416e879c7d68ec240ffa1b29a6b85d"};
const same=(a,b)=>a.blob_sha===b.blob_sha&&a.bytes===b.bytes&&a.sha256===b.sha256;
const raw=await IO.read(REVIEW);if(!same(H.identity(raw),REVIEW))throw Error("whole recovery source reviewer");
const value=await Function(raw)()(IO,H,{design:DESIGN});
const serialized=JSON.stringify(value,null,2)+"\n";
const original=await IO.read(FINDING);
if(serialized!==original||!same(H.identity(serialized),FINDING))throw Error("whole recovery static finding reproducibility");
return value;
};
