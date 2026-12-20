function deriveOriginal35ExecutionContract(input,U,gitBlob) {
  "use strict";
  const need=(ok,label)=>{if(!ok)throw Error("original35 execution contract: "+label);};
  const id=raw=>({blob_sha:gitBlob(raw),...U.identity(raw)});
  const same=(a,b)=>JSON.stringify(a)===JSON.stringify(b);
  const read=(row,label)=>{need(row&&typeof row.raw==="string"&&same(id(row.raw),row.pin),label+" complete input");return row.raw;};
  const ns="tools/current_runtime/main3908_original35_execution_v1";
  const P=JSON.parse(read(input.parent_coordinator,"original402"));
  const G=JSON.parse(read(input.parent_Generator,"Generator19"));
  need(input.parent_coordinator.pin.blob_sha==="7491f9d6965f390247fc2c674c46315b8d0e097f"&&input.parent_Generator.pin.blob_sha==="9068828bd5b05d3eef9d4439d3869989682e3298","exact original parents");
  need(P.complete_source_file_count===402&&P.original_source_file_count===285&&P.current_source_file_count===117&&P.original_comparison_total===16365&&P.original_groups.length===35,"all original obligations");
  const files={},sources={};
  const names=["activation.py","archive.py","check_source.py","common.py","reference.py","run.py","source_receipts.py"];
  need(same(Object.keys(input.sources).sort(),names),"all seven Python files");
  for(const name of names){files[ns+"/"+name]=read(input.sources[name],name);sources[name]=input.sources[name].pin;}
  const assets=JSON.parse(read(input.runtime_inputs,"runtime inputs"));
  need(assets.asset_count===55&&assets.asset_bytes===24644573&&assets.archive_decoded_here===false,"complete additional runtime assets");
  files[ns+"/runtime-inputs.json"]=input.runtime_inputs.raw;
  files[ns+"/activate.js"]=read(input.activation_generator,"activation generator");
  files[ns+"/basis/f64-proof-repair.json"]=read(input.F64_boundary_repair,"F64 repair");
  const repair=JSON.parse(input.F64_boundary_repair.raw);
  need(repair.path==="tests/main3908_original35_candidate_v1/f64_view.py"&&repair.current.blob_sha==="dedc167bd653e437f533b214788e9dbd60c23ec4"&&repair.complete_edits.length===1&&repair.original_public_cases===1124&&repair.original_native_sessions===1175,"exact one-expression proof repair");
  const enabled=input.activation!==null;
  need(typeof input.execution_enabled==="boolean"&&input.execution_enabled===enabled,"explicit whole source activation");
  let A=null,current=P,location=null;
  if(enabled){
    A=JSON.parse(read(input.activation,"actual source activation"));
    need(A.schema==="heptatorch.main3908.original35.receipt-activation-result.v1"&&A.status==="COMPLETE_SOURCE_DERIVATION_REQUIRES_RUNTIME_RECEIPT_ADMISSION"&&A.numerical_qualification_granted===false&&A.complete_source_activation.complete_other400_inputs_unchanged===true&&A.complete_source_activation.changed_Python_source_files===1&&Object.keys(A.complete_active_files).length===3,"whole exact three-file source activation");
    for(const [path,raw] of Object.entries(A.complete_active_files))need(same(id(raw),A.complete_active_identities[path]),"complete activated file");
    current=JSON.parse(A.complete_active_files["tests/main3908_original35_candidate_v1/coordinator-contract.json"]);
    location={path:input.activation.path,...input.activation.pin};
  }
  const spec={
    schema:"heptatorch.main3908.original35.execution-contract.v1",
    status:enabled?"ACTUAL_SOURCE_RECEIPTS_BOUND_FRESH_SOURCE_AND_RUNTIME_REQUIRED":"SOURCE_DRAFT_NATIVE_DISABLED",
    execution_enabled:enabled,actual_source_activation:location,
    parent14_publication:"31e2b01c57b1965f75beb2e89fbe2c5c35129cee",
    complete_parent402_contract:input.parent_coordinator.pin,complete_parent_Generator19_contract:input.parent_Generator.pin,
    candidate_profile:"main3908",
    candidate_source:{bytes:12839315,sha256:"b43c58aa8cda154755ad5843a3e66b0d113c68cb842ab9eff4ac794350910165"},
    candidate_image:{bytes:14401536,sha256:"29e86f95955720263a44ddb444487bf2b62c7447282fd3e038afd5860ec8f166"},
    candidate_functions:3908,candidate_units:64,candidate_calls:43583,candidate_actual_relocations:32732,
    strict_global_relocation_limit:32768,complete_original_double_cold_required:true,
    original_runtime_children:130,original_streamed_linker_children:8,original_cold_products:132,
    original_cold_phase_order:["source","linker-source","toolchain","streamed-a","streamed-b","linker-bind","cold","custody"],
    application_side:"a",other_side_numerical_qualification_claimed:false,
    original_groups:35,original_group_order:P.original_groups,original_comparisons:16365,
    separate_F64_view_comparisons:1124,separate_F64_view_sessions:1175,
    Generator_preparation_process_obligations:9,Generator_original_compile_obligations:11,
    Generator_original_process_obligations:71,Generator_original_comparison_obligations:131,
    Generator_reordered_original_objects:64,Generator_joint_original_objects:63,Generator_joint_object:1,
    Generator_joint_source_calls:43591,Generator_joint_external_calls:32739,
    Generator_original_packing_limits:G.packing_limits,Generator_original_native_limits:G.native_limits,
    Generator_original_source_builder_limits:G.original_source_builder_limits,Generator_original_process_limits:G.process_limits,
    HIASTKR1_runtime_tool_is_not_HIACGS01_launcher:true,unchanged_reference_provenance_checks:11,
    private_Torch_run_flags:["-B"],isolated_source_preparation_reader_flags:["-I","-S","-B"],
    original_Generator_run_timeout_seconds:600,original_Generator_qualification_custody_controller_timeout_seconds:600,
    preparation_aggregate_timeout_invented:false,execution_sources:sources,
    support_files:{"runtime-inputs.json":input.runtime_inputs.pin,"activate.js":input.activation_generator.pin,"basis/f64-proof-repair.json":input.F64_boundary_repair.pin},
    runtime_inputs:input.runtime_inputs.pin,F64_boundary_repair:{path:ns+"/basis/f64-proof-repair.json",...input.F64_boundary_repair.pin},
    fixed402_original_inputs:P.original_files,fixed402_parent_package_inputs:P.package_files,
    active402_package_inputs:current.package_files,active402_CPython_preflight_required:true,original402_source_receipt_reused_as_active402:false,
    future_required_Generator64_qualification_template:input.Generator64_template.pin,
    Generator64_actual_source_semantics_publication:"1c841c659a2c95dd944c1e2703ce4dea126af606",
    baseline_commit:"6c31c2b753f923276a2e9138709f6cb3974bcfda",
    upstream_repository:"TrillionniumFoundation/Hepta",upstream_commit:"f33d8da316de8fdf27b504371f1a5310997ff548",
    canonical_parent_commit:"5d19332f36bbc7b6a8193c1098c64d0bc96ec287",
    canonical800_modified:false,original_numeric_or_resource_predicates_modified:false,original_comparison_values_changed:false,
    native_executed_during_generation:false,Torch_executed_during_generation:false,numerical_qualification:"HOLD",full_project_status:"HOLD",
    archive:{whole_output_tree_required:true,failed_attempts_preserved:true,whole_TAR_readback_required:true,private_reference_environment_external:true,inline_pointer_maximum_bytes:16384,inline_complete_case_report_claimed:false,actual_complete_artifact_readback_required_after_CI:true}
  };
  files[ns+"/contract.json"]=JSON.stringify(spec,null,2)+"\n";
  const pins={...P.original_files,...current.package_files,...assets.assets};
  if(enabled){
    for(const [path,row] of Object.entries(A.complete_active_identities))pins[path]=row;
    pins[input.activation.path]=input.activation.pin;
    const Q=[A.complete_source_activation.original402_qualification,JSON.parse(A.complete_active_files["tools/current_runtime/main3908_generator131_v1/contract.json"]).actual_source_qualification];
    for(const q of Q){
      for(const pin of Object.values(q.official_files))pins[pin.path]=pin;
      if(q.complete_report)for(const pin of q.complete_report.parts)pins[pin.path]=pin;
      for(const key of ["complete_parent_contract","semantic_ready"])if(q[key])pins[q[key].path]=q[key];
      if(q.complete_original_files)for(const entry of Object.values(q.complete_original_files))for(const pin of entry.parts)pins[pin.path]=pin;
    }
    for(const key of ["report","root_admission"]){const row=A.complete_source_activation.Generator64_semantic[key];pins[row.path]=row;}
  }else pins["tests/main3908_original35_candidate_v1/coordinator-contract.json"]=input.parent_coordinator.pin;
  const identities={};for(const [path,raw] of Object.entries(files))pins[path]=identities[path]=id(raw);
  return {schema:"heptatorch.main3908.original35.execution-contract-generation.v1",status:enabled?"SOURCE_ACTIVATED_REQUIRES_FRESH_CPYTHON_AND_RUNTIME":"COMPLETE_SOURCE_DRAFT_NATIVE_DISABLED",complete_files:files,complete_identities:identities,complete_contract:spec,complete_workflow_input_pins:pins,Python_executed:false,native_executed:false,Torch_executed:false,refs_changed:false};
}