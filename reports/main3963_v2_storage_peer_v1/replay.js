"use strict";
function createUnified3963StoragePeerReplay(U) {
 const pin=p=>({blob_sha:p.blob_sha,bytes:p.bytes,sha256:p.sha256});
 async function run(input,readSource,capture) {
  const reads=[];
  async function read(p,label){const ordinal=reads.length;reads.push({ordinal,label,expected:pin(p),complete:false});const raw=await readSource(p);const actual=U.identity(raw);if(typeof raw!=="string"||actual.blob_sha!==p.blob_sha||actual.bytes!==p.bytes||actual.sha256!==p.sha256)throw Error("whole SOURCE replay input "+label);reads[ordinal]={ordinal,label,expected:pin(p),actual,complete:true};return raw;}
  if(input.schema!=="heptatorch.unified3963.storage-peer.replay-input.v1"||!["interfaces","reconstruction"].includes(input.phase))throw Error("fixed SOURCE replay scope");
  const program=await read(input.program,"program"),fixedRaw=await read(input.input,"fixed-input"),fixed=JSON.parse(fixedRaw);
  const name=input.phase==="interfaces"?"createUnified3963StorageInterfacePeer":"createUnified3963StorageReconstructionPeer";
  const Q=new Function(program+";return "+name+";")()(U);
  const original=await Q.run(fixed,p=>read(p,"source/"+(p.role||p.name||p.path||p.blob_sha)));
  const raw=JSON.stringify(original,null,2)+"\n";
  await capture({schema:"heptatorch.unified3963.storage-peer.original-before-equality.v1",phase:input.phase,complete_original_return:original,complete_original_raw:raw,identity:U.identity(raw),complete_read_roster:reads.slice(),comparison_performed:false,actual_CPython:false,actual_native:false});
  const expected=await read(input.expected,"expected-complete-return");
  if(raw!==expected)throw Error("complete original SOURCE return differs after capture");
  return{schema:"heptatorch.unified3963.storage-peer.replay-result.v1",status:"PASS_COMPLETE_ORIGINAL_RETURN_BYTE_EQUAL",phase:input.phase,complete_original_return:original,complete_original_raw_identity:U.identity(raw),complete_read_roster:reads,complete_original_captured_before_equality:true,actual_CPython:false,actual_native:false,actual_Torch:false};
 }
 return{run};
}
