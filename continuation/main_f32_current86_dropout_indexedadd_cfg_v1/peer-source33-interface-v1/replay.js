return async function replayDropoutSource33Interface(IO,H){
 const reviewer={"path":"continuation/main_f32_current86_dropout_indexedadd_cfg_v1/peer-source33-interface-v1/review.js","blob_sha":"92bb868264f628c207c22f9a77c0ec06873a0d85","bytes":32210,"sha256":"99a8e1ffc98057c8b64ba294b20f4ef9240bbf1df88e3d0587b76a4ca6130189"};
 const sealed={"path":"continuation/main_f32_current86_dropout_indexedadd_cfg_v1/peer-source33-interface-v1/findings.json","blob_sha":"46568dbdba2286b62068ac328e21caca0a74db0d","bytes":117082,"sha256":"36b97ee6fa46fdce7bca9a9f286c95f14c9f79cd5c84ada9666a7ce7717ad90c"};
 async function whole(pin){const v=await IO.read(pin);const raw=typeof v==="string"?v:v.raw;const actual=H.identity(raw);if(!["blob_sha","bytes","sha256"].every(k=>actual[k]===pin[k]))throw Error("complete peer object identity");return raw;}
 const source=await whole(reviewer);
 const expected=await whole(sealed);
 const finding=await Function(source)()(IO,H);
 if(JSON.stringify(finding,null,2)+"\n"!==expected)throw Error("entire finite peer finding differs");
 return finding;
};
