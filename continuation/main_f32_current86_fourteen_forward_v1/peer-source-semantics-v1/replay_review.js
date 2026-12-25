return async function replay(IO,H){
 const program={"path":"continuation/main_f32_current86_fourteen_forward_v1/peer-source-semantics-v1/review_source.js","blob_sha":"c2da1e342d7d747a59914c892c7bdf0b25482975","bytes":83022,"sha256":"f40c44b4a1a147720787679c0a386bd5539fd26964cd1151fe286b5087434695"};
 const finding={"path":"continuation/main_f32_current86_fourteen_forward_v1/peer-source-semantics-v1/findings.json","blob_sha":"2159f728fbb53d84b72e17ce18acebc56ba1211c","bytes":175982,"sha256":"2d6eebe100f36561ca5bec9553f55ec924279018ed2259cc8221bc22afb09d84"};
 const same=(a,b)=>JSON.stringify(a)===JSON.stringify(b);
 const id=p=>({blob_sha:p.blob_sha,bytes:p.bytes,sha256:p.sha256});
 const source=await IO.read(program);
 if(!same(H.identity(source),id(program)))throw Error("complete reviewer three identities");
 const sealed=await IO.read(finding);
 if(!same(H.identity(sealed),id(finding)))throw Error("complete finding three identities");
 const result=await Function(source)()(IO,H);
 if(JSON.stringify(result,null,2)+"\n"!==sealed)throw Error("independent full source replay differs from sealed finding");
 return result;
};
