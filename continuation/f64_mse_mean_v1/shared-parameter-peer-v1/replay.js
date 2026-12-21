async function replayMseSharedParameterFinite(packet,U,G,readWhole,capture){
 const reads=[];async function read(p){const raw=await readWhole(p),id={blob_sha:G(raw,U),...U.identity(raw)};if(id.blob_sha!==p.blob_sha||id.bytes!==p.bytes||id.sha256!==p.sha256)throw Error("shared peer replay: complete identity");reads.push({pin:p,identity:id});return raw;}
 const program=await read(packet.program),inputRaw=await read(packet.input),expected=await read(packet.expected);
 const fn=new Function(program+";return reviewMseSharedParameterFinite;")();
 const returned=await fn(JSON.parse(inputRaw),U,G,read);
 capture("complete-original-peer-return-before-comparison",returned);
 if(returned!==expected)throw Error("shared peer replay: complete returned bytes differ");
 const result=JSON.parse(returned);
 return JSON.stringify({schema:"heptatorch.f64-mse.shared-parameter-peer-fresh.v1",status:"PASS_COMPLETE_SOURCE_RETURN_BYTE_EQUAL",complete_read_callbacks:reads,returned:{blob_sha:G(returned,U),...U.identity(returned)},counts:result.counts,scope:"FINITE_SOURCE_AND_TWO_EXPLICIT_NON_NATIVE_DYADIC_DISCRIMINATION_ASSERTIONS",actual_CPython:false,actual_native:false,actual_Torch:false,whole64_or_SSA_reexecuted:false},null,2)+"\n";
}
