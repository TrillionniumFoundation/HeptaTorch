return async function(IO,H){
"use strict";
const REVIEW={"path":"continuation/main64_bn_nll_gather_affine_source_cold_v1/binding-v1/peer-source33-interface-v1/review.js","blob_sha":"5d9a15a56beaa6f6e2480dbb93af48bea1d98698","bytes":38775,"sha256":"2341b3b1afb399f98dcad3a4b6939c718ef586dd0b84e4742d571af3c011b640"};
const INPUT={"path":"continuation/main64_bn_nll_gather_affine_source_cold_v1/binding-v1/review-input.json","blob_sha":"dbc9119f6dd04168810eac0a2c10b65a562eb771","bytes":12491,"sha256":"a533d0a12b632dc9268cd8636b06ccd229a0b651b6a0b36510fea8a536e91034"};
const READY={"path":"continuation/main64_bn_nll_gather_affine_source_cold_v1/binding-v1/READY-bound-source.json","blob_sha":"43f5e8ab7046652b99650cf05aa87e494d8ea0f9","bytes":44828,"sha256":"50fc8ff838d61386cee6d74ae75a9167027bc2b95bf18373ea138fca45188ac4"};
const FINDING={"path":"continuation/main64_bn_nll_gather_affine_source_cold_v1/binding-v1/peer-source33-interface-v1/findings.json","blob_sha":"bc8ae317277cde10ba3960483a419b13a41f7804","bytes":91871,"sha256":"8ddb0673fc105c06248c810b45293a22515d0d02e558fccf9e95d7099106a112"};
function exact(raw,p){const i=H.identity(raw);if(i.blob_sha!==p.blob_sha||i.bytes!==p.bytes||i.sha256!==p.sha256)throw Error("complete peer identity mismatch "+p.path);return raw;}
const code=exact(await IO.read(REVIEW),REVIEW);
const result=await Function("return "+code)()(IO,H,INPUT,READY);
const sealed=exact(await IO.read(FINDING),FINDING);
if(JSON.stringify(result,null,2)+"\n"!==sealed)throw Error("independent finite peer differs from complete sealed finding");
return result;
};
