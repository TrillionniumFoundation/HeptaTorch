function deriveUnitReconstructionSourceChecker(I,U,G,D) {
 for(const[r,p,n]of[[I.base_generator,I.base_generator_pin,"prior SOURCE generator"],[I.unit_helper,I.unit_helper_pin,"strict unit reader"],[I.aggregate_insertion,I.aggregate_insertion_pin,"new exact source producer binding"]])D.check(r,p,n);
 const original=new Function(I.base_generator+";return deriveUnified3963SourceChecker;")()(I.base_input,U,G,D);
 const C=JSON.parse(I.base_input.contract_raw),S=JSON.parse(I.base_input.snippets_raw),E=D.editor(original.complete_after,{path:original.path,...original.after});
 const a=E.get().indexOf('    units, parts = C["complete_units"], C["aggregate_parts"]');
 const b=E.get().indexOf("\n\ndef full_identity(raw):",a);
 D.need(a>=0&&b>a,"whole historical current aggregate descriptor block");
 const unitGuard='    units = C["complete_units"]\n    need(len(units) == 64 and len({p["name"] for p in units}) == 64\n         and len({p["path"] for p in units}) == 64\n         and C["aggregate_storage_mode"] == "complete64-unit-exact-body-reconstruction-v1"\n         and "aggregate_parts" not in C and "aggregate_storage_manifest" not in C\n         and C["aggregate_reconstruction"] == '+D.python(C.aggregate_reconstruction)+'\n         and C["source_roster"] == '+D.python(C.source_roster)+'\n         and C["complete_source_identity"] == '+D.python(C.complete_source_identity)+',\n         "one exact64-unit source representation with no optional parts path")\n';
 E.once(E.get().slice(a,b),unitGuard,"strict unique64 physical source descriptor");
 E.once("def read_saved_parts(manifest, expected, count, logical_path, bind):",I.unit_helper+"\ndef read_saved_parts(manifest, expected, count, logical_path, bind):","entire strict unit reconstruction implementation");
 E.once(S.plan,'        need(full_identity(plan_raw) == {k:C["complete_plan_identity"][k] for k in ("blob_sha","bytes","sha256")},\n             "the entire earlier-read exact plan remains bound")\n',"avoid second plan read while retaining full identity");
 E.once(S.aggregate,I.aggregate_insertion,"read complete plan before exact body reconstruction");
 E.once('("swapped-pieces",lambda c:c["aggregate_parts"].reverse()),','("changed-reconstruction",lambda c:c["aggregate_reconstruction"].update(sha256="0"*64)),',"strict current storage refusal; original ancestor swapped-pieces remains unchanged");
 const tail='    ancestor = value["complete_parent3960_source"]\n';
 const guard='    reconstruction = value["complete_current_source_reconstruction"]\n    need(reconstruction["storage_mode"] == C["aggregate_storage_mode"]\n         and reconstruction["reconstruction"] == C["aggregate_reconstruction"]\n         and reconstruction["source"] == C["complete_source_identity"]\n         and len(reconstruction["complete_physical_units"]) == 64\n         and len(reconstruction["complete_definition_order"]) == 3963\n         and len(set(reconstruction["complete_definition_order"])) == 3963\n         and reconstruction["functions"] == 3963\n         and reconstruction["logical_aggregate_GET"] is False\n         and reconstruction["any_stream_decoder_called"] is False,\n         "complete exact current unit-source representation in the actual report")\n';
 E.once(tail,guard+tail,"complete current representation validated before original two-layer report");
 return{schema:"heptatorch.unified3963.strict-unit-source-checker-derivation.v1",source_only:true,base_derivation:original,unit_derivation:E.finish(original.path),actual_CPython:false,actual_native:false};
}
