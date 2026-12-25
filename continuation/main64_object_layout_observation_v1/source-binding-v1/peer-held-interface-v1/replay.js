return async function(IO,H){
"use strict";
const review={"path":"continuation/main64_object_layout_observation_v1/source-binding-v1/peer-held-interface-v1/review.js","blob_sha":"7be0f156b199902fe23ea9a59126a0245a32db9e","bytes":19531,"sha256":"3a741a70b465ecd201a5973336906ace44c3dbd15390cc22114a5f128b3c0234"},finding={"path":"continuation/main64_object_layout_observation_v1/source-binding-v1/peer-held-interface-v1/findings.json","blob_sha":"d97dbfab825d5dfbde897233a00db6c6d5b92eff","bytes":8712,"sha256":"916e20d10d8dd4cc9f6097a0eb1d9a64967387b1a1773d30e3a38ef8bc2f74af"};
function verify(raw,p){const q=H.identity(raw);for(const k of ["blob_sha","bytes","sha256"])if(q[k]!==p[k])throw Error("ELF materializer peer identity "+k);return raw;}
const raw=verify(await IO.read(review),review),sealed=verify(await IO.read(finding),finding);
const result=await Function(raw)()(IO,H);
if(JSON.stringify(result,null,2)+"\n"!==sealed)throw Error("ELF materializer whole sealed replay mismatch");
return result;
};
