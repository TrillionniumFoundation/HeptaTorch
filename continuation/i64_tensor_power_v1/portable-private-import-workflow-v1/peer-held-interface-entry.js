return async function(IO,H){
"use strict";
const program={"path":"continuation/i64_tensor_power_v1/portable-private-import-workflow-v1/peer-held-interface-review.js","blob_sha":"1d537923405dd6123d4b6f0b9a49b7acf6942ecf","bytes":62387,"sha256":"fde2a6fad4aaebfd55cd2397c6aa98dfde5b0a98bed888d07014fe7de51d1ad0"};
const finding={"path":"continuation/i64_tensor_power_v1/portable-private-import-workflow-v1/peer-held-interface-review.json","blob_sha":"7b56a78a575fa624d152b26a7e50b679915dd382","bytes":54266,"sha256":"a3ca95eee50ae9da3ef05d0e1c941dd80284fae49fb4544ddc9c67eee8a439b7"};
const body=await IO.read(program);
const actual=H.identity(body);
for(const key of ['blob_sha','bytes','sha256'])if(actual[key]!==program[key])throw new Error('whole fixed peer program identity');
const expected=await IO.read(finding);
const identity=H.identity(expected);
for(const key of ['blob_sha','bytes','sha256'])if(identity[key]!==finding[key])throw new Error('whole sealed peer finding identity');
const replay=await Function(body)()(IO,H);
if(typeof replay!=='string'||replay!==expected)throw new Error('complete limited peer replay differs from sealed finding');
return replay;
};
