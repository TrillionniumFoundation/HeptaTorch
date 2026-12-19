async function replaySaved6ReceiptZIPPreparation(packet,readBlobRawString) {
 "use strict";
 if(packet.schema!=="heptatorch.saved6-receipt-zip.source-preparation-replay-inputs.v1"||typeof readBlobRawString!=="function")throw Error("exact complete source preparation packet and immutable raw reader");
 const cache=new Map(),reads=[];
 const identityRaw=await readBlobRawString(packet.identity.blob_sha);
 if(typeof identityRaw!=="string")throw Error("whole identity source");
 const U=new Function(identityRaw)();
 async function read(p,label) {
  if(!p||!/^[0-9a-f]{40}$/.test(p.blob_sha)||!Number.isSafeInteger(p.bytes)||p.bytes<0||!/^[0-9a-f]{64}$/.test(p.sha256))throw Error("complete immutable pin "+label);
  let raw=cache.get(p.blob_sha);
  if(raw===undefined){raw=p.blob_sha===packet.identity.blob_sha?identityRaw:await readBlobRawString(p.blob_sha);if(typeof raw!=="string")throw Error("whole UTF8 blob "+label);cache.set(p.blob_sha,raw);}
  const got=U.identity(raw);
  if(got.bytes!==p.bytes||got.sha256!==p.sha256)throw Error("whole immutable identity "+label);
  reads.push({label,blob_sha:p.blob_sha,...got});return raw;
 }
 await read(packet.identity,"identity");
 const expectedFields=["original_codec","raw_deriver","raw_codec","raw_derivation","profile_deriver","writer","selection","expected_profiles","fixture_reviewer","utf8","reader","fixtures","expected_controls"];
 if(!Array.isArray(packet.inputs)||JSON.stringify(packet.inputs.map(r=>r.field))!==JSON.stringify(expectedFields))throw Error("complete ordered source input field population");
 const I={};for(const row of packet.inputs)I[row.field]=await read(row,"input:"+row.field);
 const program=await read(packet.reviewer,"complete reviewer"),expected=await read(packet.expected_result,"complete expected source result");
 const review=new Function("return ("+program+");")(),result=review(I,U),raw=JSON.stringify(result,null,2)+"\n";
 if(raw!==expected)throw Error("entire source preparation review not reproduced byte for byte");
 if(result.actual_fixed_receipt_archives_received!==false||result.actual_member_expanded_hashes_received!==false)throw Error("source preparation must not assert actual ZIP admission");
 return{schema:"heptatorch.saved6-receipt-zip.source-preparation-replay.v1",status:"PASS_COMPLETE_SOURCE_PREPARATION_REPLAY",complete_input_readback:reads,unique_blobs_read:cache.size,complete_result:result,complete_result_identity:U.identity(raw),actual_ZIP_received:false,actual_member_bytes_decoded:false,archived_code_executed:false,native_executed:false,Python_executed:false,qualification:"HOLD"};
}
