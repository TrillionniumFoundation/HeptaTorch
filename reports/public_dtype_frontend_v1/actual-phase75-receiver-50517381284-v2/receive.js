async function receiveRootDtypeDiagnosticFailure(entryRaw,packet,readBlob,freeze,identity,onProgress){
 const parts=[];
 async function persistPart(encoded,meta){
  const id=identity.identity(encoded);
  if(id.bytes!==meta.stored_identity.bytes||id.sha256!==meta.stored_identity.sha256)throw Error("complete canonical encoded storage identity");
  const path="reports/public_dtype_frontend_v1/actual-phase75-receiver-50517381284-v2/parts/"+meta.path+".part-"+String(meta.index).padStart(4,"0")+".b64";
  const row=await freeze(path,encoded,"dtypePhase75ActualPartsV2");
  const receipt={blob_sha:row.blob,bytes:row.bytes,sha256:row.sha256,complete_remote_UTF8_readback_verified:true};
  parts.push({path:meta.path,index:meta.index,start:meta.start,end:meta.end,raw_identity:meta.raw_identity,storage:row});
  await onProgress({complete_parts:parts.length,last_path:meta.path,last_index:meta.index,complete_part_records:parts});
  return receipt;
 }
 try {
  const entry=new Function(entryRaw+"\nreturn receiveDtypePhase75Actual;")();
  const result=await entry(packet,readBlob,persistPart);
  return{schema:"heptatorch.root.dtype-phase75-diagnostics-actual-reception.v1",status:"COMPLETE",complete_result:result,complete_part_storage:parts,native_reexecuted:false};
 } catch(error) {
  return{schema:"heptatorch.root.dtype-phase75-diagnostics-actual-reception.v1",status:"HOST_RECEPTION_FAILED",complete_error:String(error?.stack||error),partial_saved_original_parts:error.partial_saved_original_parts??null,complete_part_storage:parts,native_reexecuted:false};
 }
}