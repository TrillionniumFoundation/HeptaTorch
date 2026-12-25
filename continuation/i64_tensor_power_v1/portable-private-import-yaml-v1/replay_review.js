"use strict";
return async function replayPrivateImportWorkflow(IO,H) {
  const fixed={"review":{"path":"continuation/i64_tensor_power_v1/portable-private-import-yaml-v1/review_workflow.js","blob_sha":"0d7b54b03f6303d2428a2a54f8bbfdf621bb2a3d","bytes":32368,"sha256":"836da30278691d42af9cd30524e73e1016c15654cbfd45e71626f949e668f14a"},"input":{"path":"continuation/i64_tensor_power_v1/portable-private-import-yaml-v1/review-input.json","blob_sha":"f8227e81d5c47432d0dba293cb7eac0f425564ed","bytes":8990,"sha256":"8e9ba749aa8bd34f5daddfa902885e4d41118cdd9a0d45e1ddf347f5d1fefe9c"},"sealed":{"path":"continuation/i64_tensor_power_v1/portable-private-import-yaml-v1/sealed-review.json","blob_sha":"998a71ce89e9455a2f4f74aa773b70b3de4df942","bytes":148779,"sha256":"15f85bc29c7342f610af4532be73a83485b1662d0d08012895ee63a0c924a4ad"}};
  const names=["review","input","sealed"];
  const responses=await Promise.allSettled(names.map(k=>IO.read(fixed[k])));
  const raw={};
  for(let i=0;i<names.length;i++){
    const name=names[i],r=responses[i],p=fixed[name];
    if(r.status!=="fulfilled")throw r.reason;
    const h=H.identity(r.value);
    if(!["blob_sha","bytes","sha256"].every(k=>h[k]===p[k]))throw new Error("complete entry dependency "+name);
    raw[name]=r.value;
  }
  const review=Function(raw.review)();
  const finding=await review(IO,H,JSON.parse(raw.input));
  const complete=JSON.stringify(finding,null,2)+"\n";
  if(complete!==raw.sealed)throw new Error("complete private-import YAML source finding differs");
  return finding;
};
