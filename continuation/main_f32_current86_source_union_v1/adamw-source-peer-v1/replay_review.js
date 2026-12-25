const REVIEWER={"path":"continuation/main_f32_current86_source_union_v1/adamw-source-peer-v1/review_source.js","blob_sha":"fa1416c3d3c36b35877d7db6da68c0fccb1d0a44","bytes":49356,"sha256":"b1625916a0670d691d3905586843f6c9f241032083afb0fb84c57fb2b40f008f"};
const FINDING={"path":"continuation/main_f32_current86_source_union_v1/adamw-source-peer-v1/findings.json","blob_sha":"08655073b9042d89ca7ce97e7ac8764db58f034a","bytes":83687,"sha256":"7d887ac3a8b8ac8f01ae0874a82082d6ef2c0bc86802b5541ec9e24889ad04fa"};
return async function(IO,H){
 const identity=p=>({blob_sha:p.blob_sha,bytes:p.bytes,sha256:p.sha256});
 const r=await IO.read(REVIEWER); if(JSON.stringify(H.identity(r))!==JSON.stringify(identity(REVIEWER)))throw Error('whole reviewer identity');
 const result=await Function(r)()(IO,H);
 const expected=await IO.read(FINDING); if(JSON.stringify(H.identity(expected))!==JSON.stringify(identity(FINDING)))throw Error('whole finding identity');
 if(JSON.stringify(result,null,2)+'\n'!==expected)throw Error('complete finding differs from sealed bytes');
 return result;
};
