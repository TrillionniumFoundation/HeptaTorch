async function replayAutograd3908CorePeer(input, readBlobRawString) {
 "use strict";
 if(typeof readBlobRawString!=="function")throw Error("complete immutable blob reader required");
 const U=new Function(input.complete_identity_source)(),rows=[],cache=new Map();
 function check(raw,pin,label){if(typeof raw!=="string")throw Error(label+" complete UTF8 string");const d=U.identity(raw);if(d.bytes!==pin.bytes||d.sha256!==pin.sha256)throw Error(label+" whole identity");}
 check(input.complete_identity_source,input.complete_identity_pin,"identity source");
 async function read(pin,label){
  if(cache.has(pin.blob_sha)){const raw=cache.get(pin.blob_sha);check(raw,pin,label);return raw;}
  const raw=await readBlobRawString(pin.blob_sha);check(raw,pin,label);cache.set(pin.blob_sha,raw);
  rows.push({label,blob_sha:pin.blob_sha,bytes:pin.bytes,sha256:pin.sha256});return raw;
 }
 const ready=JSON.parse(await read(input.complete_core_ready,"complete frozen core Ready"));
 if(ready.core_files.length!==15||input.complete_source_pins.length!==20||input.source_only!==true||input.read_41_whole_modules!==false||input.run_native_or_Python!==false)throw Error("fixed finite source scope");
 const complete_files=Object.create(null),seen=new Set();
 for(const pin of input.complete_source_pins){
  const key=pin.key||pin.path;if(typeof key!=="string"||seen.has(key))throw Error("unique input role");
  seen.add(key);complete_files[key]=await read(pin,key);
 }
 for(const row of ready.core_files){
  const pin=input.complete_source_pins.find(x=>(x.key||x.path)===row.path);
  if(!pin||pin.blob_sha!==row.blob_sha||pin.bytes!==row.bytes||pin.sha256!==row.sha256)throw Error("all exact 15 core source pins");
 }
 const code=await read(input.complete_program,"complete finite peer");
 const expected=await read(input.complete_expected_result,"complete original peer result");
 const review=new Function(code+"\nreturn reviewAutograd3908CoreInterfaces;")();
 const value=review({ready,complete_files,complete_source_pins:input.complete_source_pins},U);
 const raw=JSON.stringify(value,null,2)+"\n";
 check(raw,input.complete_expected_result,"complete replay result");
 if(raw!==expected||value.status!=="PASS_FINITE_SOURCE_INTERFACES_ONLY"||value.checks!==7929)throw Error("complete finite peer output differs");
 return {schema:"heptatorch.autograd3908-core.finite-source-peer-replay.v1",status:"PASS_COMPLETE_FINITE_SOURCE_PEER_REPLAY_ONLY",complete_result:value,complete_result_raw:raw,complete_result_identity:U.identity(raw),complete_input_reads:rows,unique_blobs:rows.length,complete_read_bytes:rows.reduce((n,x)=>n+x.bytes,0),Python_executed:false,native_executed:false,whole_modules_reparsed:false,actual_application_qualification:false};
}
