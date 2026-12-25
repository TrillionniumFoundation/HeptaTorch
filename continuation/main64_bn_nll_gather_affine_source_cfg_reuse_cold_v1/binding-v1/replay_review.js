return async function replay(IO,H){
  "use strict";
  const PROGRAM={"path":"continuation/main64_bn_nll_gather_affine_source_cfg_reuse_cold_v1/binding-v1/review_cascade.js","blob_sha":"c26e734650cdec8725d9e319a781b828ac82d70e","bytes":15128,"sha256":"d41fee457badb93faaa91baafeb54b48912395e8ee9cb5c741d22dc33de11e89"};
  const INPUT={"path":"continuation/main64_bn_nll_gather_affine_source_cfg_reuse_cold_v1/binding-v1/review-input.json","blob_sha":"62f317189f35e2c69a980c5f93a2fa44c45aafb9","bytes":28513,"sha256":"bfae4f90281f4153968b878ec113c69a064d18fa0493442d52f35cb6ad144de9"};
  const FINDING={"path":"continuation/main64_bn_nll_gather_affine_source_cfg_reuse_cold_v1/binding-v1/complete-small-findings.json","blob_sha":"309af1b8527aebd93feaf9d966664f253c7d05fa","bytes":35203,"sha256":"250afa3dc63f33fda5eb8938b9caba6cfcdfe12031b63b7a435ba9b0ca4b8b5f"};
  const verify=(raw,pin)=>{const got=H.identity(raw);if(got.blob_sha!==pin.blob_sha||got.bytes!==pin.bytes||got.sha256!==pin.sha256)throw Error("complete new finite review identity");};
  const raw=await IO.read(PROGRAM);verify(raw,PROGRAM);
  const result=await Function("return ("+raw+"\n)")()(IO,H,INPUT);
  const encoded=JSON.stringify(result,null,2)+"\n";
  const sealed=await IO.read(FINDING);verify(sealed,FINDING);
  if(encoded!==sealed)throw Error("new finite review differs from complete sealed finding");
  return result;
};
