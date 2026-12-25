return async function runMain4396ColdWorkflowReview(IO,H) {
"use strict";
const review={"path":"continuation/main_f32_current86_conv_pair_v1/cold-workflow-v1/review-complete-workflow.js","blob_sha":"6d6033c522446e2ebae690f68e9de3626cd8e9b9","bytes":41943,"sha256":"914388074539221e4abd43ed00790d17de8460cbef3ecf2413108125e832c189"},finding={"path":"continuation/main_f32_current86_conv_pair_v1/cold-workflow-v1/complete-hosted-review.json","blob_sha":"935f3718ad335f9c7ca43739563833c390ce4d65","bytes":1027724,"sha256":"22928cf3fd40196a1aab9c41a8307621de84c24c4e9880a895937dfa37623949"};
const triple=p=>({blob_sha:p.blob_sha,bytes:p.bytes,sha256:p.sha256});
async function whole(p){const got=await IO.read(p),raw=typeof got==="string"?got:got.raw;if(typeof raw!=="string")throw Error("whole UTF8 required: "+p.path);const actual=H.identity(raw),expected=triple(p);if(Object.keys(expected).some(k=>actual[k]!==expected[k]))throw Error("whole identity refused: "+p.path);return raw;}
const program=await whole(review),expected=await whole(finding);
const value=await Function("return "+program)()(IO,H),serialized=JSON.stringify(value,null,2)+"\n";
if(serialized!==expected)throw Error("entire deterministic4396 finding differs");
const actual=H.identity(serialized),wanted=triple(finding);if(Object.keys(wanted).some(k=>actual[k]!==wanted[k]))throw Error("entire finding identity differs");
return value;
}
