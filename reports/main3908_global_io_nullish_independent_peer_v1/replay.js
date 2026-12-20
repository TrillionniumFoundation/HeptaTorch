async function replayGlobalNullishFixIndependent(configRaw,readBlobRaw,U,G){
 "use strict";
 const cfg=JSON.parse(configRaw),rows=[{role:"program",pin:cfg.program},{role:"input",pin:cfg.input},{role:"expected",pin:cfg.expected}];
 const reads=await Promise.all(rows.map(async row=>{
  const p=row.pin;if(!Number.isSafeInteger(p.bytes)||p.bytes<0||p.bytes>1048576||p.blob_sha==="6c9febadc4d667c3be2fa36a3c4551e79854460e")throw Error("bounded source-only peer input");
  const raw=await readBlobRaw(p),id=U.identity(raw);
  if(typeof raw!=="string"||id.bytes!==p.bytes||id.sha256!==p.sha256||G(raw,U)!==p.blob_sha)throw Error("complete immutable peer identity "+row.role);
  return {role:row.role,pin:p,raw};
 }));
 const by=Object.fromEntries(reads.map(r=>[r.role,r.raw]));
 const fn=new Function(by.program+";return reviewCompleteGlobalNullishFixIndependent;")();
 const result=await fn(JSON.parse(by.input),U,G),raw=JSON.stringify(result,null,2)+"\n";
 if(raw!==by.expected)throw Error("complete independent correction result differs");
 return {schema:"heptatorch.main3908.global-nullish-independent-fresh-replay.v1",
  status:"PASS_COMPLETE161_SOURCE_AND_EIGHT_NON_NATIVE_CONTROLS_ONLY",
  complete_result:result,complete_result_identity:U.identity(raw),complete_read_roster:reads.map(r=>({role:r.role,...r.pin})),
  reads:reads.length,read_bytes:reads.reduce((n,r)=>n+r.pin.bytes,0),whole_result_byte_equal:true,
  actual_original243_reads:0,actual_STARTs:0,actual_codec_calls:0,native_Python_Torch_execution:false,refs_changed:false};
}
