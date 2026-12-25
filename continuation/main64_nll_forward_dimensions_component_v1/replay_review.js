return async function replayNllTwoUnitComponent(IO,H){
 "use strict";
 const reviewer={"path":"continuation/main64_nll_forward_dimensions_component_v1/review_component.js","blob_sha":"50af9c971142cd9dd0a1f61fb327c62f918ce660","bytes":9670,"sha256":"cbee71177a76d33f7882171765770e6b7a2b28d27ef338bc27dd1a22c39f8c3b"},input={"path":"continuation/main64_nll_forward_dimensions_component_v1/input.json","blob_sha":"cf5f873c2f22a01e3f79d8079e7e7a5dcc8fa0d2","bytes":57208,"sha256":"a11c9138f5dd6536b178c9a24b8a63100b7be1d7e41176117c0badc9fb6e6a1e"},derivation={"path":"continuation/main64_nll_forward_dimensions_component_v1/complete-two-unit-derivation.json","blob_sha":"3f2ad34613e989bce4eb168658b4ba5f5f86e526","bytes":199667,"sha256":"15840e67c0da533f62408296a314d2d1616aadfc7cf7886755e3426dc6b01c4b"},sealed={"path":"continuation/main64_nll_forward_dimensions_component_v1/component-review-findings.json","blob_sha":"3e068516a082211768d6e1dc51bcadfb6bc2748a","bytes":115963,"sha256":"c7fd71faf08d95792de621d7a570ccbed07fae5c72713197486aa471d6fc5206"};
 async function read(pin){const raw=await IO.read(pin);const got=H.identity(raw);for(const k of ["blob_sha","bytes","sha256"])if(got[k]!==pin[k])throw Error("NLL replay identity "+pin.path);return raw;}
 const code=await read(reviewer);
 const run=Function(code+";return reviewNllTwoUnitComponent;")();
 const finding=await run(IO,H,input,derivation);
 const expected=await read(sealed);
 if(JSON.stringify(finding,null,2)+"\n"!==expected)throw Error("NLL complete sealed finding differs");
 return finding;
};
