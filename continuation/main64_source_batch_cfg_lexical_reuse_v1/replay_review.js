return async function(IO,H){
 const reviewer={"path":"continuation/main64_source_batch_cfg_lexical_reuse_v1/review_source.js","blob_sha":"221f23ac88ff5e477a8fc6570204a93836d586f1","bytes":17458,"sha256":"fba6cbaf7f37b7a614fca882bf15d4ef6b91a471831386ed226d3f31ef9b59ab"};
 const expected={"path":"continuation/main64_source_batch_cfg_lexical_reuse_v1/source-review.json","blob_sha":"d0b79ffa6db01e073d4fc9a0fd2e338dd2dd5fc1","bytes":13234,"sha256":"0aa39e40aa3834f74a503eed21e134e697e6495e9a884a440b512fc2af8ef3bb"};
 const raw=await IO.read(reviewer);
 const actualPin=H.identity(raw);
 for(const key of ['blob_sha','bytes','sha256'])if(actualPin[key]!==reviewer[key])throw Error('whole reviewer '+key);
 const result=await Function('return ('+raw+'\n)')()(IO,H);
 const finding=await IO.read(expected);
 const observed=H.identity(finding);
 for(const key of ['blob_sha','bytes','sha256'])if(observed[key]!==expected[key])throw Error('whole expected finding '+key);
 if(JSON.stringify(result,null,2)+'\n'!==finding)throw Error('complete finite finding mismatch');
 return result;
}
