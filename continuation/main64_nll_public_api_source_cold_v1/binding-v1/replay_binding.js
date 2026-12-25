async function(IO,H){
 const RI = {"path":"continuation/main64_nll_public_api_source_cold_v1/binding-v1/review-input.json","blob_sha":"2171572a6c8c5230e534225bd979e5c0ed38b501","bytes":13146,"sha256":"9c722ca42ce0676def3ebb42d033070bde955b27068e6c20fa560a5c0005fbb0"};
 const PROGRAM = {"path":"continuation/main64_nll_public_api_source_cold_v1/binding-v1/review_binding.js","blob_sha":"d1d98032c170f312b3ae45ebaba5ba148c5db3d5","bytes":17162,"sha256":"e7c671ba2888e5b5335632c5bcb1e37a14e63b46a468cfffa0f53c19f4ee416f"};
 const identity=p=>({blob_sha:p.blob_sha,bytes:p.bytes,sha256:p.sha256});
 const same=(a,b)=>JSON.stringify(a)===JSON.stringify(b);
 const riRaw=await IO.read(RI);
 if(!same(H.identity(riRaw),identity(RI)))throw Error('complete fixed review input');
 const input=JSON.parse(riRaw);
 if(!same(input.reviewer,PROGRAM))throw Error('exact finite reviewer binding');
 const programRaw=await IO.read(PROGRAM);
 if(!same(H.identity(programRaw),identity(PROGRAM)))throw Error('complete fixed reviewer');
 return await Function('return ('+programRaw+'\n)')()(IO,H,input);
}
