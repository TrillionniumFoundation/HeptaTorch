async function receiveBoolWindow1Originals(host, readBlob, freeze, state, progress) {
 const U=host.identity,prepared=await new Function(host.prepare)()(host.fixed_inputs,readBlob,U);
 const preparation={schema:"heptatorch.bool25-window1.host-actual-preparation.v1",complete_input_readbacks:prepared.complete_input_readbacks,source_admission:prepared.source_admission,controls:prepared.controls,original_payload_reception_started:false};
 const prepRow=await freeze("reports/bool25_window1_custody_v1/actual-50492146079-v1/host-preparation.json",JSON.stringify(preparation,null,2)+"\n");
 state.preparation=prepRow;await progress({phase:"source-preparation",row:prepRow});
 for(const kind of ["log","metadata"]){
  const fileRows=[];state.current_kind=kind;
  const result=await prepared.reviewer.receive(kind,readBlob,async receipt=>{
   const path="reports/bool25_window1_custody_v1/actual-50492146079-v1/"+kind+"/file-"+String(receipt.ordinal).padStart(3,"0")+"-receipt.json";
   const raw=JSON.stringify(receipt,null,2)+"\n",row=await freeze(path,raw);
   fileRows.push(row);state.file_receipts.push({kind,row,complete_original_identity:receipt.identity,original_name:receipt.name});
   await progress({phase:"whole-file-received",kind,ordinal:receipt.ordinal,name:receipt.name,identity:receipt.identity,frozen:row});
  },async value=>{state.last_payload_progress=value;if(value.part===1||value.part%8===0||value.part===value.total_parts)await progress({phase:"whole-payload-received",...value});});
  const resultRaw=JSON.stringify(result,null,2)+"\n";
  const row=await freeze("reports/bool25_window1_custody_v1/actual-50492146079-v1/"+kind+"/complete-result.json",resultRaw);
  state.complete_modes.push({kind,row,status:result.status,files:result.complete_original_files.length,raw_bytes:result.complete_raw_bytes,checks:result.check_count,complete_file_receipts:fileRows});
  await progress({phase:"whole-mode-frozen",kind,row,status:result.status,files:result.complete_original_files.length,raw_bytes:result.complete_raw_bytes});
 }
 if(state.complete_modes.length!==2||state.file_receipts.length!==41)throw Error("both exact complete log and metadata populations required");
 const result={schema:"heptatorch.bool25-window1.actual-host-complete-custody.v1",status:"PASS_COMPLETE_ORIGINAL_WINDOW1_LOG_AND_ALL22_METADATA_WITH_FULL_CUSTODY_RECEIVED",preparation:state.preparation,complete_modes:state.complete_modes,complete_file_receipts:state.file_receipts,complete_original_files:41,complete_original_bytes:state.complete_modes.reduce((a,x)=>a+x.raw_bytes,0),original_body_population_received:false,original187_body_files_received:false,original_application_semantics_recomputed:false,original_global_export_failure_reclassified:false,original_dedicated_log_failure_reclassified:false,new_native_or_Torch_execution:false,full_PyTorch_qualification:false};
 state.result=await freeze("reports/bool25_window1_custody_v1/actual-50492146079-v1/complete-host-receipt.json",JSON.stringify(result,null,2)+"\n");
 state.completed=true;await progress({phase:"complete",row:state.result,status:result.status});return result;
}
