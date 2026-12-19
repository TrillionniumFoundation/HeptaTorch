async function replayMain3777NativeController(fetchBlob,U) {
"use strict";
const expectedManifest={"blob":"9cdf874ebec05af868c6885484f2435b3a346e66","bytes":1731,"sha256":"6bda145d6992571e4693a789b0346a1d9b1976c6c485b97f1042ad5415ed886b"};
const same=(a,b)=>JSON.stringify(a)===JSON.stringify(b);
async function get(pin){
 const raw=await fetchBlob(pin.blob);
 if(typeof raw!=="string"||!same(U.identity(raw),{bytes:pin.bytes,sha256:pin.sha256}))throw Error("complete fixed replay input "+pin.blob);
 return raw;
}
const manifest=JSON.parse(await get(expectedManifest)),raw={};
for(const [key,pin]of Object.entries(manifest.inputs))raw[key]=await get(pin);
const recovery=JSON.parse(raw.original_builder_recovery);
const input={subject:JSON.parse(raw.subject),contract_input:JSON.parse(raw.contract_input),
 complete_edit_engine:raw.edit_engine,complete_original_cold:raw.original_cold,
 complete_original_builder_recovery:recovery,
 normalized_original_builder_recovery:U.identity(JSON.stringify(recovery))};
const program=await get(manifest.reviewer);
const result=new Function("return ("+program+");")()(input,U);
const actual=JSON.stringify(result,null,2)+"\n";
if(actual!==await get(manifest.expected))throw Error("complete finite review output differs");
return result;
}