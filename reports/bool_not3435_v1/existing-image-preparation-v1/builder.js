function prepareBool25ExistingImagesApplication(input, U) {
  const need=(ok,why)=>{if(!ok)throw Error("Bool25 existing-image source builder: "+why);};
  const same=(a,b)=>JSON.stringify(a)===JSON.stringify(b), pin=raw=>U.identity(raw);
  const NS="tests/bool_not25_existing_images3435_v1";
  const originalContract=JSON.parse(input.original_contract);
  need(input.original_commit==="3ae87b3da2f15b868b42129f029454540bf30716","one actually failed original profile");
  need(originalContract.source.bytes===11275915&&originalContract.source.sha256==="b01d747c89c3fd15930322046b49e1010f1164ba3d8071ad82b9bcc06b9b2e72","same whole3435 image source");
  need(Object.keys(input.complete_original_files).length===21,"all original local production files");
  const files={}, unchanged=[], ledgers={};
  for(const [name,row] of Object.entries(input.complete_original_files)){
    need(same(pin(row.content),row.identity)&&same(row.identity,originalContract.local_inputs[name]),"whole original file "+name);
    files[name]=row.content;
  }
  function derive(name,ledger){
    let current=files[name],original=current;
    need(same(pin(current),ledger.original),"complete derivation original "+name);
    for(const e of ledger.edits){
      need(current.split(e.before).length===2&&current.indexOf(e.before)===e.at&&same(pin(current),e.before_source),"exact forward edit "+name);
      current=current.slice(0,e.at)+e.after+current.slice(e.at+e.before.length);
      need(same(pin(current),e.after_source),"entire edited source "+name);
    }
    need(same(pin(current),ledger.current)&&current===input.complete_derived_files[name].content,"whole new body "+name);
    let coordinate=current,global=current;
    for(const e of [...ledger.edits].reverse()){
      need(global.split(e.after).length===2&&coordinate.slice(e.at,e.at+e.after.length)===e.after,"complete inverse context "+name);
      global=global.replace(e.after,e.before);
      coordinate=coordinate.slice(0,e.at)+e.before+coordinate.slice(e.at+e.after.length);
    }
    need(global===original&&coordinate===original,"both original complete source inverses "+name);
    files[name]=current;ledgers[name]=ledger;
  }
  for(const name of ["reference.py","qualify.py","run.py","stage.py"])derive(name,input.complete_derivations[name]);
  for(const name of ["image_binding.py","receipt_materialize.py"]){
    const r=input.complete_derived_files[name];need(r&&same(pin(r.content),r.identity),"complete new reader "+name);files[name]=r.content;
  }
  for(const [name,original] of [["receipt_zip_reader.py","original_zip_receiver.py"],["receipt_download.py","original_download_codec.py"]]){
    const r=input.receipt_transport[original];need(r&&same(pin(r.content),r.identity),"complete original immutable transport "+original);files[name]=r.content;
  }
  files["original-reference.py"]=input.complete_original_files["reference.py"].content;
  files["README.md"]=input.complete_readme;
  const provenance=JSON.parse(files["source-provenance.json"]);
  const prior={identity:pin(files["source-provenance.json"]),schema:provenance.schema,parent_publication:provenance.parent_publication,
    original_reference_tensor_function_unchanged:provenance.original_reference_tensor_function_unchanged};
  provenance.schema="heptatorch.bool25.existing-images.complete-source-provenance.v1";
  provenance.parent_publication=input.original_commit;
  provenance.complete_previous_profile_provenance_metadata=prior;
  for(const [name,ledger]of Object.entries(ledgers))provenance.complete_source_derivations[name].push(ledger);
  provenance.original_reference_tensor_function_unchanged=false;
  provenance.exact_original_reference_preserved_as="original-reference.py";
  provenance.reference_observer_change="Only Bool uses equal-width uint8 view before its existing logical-order copy. Non-Bool original expression and all fourteen compared fields remain unchanged.";
  provenance.actual_receiver_required_before_application=true;
  provenance.original_failed_run={id:50411623228,attempt:1,head:input.original_commit};
  provenance.native_recompiled=false;
  for(const name of ["image_binding.py","receipt_materialize.py","receipt_zip_reader.py","receipt_download.py","original-reference.py","README.md"])
    provenance.complete_new_literal_files[name]={identity:pin(files[name]),content:files[name]};
  files["source-provenance.json"]=JSON.stringify(provenance,null,2)+"\n";
  for(const name of Object.keys(input.complete_original_files)){
    if(!["reference.py","qualify.py","run.py","stage.py","README.md","source-provenance.json"].includes(name)){
      need(files[name]===input.complete_original_files[name].content,"entire original unchanged file "+name);
      unchanged.push({name,identity:pin(files[name])});
    }
  }
  for(const name of ["native.py","replay.py","cases.py","torch_case.py","observer.py","fixtures.json","source-contract.json","source-public-events.json","common.py","archive.py","failure.py","check.py"])
    need(unchanged.some(x=>x.name===name),"protected original full implementation "+name);
  const contract=JSON.parse(input.original_contract);
  contract.dedicated_namespace=NS;
  contract.application_workflow_path=".github/workflows/hia-bool-not3435-existing-images-native25.yml";
  contract.native_gate.description="Exact two original independent3435 cold image byte strings recovered from fixed failed run50411623228. No compiler/linker is run by this profile; no old application qualification is inherited.";
  contract.existing_image_reuse={
    schema:"heptatorch.bool25.existing-images.profile-mode.v1",
    original_failed_run:{id:50411623228,attempt:1,head:input.original_commit},
    receipt_run:input.fixed_receipt_run,
    actual_receipt_input_status:"REQUIRES_COMPLETE_SUCCESSFUL_FIXED_RECEIPT",
    original_reference_is_rerun_before_corrected_reference:true,
    original25_commands_and_fourteen_fields_unchanged:true,
    original_Torch_physical_bytes_never_normalized:true,
    compiler_or_linker_reexecution:false,
    original_failure_reclassified:false,qualification_transferred:false
  };
  contract.workflow_integration={status:"SOURCE_PREPARED_NO_WORKFLOW_CREATED",
    old_3434_workflows_changed:false,new_3435_workflow_triggered:false,
    new_image_build_required:false,old_image_qualification_transferred:false,
    existing_exact_original3435_image_bytes_required:true};
  contract.local_inputs=Object.fromEntries(Object.entries(files).map(([name,raw])=>[name,pin(raw)]));
  contract.source_provenance=pin(files["source-provenance.json"]);
  contract.scope="One unchanged25-command Bool/I64 application on each exact original3435 cold image; one new pinned Torch process first reproduces the old failed observer, then executes the unchanged whole fixture with the one Bool-only byte-observation correction. All original14 fields, resource limits, atomically refused frames, EOF and complete evidence remain required.";
  need(same(contract.reference,originalContract.reference)&&same(contract.planned_population,originalContract.planned_population)&&same(contract.supervision_seconds,originalContract.supervision_seconds)&&same(contract.original_stage_inputs,originalContract.original_stage_inputs),"all original numerical populations, Torch source custody, process budgets and staged inputs unchanged");
  need(contract.candidate_native===null&&contract.actual_native_run===null&&contract.actual_reference_run===null,"future new application evidence is not invented");
  return {schema:"heptatorch.bool25.existing-images.prepared-application.v1",
    status:"SOURCE_PREPARED_REQUIRES_ACTUAL_RECEIPT_AND_DIAGNOSTIC",
    namespace:NS,complete_prepared_files:files,complete_contract_template:contract,
    complete_source_derivations:ledgers,complete_unchanged_original_files:unchanged,
    required_missing_runtime_files:["receipt-admission.json","original-diagnostic.json"],
    actual_receiver_inputs_supplied:false,final_contract_emitted:false,workflow_created:false,
    Python_executed:false,native_executed:false,Torch_executed:false,qualification:"HOLD"};
}

function finalizeBool25ExistingImagesApplication(prepared, actual, U) {
  const need=(ok,why)=>{if(!ok)throw Error("Bool25 existing-image actual-input finalizer: "+why);};
  const id=raw=>U.identity(raw),same=(a,b)=>JSON.stringify(a)===JSON.stringify(b);
  need(prepared.status==="SOURCE_PREPARED_REQUIRES_ACTUAL_RECEIPT_AND_DIAGNOSTIC","complete exact source preparation");
  need(actual&&typeof actual.admission_raw==="string"&&typeof actual.diagnostic_raw==="string","both complete real runtime inputs are required");
  const admission=JSON.parse(actual.admission_raw),d=JSON.parse(actual.diagnostic_raw);
  need(admission.schema==="heptatorch.bool25.existing-image-receipt-input.v1"&&admission.receipt_terminal_success===true&&admission.receipt_run.id===50425922428&&admission.receipt_run.attempt===1&&admission.receipt_run.head==="40667f56ca2256d2e3e948b3762fa4a9be974c05","actual exact successful receipt input");
  need(same(id(actual.diagnostic_raw),admission.diagnostic)&&d.schema==="heptatorch.bool25.complete-original-failure-diagnostic.v1"&&d.status==="PASS_ORIGINAL_REFERENCE_FAILURE_DATA_RECEIVED_ONLY","whole actual original diagnostic");
  need(d.original_run_id===50411623228&&d.original_attempt===1&&d.original_head==="3ae87b3da2f15b868b42129f029454540bf30716"&&d.original_native_executed===false&&d.original_Torch_executed===true&&d.original_bitwise_not_reached===false&&d.original_failure_reclassified===false,"original native path not run and failure not reclassified");
  need(d.first_original_failed_predicate.field==="logical_bytes_hex"&&d.complete_differing_fields.length===1&&d.complete_differing_fields[0].field==="logical_bytes_hex"&&d.raw_coordinate_bytes_equal_original_fixture===true&&d.archived_observer_logical_bytes_equal_raw_coordinates===false,"actual diagnostic must establish this precise observer correction");
  need(admission.original_application_qualified===false&&admission.receipt_artifact.id>0&&admission.receipt_artifact.zip.bytes>0&&/^[0-9a-f]{64}$/.test(admission.receipt_artifact.zip.sha256),"actual fixed full receipt artifact and retained qualification boundary");
  const files={...prepared.complete_prepared_files,"receipt-admission.json":actual.admission_raw,"original-diagnostic.json":actual.diagnostic_raw};
  const contract=JSON.parse(JSON.stringify(prepared.complete_contract_template));
  contract.local_inputs=Object.fromEntries(Object.entries(files).map(([name,raw])=>[name,id(raw)]));
  contract.existing_image_reuse.actual_receipt_input_status="FIXED_COMPLETE_ACTUAL_RECEIPT_INPUTS";
  contract.existing_image_reuse.receipt_admission=id(actual.admission_raw);
  contract.existing_image_reuse.original_diagnostic=id(actual.diagnostic_raw);
  files["contract.json"]=JSON.stringify(contract,null,2)+"\n";
  return {schema:"heptatorch.bool25.existing-images.finalized-application-source.v1",
    status:"SOURCE_READY_APPLICATION_EXECUTION_PENDING",namespace:prepared.namespace,
    files:Object.entries(files).map(([name,content])=>({path:prepared.namespace+"/"+name,content,...id(content)})),
    original_failed_run_id:50411623228,receipt_run_id:50425922428,
    original_failure_reclassified:false,native_recompiled:false,
    Python_executed:false,native_executed:false,Torch_executed:false,qualification:"HOLD"};
}
