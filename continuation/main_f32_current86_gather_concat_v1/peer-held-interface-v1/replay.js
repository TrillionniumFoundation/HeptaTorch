return async function(IO,H){
"use strict";
const review={"path":"continuation/main_f32_current86_gather_concat_v1/peer-held-interface-v1/review.js","blob_sha":"437e35ddd902794160fff980518e4ccd3e51de22","bytes":27732,"sha256":"df0fd14c31c1c6a7ad6a2821b93f4f05c65da8618af809305800f9b50d8853f7"},finding={"path":"continuation/main_f32_current86_gather_concat_v1/peer-held-interface-v1/findings.json","blob_sha":"fa0c8a183f6becc83c1d8c9612a65f8bf917205e","bytes":22800,"sha256":"a3618e970f60144e47fe25dc20de5b7c6b2df45b4137ae20ed2af287e7f024a3"};
function check(raw,p){const q=H.identity(raw);for(const k of ["blob_sha","bytes","sha256"])if(q[k]!==p[k])throw Error("Gather peer whole identity "+k);return raw;}
const source=check(await IO.read(review),review);
const expected=check(await IO.read(finding),finding);
const result=await Function(source)()(IO,H);
if(JSON.stringify(result,null,2)+"\n"!==expected)throw Error("Gather peer complete sealed replay mismatch");
return result;
};
