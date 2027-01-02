(async function readCompleteOriginalZip({C,K,M,to64,indexRaw,indexPin,readWholeGit,saveEvidence,onProgress,resume}) {
 const index=K.validateIndex(indexRaw,indexPin,C),started=Date.now();
 let state=resume?resume.state:K.start(M,C),observations=resume?resume.observations:[],checkpoints=resume?resume.checkpoints:[];
 if(state.next!==observations.length)throw Error("checkpoint population mismatch");
 for(let i=state.next;i<index.parts.length;i+=4) {
  const group=index.parts.slice(i,i+4);
  const rr=await Promise.allSettled(group.map(async row=>{
   const got=await readWholeGit(row.sha);const p=C.pin(C.bytes(got.raw));
   if(p.git_blob_sha!==row.sha||p.bytes!==row.bytes||p.sha256!==row.sha256)throw Error("whole Git payload mismatch "+row.index);
   return {row,raw:got.raw};
  }));
  for(let j=0;j<rr.length;j++){
   if(rr[j].status!=="fulfilled")throw rr[j].reason;
   const {row,raw}=rr[j].value,decoded=K.decodePart(raw,row,row.index,C,to64);
   state=K.advance(state,decoded,M);observations.push(decoded.observation);
  }
  const progress={index:indexPin,state,observations,checkpoints,elapsed_ms:Date.now()-started};
  if(state.next%64===0||state.next===index.parts.length){
   const snapshot={schema:"heptatorch.rel8-ci53261004416.complete-byte-inverse-checkpoint.v1",...progress};
   const raw=JSON.stringify(snapshot,null,2)+"\n";const pin=await saveEvidence(raw);
   checkpoints.push({completed:state.next,bytes:state.total,pin});
  }
  await onProgress(progress);
 }
 const result=K.finish(state,M);
 return {...result,index:indexPin,complete_transport_UTF8_bytes:index.transported_UTF8_bytes,parts:observations,checkpoints,elapsed_ms:Date.now()-started,
   prior_same_binary_original_admission:index.prior_complete_original_admission_ledger,
   qualification:{logical_byte_inverse_complete:true,whole_ZIP_member_checks_from_prior_actual_same_binary:true,new_physical_ZIP_materialized:false,new_ZIP_member_decompression_performed:false,CI_rerun:false,native_executed:false,model_executed:false,default_promoted:false,SOURCE_Core:false}};
})