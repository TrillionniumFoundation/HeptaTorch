return async function runBatchNormSourceReview(IO,H){
"use strict";
const reviewer={"path":"continuation/main_f32_current86_batchnorm_cfg_v1/review_source.js","blob_sha":"34cb758eb75aa6769b56a3c110000748bd673ee5","bytes":27847,"sha256":"cba9eab0dc8c8aefb6afde00eb3f393e7851d3c006afad21702f257d05b8b6ec"};
const input={"path":"continuation/main_f32_current86_batchnorm_cfg_v1/review-input.json","blob_sha":"6ae4b37d5d9ac59729336e1afd1277c638fa1b2a","bytes":54118,"sha256":"5825dcf69c311cf74ccda568b45b86f1b346bc138e1de989330ea9e469b5952a"};
const sealed={"path":"continuation/main_f32_current86_batchnorm_cfg_v1/complete-hosted-review.json","blob_sha":"3db9f4a08540d33adf06d9e1caf8e5ded86735aa","bytes":357360,"sha256":"6c3a671f3747942338064ddb70d0b2f0bf4a847243fd03a01c3f8ab8debbd4f4"};
async function read(p){const raw=await IO.read(p),id=H.identity(raw);for(const k of["blob_sha","bytes","sha256"])if(id[k]!==p[k])throw Error("whole entry identity "+p.path+" "+k);return raw;}
const review=Function((await read(reviewer))+";return reviewBatchNormSource")();
const value=await review(IO,H,input),raw=JSON.stringify(value,null,2)+"\n";
if(raw!==await read(sealed))throw Error("complete sealed BatchNorm source review differs");
return value;
};
