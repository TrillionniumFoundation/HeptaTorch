async function replayMain3908AutomaticActivation(input,readRaw){
 if(input.schema!=="heptatorch.main3908.automatic-activation.replay-input.v1")throw Error("exact replay input");
 const uRaw=await readRaw(input.identity),gRaw=await readRaw(input.git);
 if(typeof uRaw!=="string"||typeof gRaw!=="string")throw Error("complete bootstrap sources");
 const U=new Function(uRaw)(),G=new Function(gRaw+";return gitBlobSha;")();
 const check=(raw,pin)=>{const got=U.identity(raw);if(got.bytes!==pin.bytes||got.sha256!==pin.sha256||G(raw,U)!==pin.blob_sha)throw Error("complete immutable replay identity "+pin.blob_sha);return raw;};
 check(uRaw,input.identity);check(gRaw,input.git);
 let reads=2;
 async function bound(pin){const raw=await readRaw(pin);reads++;if(typeof raw!=="string")throw Error("complete raw SOURCE text");return check(raw,pin);}
 const fixed=JSON.parse(await bound(input.fixed_input)),reviewCode=await bound(input.reviewer);
 const review=new Function(reviewCode+";return reviewMain3908AutomaticActivation;")();
 const result=await review(fixed,bound,U,G),raw=JSON.stringify(result,null,2)+"\n";
 const storage=JSON.parse(await bound(input.expected_result_storage));
 if(storage.schema!=="heptatorch.main3908.activation.complete-source-parts.v1"||storage.aggregate_blob_created!==false)throw Error("exact result storage");
 let bytes=0,chars=0;const parts=[];
 for(const p of storage.parts){
  if(p.index!==parts.length||p.byte_offset!==bytes||p.character_offset!==chars||p.storage.bytes>900000)throw Error("exact complete result range");
  const s=await bound(p.storage);parts.push(s);bytes+=U.identity(s).bytes;chars+=s.length;
 }
 const expected=parts.join("");check(expected,storage.whole);
 if(JSON.stringify(storage.whole)!==JSON.stringify(input.expected_result)||raw!==expected)throw Error("entire independent SOURCE replay differs");
 return{schema:"heptatorch.main3908.automatic-activation.fresh-replay.v1",status:"PASS_COMPLETE_SOURCE_REPLAY_BYTE_EXACT",
 complete_result_raw:raw,whole_result:storage.whole,checks:result.check_count,caller_read_operations:reads,
 source_read_operations_are_not_native_or_archive_execution:true,CPython_executed:false,native_executed:false,Torch_executed:false,refs_written:false};
}
