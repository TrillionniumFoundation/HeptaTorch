function finalizeMain3884StepWordApplication(input,U){
 const need=(x,m)=>{if(!x)throw Error("3884 step32 publication: "+m);},id=x=>U.identity(x),copy=x=>JSON.parse(JSON.stringify(x));
 need(input.schema==="heptatorch.main3884.step32.application-publication-input.v1","fixed complete input");
 const core=input.core,files=copy(core.files),parent=input.parent_contract,native=copy(input.native_controller.contract),ns=core.namespace;
 need(native.candidate.sha256===core.source.sha256&&native.units===63&&native.functions===3884
  &&native.expected_application_compiler_linker_children===128&&native.current_fresh_linker_native_children===8,"exact independent current native source and populations");
 need(native.native_execution_enabled===true&&native.source_preflight_actual_receipt.actual_CPython_source_report_qualification===true,"complete actual source reports admitted");
 const nativeBefore=input.native_controller.files["contract.json"];
 need(JSON.stringify(native,null,2)+"\n"===nativeBefore,"entire parent native contract");
 const oldPending=native.step_word_application_entry_pending;need(oldPending===true,"pending application entry before explicit integration");
 native.step_word_application_entry_pending=false;
 native.step_word_application_entry={namespace:ns,profiles:["f32step16","f64step16"],planned_native_case_processes:64,
  actual_native_case_processes:null,execution:"only after exact same-workspace complete seven-stage double-cold admission",original_cases_and_comparators_changed:false};
 const nativeAfter=JSON.stringify(native,null,2)+"\n",nativePin=id(nativeAfter);
 const c=copy(parent);
 c.schema="heptatorch.step3884.float-step32.application-contract.v1";c.namespace=ns;c.source=core.source;c.Owner_source=native.Owner_source;
 c.execution_enabled=true;c.source_preflight_actual_receipt=copy(native.source_preflight_actual_receipt);
 c.native_producer={namespace:native.namespace,publication:null,contract:nativePin,source_publication:native.source_publication_commit,original_parent_producer_publication:input.parent_publication};
 c.workflow_path=native.workflow_path;c.baseline_commit=native.baseline_commit;c.upstream_commit=native.upstream_commit;
 c.native_original_limits=copy(native.limits);c.source_partition_limits=copy(native.source_partition_limits);c.source_packing_limits=copy(native.source_packing_limits);
 c.original_global_source_prediction=copy(native.original_global_source_prediction);c.compiler=copy(native.compiler);
 c.qualified_streamed_linker=copy(native.qualified_streamed_linker);c.qualified_recorded_builder=copy(native.recorded_builder);
 c.current_runtime_image=null;c.current_runtime_ELF=null;c.current_runtime_stack=null;
 c.old_image_qualification_inherited=false;c.current_native_qualification_transferred=false;c.old_c55d_or8492_image_reused=false;
 c.source_contract=nativePin;c.historical_publication=input.history.publication;c.historical_inputs=copy(input.history.inputs);
 c.historical_git_blobs=copy(input.history.git_blobs);c.historical_sparse_paths=copy(input.history.sparse_paths);
 c.original_package_gates=copy(input.history.original_package_locks);
 const profiles={};
 for(const profile of ["f32step16","f64step16"]){
  const original=input.originals[profile],is32=profile==="f32step16",raw=files[profile+"/cases.json"],plan=JSON.parse(raw),root=input.history.roots[profile];
  need(raw===original.cases_raw&&plan.expected_case_count===16&&plan.expected_cycle_count===128&&plan.expected_snapshot_count===3168,"complete original case population "+profile);
  const index=JSON.parse(original.reference_index_raw),rows=is32?JSON.parse(original.reference_manifest_raw).files:index.files;
  const complete=Object.fromEntries(rows.map(r=>[r.path,{bytes:r.bytes,sha256:r.sha256}]));
  const mathPath="actual-provenance/"+(is32?"adam-f32-step-boundary-report.json":"adam-step-word-f64-report.json");
  need(Object.keys(complete).length===10&&complete[mathPath],"complete original historical reference table "+profile);
  profiles[profile]={cases:id(raw),case_count:16,cycle_count:128,snapshot_count:3168,frame_count:is32?12728:12744,
   public_fields:12,archived_reference_fields:14,protocol:"HTOPT067",parameter_dtype:4,initial_step_dtype:is32?0:4,
   reference:complete[mathPath],reference_status:is32?"OBSERVED_FIXED_TORCH_ADAM_F32_STEP_BOUNDARY_PUBLIC16":"OBSERVED_FIXED_TORCH_ADAM_STEP_WORD_F64_PUBLIC16",
   native_success_status:is32?"PASS_COMPLETE_PUBLIC16_F32_STEP_BOUNDARY_NATIVE_OBSERVATIONS":"PASS_COMPLETE_PUBLIC16_STEP_WORD_NATIVE_OBSERVATIONS",
   historical_package:root.package,historical_source_lock:id(original.source_lock_raw),
   reference_originals:{historical_root:root.reference,format:is32?"original-complete-tar-gzip":"original-complete-JSON-gzip",
    complete_original_files:complete,complete_original_bytes:rows.reduce((s,r)=>s+r.bytes,0),mathematics_relative_path:mathPath,
    outer_status:is32?"PASS_FIXED_TORCH_ADAM_F32_STEP_BOUNDARY_PUBLIC16_AND_FULL_CUSTODY":"PASS_FIXED_TORCH_ADAM_STEP_WORD_F64_PUBLIC16_AND_FULL_CUSTODY",
    historical_custody:complete["complete-private-before.json"],archive_gzip:is32?{bytes:index.archive.bytes,sha256:index.archive.sha256}:index.archive_gzip,
    archive_raw:is32?null:index.archive_raw,complete_source_index:id(original.reference_index_raw),
    historical_private_files_rechecked_here:false,historical_physical_environment_recreated:false,new_Torch_execution:false}};
 }
 c.profiles=profiles;
 c.expected_populations={per_image:{cases:32,cycles:256,snapshots:6336,fields:76032,frames:25472},
  both_images:{cases:64,cycles:512,snapshots:12672,fields:152064,frames:50944},
  independent_native_case_processes:64,runtime_compiler_linker_children:128,separate_fresh_linker_children:8};
 c.historical_reference={publication:input.history.publication,profiles:["f32step16","f64step16"],complete_original_files:20,complete_original_bytes:58095591,
  complete_fixed_archive_transports:[profiles.f32step16.reference_originals.archive_gzip,profiles.f64step16.reference_originals.archive_gzip],
  actual_references_materialized_here:false,qualification:"PENDING_FULL_READ_ONLY_RESTORATION_DURING_CURRENT_APPLICATION"};
 c.original_comparator_negative_controls=["changed_request_magic_rejected","changed_reported_tensor_bytes_rejected","changed_response_ledger_rejected","changed_public_fill_scalar_word_rejected","changed_reported_public_fill_value_rejected"];
 c.preserved_original_3870_and_Adam16_gates={source_publication:input.native_controller.contract.composition_parent,
  original_48_8_application_publication:input.parent_publication,existing_namespaces_changed:false,qualification_transferred:false};
 c.preserved_source_fixtures=copy(input.preserved_source_fixtures);
 c.independent_ieee_helper_oracle_runtime_qualification=false;c.original_reference_received=false;
 c.application_executed=false;c.compiler_executed=false;c.linker_executed=false;c.Torch_executed=false;c.runtime_qualified=false;
 c.scope="EXACT_ORIGINAL_F32STEP16_AND_F64STEP16_PENDING_ON_BOTH_NEW3884_COLD_IMAGES";
 files["README.md"]=input.readme;
 c.local_inputs=Object.fromEntries(Object.entries(files).map(([n,r])=>[n,id(r)]));
 files["contract.json"]=JSON.stringify(c,null,2)+"\n";
 const nativeInverse=copy(native);nativeInverse.step_word_application_entry_pending=oldPending;delete nativeInverse.step_word_application_entry;
 need(JSON.stringify(nativeInverse,null,2)+"\n"===nativeBefore,"entire native contract metadata inverse");
 const originalLimits={resource:parent.original_resource_limits,effective_timeout:parent.effective_resource_child_timeout_seconds,
  outer_timeout:parent.outer_phase_timeout_seconds,wire_timeout:parent.original_wire_request_response_timeout_seconds,finish_timeout:parent.original_wire_finish_timeout_seconds};
 need(JSON.stringify(c.original_resource_limits)===JSON.stringify(originalLimits.resource)&&c.effective_resource_child_timeout_seconds===1200&&c.outer_phase_timeout_seconds===1800&&c.original_wire_request_response_timeout_seconds===120&&c.original_wire_finish_timeout_seconds===15,"unchanged original runtime resource gates");
 need(JSON.stringify(c.comparison)===JSON.stringify(parent.comparison)&&c.public_fields.length===12&&c.archived_reference_fields.length===14,"unchanged exact public and archived fields");
 return{schema:"heptatorch.main3884.step32.complete-application-publication.v1",namespace:ns,files,contract:c,
  complete_native_contract_derivation:{path:native.namespace+"/contract.json",complete_before:nativeBefore,complete_after:nativeAfter,
   before_identity:id(nativeBefore),after_identity:nativePin,edits:[{path:"step_word_application_entry_pending",before:true,after:false},
    {path:"step_word_application_entry",before_absent:true,after:native.step_word_application_entry}],complete_reverse_equal:true},
  complete_parent_application_contract:parent,complete_current_application_contract:c,complete_original_limits:originalLimits,
  all_original_case_objects_unchanged:true,all_original_observation_and_comparison_functions_unchanged:true,
  historical_reference_restored:false,new_native_image:null,new_native_executed:false,new_Torch_executed:false,
  source_only:true,qualification:"SOURCE_ONLY_NATIVE_AND_APPLICATION_EXECUTION_PENDING"};
}