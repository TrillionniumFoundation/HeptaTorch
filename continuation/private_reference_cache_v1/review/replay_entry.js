"use strict";
async function replayPrivateCache(IO,H){
 const inputPin={"path":"continuation/private_reference_cache_v1/review/input.json","blob_sha":"579269d56a9123c48526b7d2e90c57c0976c15d8","bytes":63453,"sha256":"e93e22e54138886b73b99469bfa5637cb168954c920ef7f3e274750e775adc2b"};
 const findingPin={"path":"continuation/private_reference_cache_v1/review/finding.json","blob_sha":"30ad9a8ee6fe811b7a8f3802bf5209a8c3d8580f","bytes":534367,"sha256":"04ed132f2e962d6f7ccadae402d4fbe3d80c4fa8a57c44ca34f8a544aec2a59a"};
 const inputRaw=await IO.read(inputPin),I=JSON.parse(inputRaw);
 const reviewer=await IO.read(I.reviewer),F={};
 for(let start=0;start<I.whole_inputs.length;start+=6){
  const chunk=I.whole_inputs.slice(start,start+6);
  const results=await Promise.allSettled(chunk.map(async pin=>({pin,raw:await IO.read(pin)})));
  for(const result of results){if(result.status!=="fulfilled")throw result.reason;F[result.value.pin.blob_sha]=result.value.raw;}
 }
 for(const logical of I.logical_inputs){
  const raw=logical.parts.map(p=>{if(typeof F[p.blob_sha]!=="string")throw Error("missing complete original part");return F[p.blob_sha];}).join("");
  const expected={blob_sha:logical.logical_original.blob_sha,bytes:logical.logical_original.bytes,sha256:logical.logical_original.sha256};
  if(JSON.stringify(H.identity(raw))!==JSON.stringify(expected))throw Error("whole logical original identity mismatch");
  F[logical.logical_original.blob_sha]=raw;
 }
 const review=Function(reviewer+";return reviewPrivateCache")();
 const value=review(I,F,H.identity),raw=JSON.stringify(value,null,2)+"\n";
 const original=await IO.read(findingPin);
 if(raw!==original)throw Error("complete hosted review finding differs");
 return {status:"PASS_COMPLETE_SEALED_HOSTED_REPLAY_ONLY",input:inputPin,reviewer:I.reviewer,finding:findingPin,
  complete_finding_identity:H.identity(raw),whole_finding_byte_equal:true,check_count:value.check_count,
  whole_unique_inputs:value.whole_unique_inputs,whole_unique_input_bytes:value.whole_unique_input_bytes,
  source_routes:value.complete_routes.length,literal_groups:value.literal_groups,
  literal_occurrences:value.literal_occurrences,JSON_operations:value.JSON_operations,
  actual_CPython:false,actual_Torch:false,actual_HIA:false,native_numeric_qualification:false};
}
