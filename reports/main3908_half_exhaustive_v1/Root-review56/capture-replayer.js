async function replayCompleteHalfCurrentF64(input,readSHA,capture){
"use strict";
if(!input||input.schema!=="heptatorch.complete-half.fresh-replay-input.v1"||typeof readSHA!=="function")throw Error("fixed SOURCE replay input and reader");
const got=new Map(),readRows=[];
async function raw(pin){
 if(!pin||!/^[a-f0-9]{40}$/.test(pin.blob_sha))throw Error("whole immutable Git pin");
 if(got.has(pin.blob_sha))return got.get(pin.blob_sha);
 const value=await readSHA(pin),text=typeof value==="string"?value:value&&value.raw;
 if(typeof text!=="string")throw Error("complete raw SOURCE text callback");
 got.set(pin.blob_sha,text);readRows.push(pin);return text;
}
const uRaw=await raw(input.identity_factory),gRaw=await raw(input.git_factory);
const U=new Function(uRaw)(),G=new Function(gRaw+";return gitBlobSha;")();
function bound(body,pin){
 const id=U.identity(body);
 if(id.bytes!==pin.bytes||id.sha256!==pin.sha256||G(body,U)!==pin.blob_sha)throw Error("complete SOURCE replay pin "+pin.path);
 return body;
}
bound(uRaw,input.identity_factory);bound(gRaw,input.git_factory);
const program=bound(await raw(input.reviewer),input.reviewer);
const fixed=JSON.parse(bound(await raw(input.fixed_input),input.fixed_input));
const rows=[];
for(const pin of fixed.files)rows.push({pin,raw:bound(await raw(pin),pin)});
const run=new Function(program+";return reviewCompleteHalfCurrentF64Source;")();
const result=run(fixed,rows,U,G),completeRaw=JSON.stringify(result,null,2)+"\n";
if(typeof capture!=="function")throw Error("Root full generated SOURCE result capture required");
await capture("complete_generated_SOURCE_result_before_expected_read_and_equality",completeRaw);
const expected=bound(await raw(input.expected_result),input.expected_result);
if(completeRaw!==expected)throw Error("whole deterministic SOURCE replay result differs");
return {schema:"heptatorch.complete-half.fresh-source-replay.v1",status:"PASS_COMPLETE_SOURCE_REPLAY",
 complete_result:result,complete_result_raw:completeRaw,identity:U.identity(completeRaw),
 source_read_rows:readRows,unique_whole_blobs:got.size,logical_source_roles:rows.length,
 CPython_executed:false,native_executed:false,Torch_executed:false,original_AD597_qualified:false};
}
