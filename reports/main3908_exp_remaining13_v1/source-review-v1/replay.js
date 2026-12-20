async function replayRemaining13Source(packet,readRaw) {
 "use strict";
 if(packet.schema!=="heptatorch.remaining13.exact-source-replay-packet.v1"||typeof readRaw!=="function")throw Error("exact SOURCE replay packet and complete readonly source reader required");
 const seen=new Map(),rows=[];
 async function initial(pin){if(!pin||!/^[0-9a-f]{40}$/.test(pin.blob_sha))throw Error("exact Git pin");const raw=await readRaw(pin);if(typeof raw!=="string")throw Error("whole source text required");return raw;}
 const Uraw=await initial(packet.identity_factory),Graw=await initial(packet.git_factory);
 if(packet.identity_factory.blob_sha!=="b941e0e007540b1c2e7e4badf2867f0d30449de3"||packet.git_factory.blob_sha!=="04e6b32ecc7c80b05a4ca8f35e0f7893e4cbcdf4")throw Error("fixed reviewed complete identity helpers");
 const U=new Function(Uraw)(),G=new Function(Graw+";return gitBlobSha;")();
 function verify(raw,pin){const id=U.identity(raw);if(id.bytes!==pin.bytes||id.sha256!==pin.sha256||G(raw,U)!==pin.blob_sha)throw Error("whole fixed SOURCE identity: "+(pin.path||pin.blob_sha));}
 verify(Uraw,packet.identity_factory);verify(Graw,packet.git_factory);
 for(const [pin,raw] of [[packet.identity_factory,Uraw],[packet.git_factory,Graw]]){seen.set(pin.blob_sha,raw);rows.push({...pin});}
 async function get(pin){
  if(seen.has(pin.blob_sha)){const raw=seen.get(pin.blob_sha);verify(raw,pin);return raw;}
  const raw=await initial(pin);verify(raw,pin);seen.set(pin.blob_sha,raw);rows.push({...pin});return raw;
 }
 const inputRaw=await get(packet.input),input=JSON.parse(inputRaw),reviewRaw=await get(packet.reviewer);
 if(input.reviewer.blob_sha!==packet.reviewer.blob_sha||input.reviewer.sha256!==packet.reviewer.sha256)throw Error("exact reviewer/fixed input join");
 const candidates=[...input.production,...input.originals,...Object.values(input.auxiliary),...input.storage_parts];
 const allowed=new Map(candidates.map(p=>[p.blob_sha,p]));
 for(const p of candidates)await get(p);
 const reader=pin=>{if(!allowed.has(pin.blob_sha))throw Error("unlisted SOURCE read");const raw=seen.get(pin.blob_sha);verify(raw,pin);return raw;};
 const run=new Function(reviewRaw+";return reviewRemaining13Source;")();
 const result=run(input,reader,U,G),raw=JSON.stringify(result,null,2)+"\n";
 verify(raw,packet.expected_result);
 if(await get(packet.expected_result)!==raw)throw Error("complete fresh result differs from complete frozen author output");
 return {schema:"heptatorch.remaining13.complete-fresh-source-replay.v1",
  status:"PASS_COMPLETE_SOURCE_REPLAY_ONLY",complete_review_result:result,
  complete_result_identity:packet.expected_result,whole_result_byte_equal:true,
  complete_unique_read_rows:rows,complete_unique_reads:rows.length,
  complete_read_bytes:rows.reduce((n,p)=>n+p.bytes,0),
  Python_executed:false,native_executed:false,Torch_executed:false,
  original_log_API_calls:0,actual_payload_reads:0,refs_written:false,
  original_full_suite_obligations_remain_unqualified:true};
}
