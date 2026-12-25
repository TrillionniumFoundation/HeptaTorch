return async function(IO,H){
"use strict";
const review={"path":"continuation/main_f32_current86_conv_pair_v1/cold-workflow-v1/whole-file-gzip-emission-v1/peer-held-interface-v1/review.js","blob_sha":"a4413f931ee0b2bff08eefb9750de350b95ef1df","bytes":15682,"sha256":"3dd5a217a1f430b8f9ced45a1e392a6c42ece6142b6b9fb9feb7857223bc873c"},finding={"path":"continuation/main_f32_current86_conv_pair_v1/cold-workflow-v1/whole-file-gzip-emission-v1/peer-held-interface-v1/findings.json","blob_sha":"37594d8513c56decd330c7a4db3ee9d554d5deca","bytes":10113,"sha256":"7ea9869ea24c9b9c7bb4795fb7513b9d8dfbf45c0f13c9034b666ddbb5d75545"};
function verify(raw,p){const q=H.identity(raw);for(const k of ["blob_sha","bytes","sha256"])if(q[k]!==p[k])throw Error("4396 emitter peer identity "+k);return raw;}
const code=verify(await IO.read(review),review),expected=verify(await IO.read(finding),finding);
const result=await Function(code)()(IO,H);
if(JSON.stringify(result,null,2)+"\n"!==expected)throw Error("4396 emitter sealed peer mismatch");
return result;
};
