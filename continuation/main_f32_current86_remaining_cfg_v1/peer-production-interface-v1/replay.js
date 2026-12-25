return async function replayRemaining9Interface(IO,H) {
 const reviewer={"path":"continuation/main_f32_current86_remaining_cfg_v1/peer-production-interface-v1/review.js","blob_sha":"0c5ceac206fab0188e2c6f9208966ff8179fecc9","bytes":26222,"sha256":"cb51263b1019639312ee4937eae9af26ca0a999496ef418b2d25fc60bb71b837"};
 const finding={"path":"continuation/main_f32_current86_remaining_cfg_v1/peer-production-interface-v1/findings.json","blob_sha":"1c2a775261aa158a2019ed6df7ccabaf4829b294","bytes":26817,"sha256":"e0b3eb0991a07e607d37b3c0a2f69667adeba8ddd1d8bcb71ad717ab63332229"};
 function wholeIdentity(raw,p){const got=H.identity(raw);for(const key of ["blob_sha","bytes","sha256"])if(got[key]!==p[key])throw new Error("Complete interface peer identity: "+p.path);}
 const code=await IO.read(reviewer);wholeIdentity(code,reviewer);
 const result=await Function(code)()(IO,H);
 const sealed=await IO.read(finding);wholeIdentity(sealed,finding);
 if(JSON.stringify(result,null,2)+"\n"!==sealed)throw new Error("Remaining9 peer differs from sealed result");
 return result;
};
