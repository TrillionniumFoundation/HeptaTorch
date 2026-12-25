return async function(IO,H){
"use strict";
const REVIEW={"path":"continuation/power_result_artifact_recovery_v1/review_rate_limit_delta.js","blob_sha":"0d6a7c31b37c2997b7842ee5e27a1bdef38e9406","bytes":11605,"sha256":"af8f06a5d2963cd21a6e9bedf7695c8d7a95fa5b6db55687438e730af17e6907"};
const DERIVATION={"path":"continuation/power_result_artifact_recovery_v1/rate-limit-derivation.json","blob_sha":"183359dcfbe257e8aff5867118a99ec7f65fc9ff","bytes":32990,"sha256":"d537cf5cd8bee9bc30147d0685e67a1ec036fca911765183fdfefb0fb047b845"};
const FINDING={"path":"continuation/power_result_artifact_recovery_v1/rate-limit-review.json","blob_sha":"3fda905c3f8b7d14716abf49b0de01cbb020eb24","bytes":19869,"sha256":"f7e95ceeadd5923574b1b7eb239574fb661f97d67dc7b2af2070555fb9236514"};
const eq=(a,b)=>a.blob_sha===b.blob_sha&&a.bytes===b.bytes&&a.sha256===b.sha256;
const code=await IO.read(REVIEW);if(!eq(H.identity(code),REVIEW))throw Error("whole rate delta reviewer");
const value=await Function(code)()(IO,H,{derivation:DERIVATION});
const serialized=JSON.stringify(value,null,2)+"\n",sealed=await IO.read(FINDING);
if(serialized!==sealed||!eq(H.identity(serialized),FINDING))throw Error("whole rate delta finding reproducibility");
return value;
};
