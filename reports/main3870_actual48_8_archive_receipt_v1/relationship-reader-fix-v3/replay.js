async function replayMain3870OriginalRelationshipFix(ready,readBlobRawString,U,Git){
 "use strict";
 function need(ok,label){if(!ok)throw Error("fixed840 relationship source replay: "+label);}
 const observed=[];
 async function read(pin,label){need(pin&&typeof pin.blob_sha==="string","complete pin "+label);const raw=await readBlobRawString(pin.blob_sha);need(typeof raw==="string","complete raw string "+label);const got=U.identity(raw);need(got.bytes===pin.bytes&&got.sha256===pin.sha256&&Git.gitBlob(U.utf8(raw))===pin.blob_sha,"whole raw identity "+label);observed.push({label,...pin});return raw;}
 need(ready.schema==="heptatorch.main3870.original840.host-source-ready.v1","ready schema");
 const manifest=JSON.parse(await read(ready.complete_replay_inputs,"replay inputs"));
 need(manifest.schema==="heptatorch.main3870.original840.relationship-fix-replay-inputs.v1","input schema");
 const raws={};
 for(const [name,row] of Object.entries(manifest.inputs))raws[name]=await read(row,name);
 for(const [name,row] of Object.entries(manifest.helpers))await read(row,"helper "+name);
 const deriverRaw=await read(manifest.complete_deriver,"complete source deriver");
 const derive=new Function(deriverRaw+"\nreturn deriveMain3870RelationshipReaderFix;")();
 const output=derive(raws.old_execution_inputs,raws.old_executor,raws.original_relationship,raws.original_prepare_result,raws.original_producer,raws.unchanged_actual_entry,U,Git);
 const expected=await read(manifest.complete_expected_derivation,"complete expected derivation");
 need(JSON.stringify(output.proof,null,2)+"\n"===expected,"whole derivation report byte equality");
 const outputRows=[];
 need(Object.keys(output.files).length===Object.keys(manifest.complete_output_files).length,"exact output file count");
 for(const [name,row] of Object.entries(manifest.complete_output_files)){
  const raw=await read(row,"complete production "+name);
  need(output.files[name]===raw,"whole generated source "+name);
  const supplied=ready.complete_source_roster.find(x=>x.path===ready.source_namespace+"/"+name);
  need(supplied&&supplied.blob_sha===row.blob_sha&&supplied.bytes===row.bytes&&supplied.sha256===row.sha256,"ready source binding "+name);
  outputRows.push({name,...row});
 }
 return {schema:"heptatorch.main3870.original840.relationship-fix-source-replay.v1",status:"PASS_COMPLETE_SOURCE_DERIVATION_AND_ACTUAL_CAPTURED_STATUS_EQUALITY_ONLY",whole_derivation:manifest.complete_expected_derivation,complete_output_files:outputRows,complete_original_inputs_read:observed,actual_before_predicate:output.proof.actual_before_predicate,actual_after_predicate:output.proof.actual_after_predicate,original_present_status_values_preserved:true,original_report_bodies_modified:false,receiver_calls:0,compressed_decodes:0,optional_controls:0,third_actual_attempt_executed:false,numeric_qualification:"HOLD"};
}
