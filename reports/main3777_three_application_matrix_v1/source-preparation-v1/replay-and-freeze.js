async function replayAndFreezeMain3777ApplicationSource(recipeRaw,loaderRaw,U,readBlobRaw,saveWhole,onProgress){
 const need=(x,m)=>{if(!x)throw Error(m);};
 need(U.identity(recipeRaw).sha256==="5569b10623da1309eaa9968a1df7276a053bd8bee581e8437c0b3af8163a9c01","exact complete frozen source recipe");
 need(U.identity(loaderRaw).sha256==="b5db75e468826c3662164c220f07df6fc66f20b0bf4aaae281ec37cb69bde7ec","exact original complete loader");
 const original=new Function(loaderRaw+"\nreturn replayMain3777ApplicationPreparation;")();
 const result=await original(JSON.parse(recipeRaw),U,readBlobRaw,onProgress);
 need(result.complete_files_replayed_and_read_back===true,"entire original loader returned after every whole file compare");
 const produced=result.complete_output_roster.map(row=>{
  const raw=result.result.complete_files[row.path],id=U.identity(raw);
  need(id.bytes===row.bytes&&id.sha256===row.sha256,"complete output equality "+row.path);
  return {...row,full_produced_identity:id,entire_frozen_blob_compared:true};
 });
 need(produced.length===73,"all73 exact produced files");
 const assembly={...result.result};delete assembly.complete_files;
 const gate={...result.gate};delete gate.complete_files;delete gate.complete_original_local_files;
 const report={schema:"heptatorch.main3777.complete-application-source-replay-receipt.v1",
   status:"PASS_ALL73_COMPLETE_SOURCE_GENERATION_AND_WHOLE_BLOB_READBACK",
   original_recipe:U.identity(recipeRaw),original_loader:U.identity(loaderRaw),
   complete_assembly_result:assembly,complete_gate_derivation:gate,
   complete_file_payloads_are_at_immutable_whole_blob_locators:produced,
   complete_received_input_pins:result.complete_received_inputs,
   complete_original_summary:result.summary,
   whole_output_strings_compared_before_this_receipt:true,
   payloads_not_omitted_or_truncated:produced.every(x=>x.entire_frozen_blob_compared),
   prior_interrupted_replay_is_not_credited:true,
   native_executed:false,Python_executed:false,Torch_executed:false,
   application_execution_enabled:false,current_runtime_a:null,current_runtime_b:null,workflow_emitted:false,qualification:"HOLD"};
 const raw=JSON.stringify(report,null,2)+"\n";
 const saved=await saveWhole(raw);
 need(saved.bytes===U.identity(raw).bytes&&saved.sha256===U.identity(raw).sha256,"whole report save identity");
 return{report:saved,status:report.status,files:produced.length,inputs:result.complete_received_inputs.length,
   summary:result.summary,whole_result_bytes:U.identity(raw).bytes,
   all_original_generated_payloads_held_at_complete_source_roster:true,Python_executed:false,native_executed:false,Torch_executed:false};
}
