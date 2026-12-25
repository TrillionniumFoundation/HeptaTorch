return async function(IO,H){
"use strict";
const G={"path":"continuation/main64_bn_nll_gather_affine_source_cold_v1/workflow-binding-v1/derive_workflow.js","blob_sha":"6329f667a24abae6485d017bcee798026f2a5e65","bytes":20777,"sha256":"09d3cc9233da90d3ca81c7c1a6a972b7d19f5bce4c9ac72934bd7b862b97c471"};
const I={"path":"continuation/main64_bn_nll_gather_affine_source_cold_v1/workflow-binding-v1/input.json","blob_sha":"acbe1c509f659e4b817c304b1dd8031f9179b742","bytes":1509,"sha256":"36bfa22e62f128f440c70847f05b0b7eaba4f227f4c9bd702441c05fa1efd3a0"};
const W={"path":".github/workflows/hia-main4396-observing-source-two-cold.yml","blob_sha":"8766c171489b10212672a6627bf01eb6f6bc3cf1","bytes":256611,"sha256":"a374989fe16906a48a8a761f192ab621af96751cfd6b63d548958ddbf929cf94"};
const D={"path":"continuation/main64_bn_nll_gather_affine_source_cold_v1/workflow-binding-v1/complete-workflow-derivation.json","blob_sha":"d241c2999f2b2d2b06f18be7090b955bc71d6e3b","bytes":597504,"sha256":"fff70f15f77cd77b5ea9f73fc24de2c15785164ce960cde97ae87210b0483650"};
const F={"path":"continuation/main64_bn_nll_gather_affine_source_cold_v1/workflow-binding-v1/findings.json","blob_sha":"13812afed6bb362c2b55cc64bdd655d31f86cc80","bytes":8876,"sha256":"9549eb02aa437ea276a740298612bf9025d6d72e3b2f69e71c45852d66f08afb"};
async function read(p){const raw=await IO.read(p),v=H.identity(raw);if(v.blob_sha!==p.blob_sha||v.bytes!==p.bytes||v.sha256!==p.sha256)throw Error("whole workflow review identity "+p.path);return raw;}
const input=JSON.parse(await read(I)),code=await read(G);
if(JSON.stringify(input.program)!==JSON.stringify(G)||input.activation_authorized!==false)throw Error("fixed SOURCE-only workflow binding input");
const result=await Function("return "+code)()(IO,H,input.tail_READY);
if(result.workflow.raw!==await read(W))throw Error("complete new workflow differs from sealed candidate");
if(JSON.stringify(result.derivation,null,2)+"\n"!==await read(D))throw Error("complete workflow derivation differs from sealed original");
if(JSON.stringify(result.finding,null,2)+"\n"!==await read(F))throw Error("complete finite workflow finding differs");
return result.finding;
};
