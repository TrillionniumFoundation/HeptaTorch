return async function replayCompletePureShrinkSource(IO,H) {
 const REVIEW={"path":"continuation/main_f32_current86_pure_shrink_v1/review_source.js","blob_sha":"0e66dac33bc7c21112187b932867ff3dc520ddbb","bytes":38622,"sha256":"0327646091847028d391e13a1978c93e01c25e6fcbeec2d17bbe0dc2bb0000d1"};
 const PACK={"input":{"path":"continuation/main_f32_current86_pure_shrink_v1/input.json","blob_sha":"bc85bd451e699190d423ef1395f67794583f6adb","bytes":233940,"sha256":"43a258c922b2474cae35eb317d38b7cf3e49977aff8704eb6984729938c2680d"},"foundation":{"blob_sha":"89b4c0281376a77a4e8b98659b19db34934304fe","bytes":34127,"path":"continuation/main_f32_current86_pool_rank4_v1/review_source.js","sha256":"4c539251f3aff11a06e3d015cfa78d268d16473e8b37e1c756b0cf83a9253ec2"},"expected_runtime":{"files":710,"python_files":90,"full_file_bytes":87646311}};
 const FINDING={"path":"continuation/main_f32_current86_pure_shrink_v1/findings.json","blob_sha":"7fb0f2b4d7a36726e5299f649d0ba76ec664159a","bytes":349476,"sha256":"771ed6f4a27fc109ffe0251e52bc98966f33c719bfd08d689488821f78df3b5e"};
 function requireIdentity(raw,p){const a=H.identity(raw);if(a.blob_sha!==p.blob_sha||a.bytes!==p.bytes||a.sha256!==p.sha256)throw Error("complete immutable replay input identity");}
 const source=await IO.read(REVIEW);requireIdentity(source,REVIEW);
 const result=await Function(source)()(IO,H,PACK);
 const expected=await IO.read(FINDING);requireIdentity(expected,FINDING);
 if(JSON.stringify(result,null,2)+"\n"!==expected)throw Error("complete independent pure and Shrink SOURCE finding differs");
 return result;
}
