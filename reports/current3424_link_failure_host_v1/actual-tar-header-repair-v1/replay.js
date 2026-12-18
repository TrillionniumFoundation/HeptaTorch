function replayCompleteCurrent3424TARFieldRepair(packet,actual,identity){
 function need(ok,why){if(!ok)throw Error("complete TAR field repair publication replay: "+why);}
 const same=(a,b)=>JSON.stringify(a)===JSON.stringify(b),pin=(raw,p,n)=>need(same(identity(raw),{bytes:p.bytes,sha256:p.sha256}),n+" complete identity");
 pin(packet.complete_builder,{bytes:5743,sha256:"7787f30edefa7589046238b0cb2376cb10e876012938d5477fa9b45c1d01c036"},"whole builder");
 pin(packet.complete_field_reviewer,{bytes:9580,sha256:"43ab3cd9820289ac2a6f2cf82d5977f14689b1bc1cf793d0d690886c6823b4cd"},"whole field reviewer");
 const built=new Function("return ("+packet.complete_builder+")")()(packet.complete_builder_input,identity);
 need(same(built,packet.complete_built_result),"all whole production files and derivations reproduced");
 const old=packet.complete_builder_input.complete_original_files,ns="tools/current3424_link_failure_host_v1/";
 for(const row of packet.complete_production_roster){pin(built.complete_files[row.path],row,row.path);}
 need(old[ns+"controls.json"]===built.complete_files[ns+"controls.json"],"historical complete controls unchanged");
 const fieldInput={...actual,original_receiver:old[ns+"receive.js"],repaired_receiver:built.complete_files[ns+"receive.js"],complete_derivation:packet.complete_builder_input.complete_receiver_derivation};
 const field=new Function("return ("+packet.complete_field_reviewer+")")()(fieldInput,identity),fieldRaw=JSON.stringify(field,null,2)+"\n";
 pin(fieldRaw,packet.complete_field_result,"whole all2628 field review result");
 const H=new Function("return ("+packet.complete_builder_input.complete_edit_utility+")")()(identity),driver=packet.complete_custody_driver_derivation;
 pin(driver.complete_original,{bytes:5504,sha256:"6de6be7161ef747a863a95a8556de732c8bae02adf57a2b30e8a74c6525d1107"},"old custody driver");
 H.replay(driver.complete_original,driver.ledger,driver.current);
 need(driver.ledger.edits.length===1,"only actual driver receiver-pin repair");
 pin(driver.current,{bytes:5504,sha256:"3eb404ea7b90784cd31b48555b83c56a9a03d7533e8eb1c4c4477c1b7929bbb6"},"new custody driver");
 new Function("return ("+built.complete_files[ns+"receive.js"]+")")();
 return{schema:"heptatorch.current3424.complete-TAR-field-repair-publication-review.v1",status:"PASS_COMPLETE_SOURCE_AND_ACTUAL_HEADER_FIELDS_ONLY",complete_production_identities:built.complete_file_identities,complete_whole_file_derivations:built.complete_derivations.map(d=>H.replay(d.complete_original,d.ledger,d.current)),complete_original_field_result:field,actual_custody_driver_derivation:H.replay(driver.complete_original,driver.ledger,driver.current),all27_original_input_pins_unchanged:built.original_27_input_pins_unchanged,full_corrected_strict152_receive_executed:false,Python_executed:false,compiler_executed:false,native_executed:false,original_first_failure_preserved:true,qualification:"HOLD"};
}