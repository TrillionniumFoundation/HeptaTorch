function generateWide3870ApplicationPackage(input,U){
 const id=typeof U==="function"?U:U.identity,need=(v,m)=>{if(!v)throw Error(m);},encode=x=>JSON.stringify(x,null,2)+"\n";
 const ns="tests/main3870_wide_adam_public48_8_v1";
 need(input.namespace===ns&&input.source.sha256==="a7f0b9c2bb670dd1cf950f880b58a8c6c8d1d1b0df16637b41a1f19a6289635d"&&input.source.bytes===12638503,"new exact source");
 const native=JSON.parse(input.native_contract);
 need(native.namespace==="tools/current_runtime/main3870_wide_adam_native_v1"&&native.functions===3870&&native.units===63&&native.Owner_imports===21&&native.native_execution_enabled===false&&native.source_preflight_actual_receipt===null,"independent inactive native parent");
 const generator=new Function("return ("+input.profile_generator+");")();
 const profile=generator(input.profile_input,U);need(JSON.stringify(profile)===input.expected_profile_generation,"complete original profile generation");
 const files={...input.complete_new_sources,...profile.files,"basis-resource.py":input.resource,"basis-supervisor.py":input.supervisor,"archive_reader.py":input.archive_reader,
 "history/publication-manifest.json":input.publication,"history/transport-index.json":input.transport,"history/consumer-candidate.json":input.consumer_candidate,...input.boundary_files,"README.md":input.README};
 for(const [name,raw]of Object.entries(files))need(typeof raw==="string"&&raw.length>0&&!name.startsWith("/")&&!name.includes(".."),"complete relative file "+name);
 const provenance={schema:"heptatorch.wide3870.complete-application-source-provenance.v1",profile_generator:input.profile_generator,profile_input:input.profile_input,profile_input_origins:input.profile_input_origins,profile_generation:profile,
 complete_original_resource:input.resource,complete_original_supervisor:input.supervisor,resource_wrapper_derivation:input.resource_wrapper_derivation,
 complete_small_source_corrections:input.complete_small_source_corrections,
 original_draft_boundaries:input.original_draft_boundaries,
 original48_archived_harness_not_yet_restored:true,archived_harness_executed:false,full_current_private_Torch_custody:false,
 Python_executed:false,native_executed:false,Torch_executed:false};
 files["source-provenance.json"]=encode(provenance);
 const publication=JSON.parse(input.publication),transport=JSON.parse(input.transport),candidate=JSON.parse(input.consumer_candidate);
 need(Object.keys(publication.files).length===81&&transport.parts.length===76&&publication.complete_original_files===1630&&publication.total_original_file_bytes===263679133,"fixed full historical archive");
 need(JSON.stringify(publication.archive)===JSON.stringify(transport.archive)&&JSON.stringify(publication.archive_index)===JSON.stringify(transport.index),"complete archive identities");
 const basis=JSON.parse(profile.files["public48/cases.json"]),wide8=JSON.parse(profile.files["wide8/cases.json"]);
 need(JSON.stringify(basis.comparison)===JSON.stringify(wide8.comparison),"same original exact policy");
 const profiles={};
 for(const [name,plan,referencePath,status,nativeStatus,prior]of [
 ["public48",basis,"inputs/fixed48-reference.json","OBSERVED_FIXED_TORCH_ADAM_WIDE_F32_PUBLIC48","PASS_COMPLETE_PUBLIC48_NATIVE_OBSERVATIONS",publication.actual_public48],
 ["wide8",wide8,"inputs/fixed65-wide8-reference.json","OBSERVED_FIXED_TORCH_ADAM_BINARY64_OPTIONS_F64_PUBLIC8","PASS_COMPLETE_PUBLIC8_NATIVE_OBSERVATIONS",publication.actual_HTOPT065_wide8]]){
  profiles[name]={cases:id(files[name+"/cases.json"]),reference_path:referencePath,reference:candidate.references[name],reference_status:status,native_success_status:nativeStatus,case_count:plan.expected_case_count,cycle_count:plan.expected_cycle_count,snapshot_count:plan.expected_snapshot_count,frame_count:prior.frames,public_fields:12,archived_reference_fields:14,protocol:name==="public48"?"HTOPT066":"HTOPT065"};
  need(prior.cases===profiles[name].case_count&&prior.cycles===profiles[name].cycle_count&&prior.snapshots===profiles[name].snapshot_count,"whole prior population metadata "+name);
 }
 const originalControls=publication.actual_public48.negative_controls;
 need(JSON.stringify(originalControls)===JSON.stringify(publication.actual_HTOPT065_wide8.negative_controls),"whole original controls");
 const totals={cases:0,cycles:0,snapshots:0,fields:0,frames:0};
 for(const p of Object.values(profiles)){totals.cases+=2*p.case_count;totals.cycles+=2*p.cycle_count;totals.snapshots+=2*p.snapshot_count;totals.fields+=24*p.snapshot_count;totals.frames+=2*p.frame_count;}
 const fixedFiles={"publication-manifest.json":id(input.publication)};
 for(const [name,pin]of Object.entries(publication.files))fixedFiles[name]={bytes:pin.bytes,sha256:pin.sha256};
 const contract={schema:"heptatorch.wide3870.public48-wide8.application-contract.v1",namespace:ns,source:input.source,Owner_source:native.Owner_source,
 execution_enabled:false,source_preflight_actual_receipt:null,current_runtime_image:null,current_runtime_ELF:null,current_runtime_stack:null,
 native_producer:{namespace:native.namespace,draft_publication:input.native_publication,contract:id(input.native_contract),source_publication:native.source_publication_commit},
 workflow_path:native.workflow_path,
 baseline_commit:native.baseline_commit,upstream_commit:native.upstream_commit,
 native_original_limits:native.limits,source_partition_limits:native.source_partition_limits,source_packing_limits:native.source_packing_limits,
 original_global_source_prediction:native.original_global_source_prediction,
 compiler:native.compiler,qualified_streamed_linker:native.qualified_streamed_linker,qualified_recorded_builder:native.recorded_builder,
 current_native_qualification_transferred:false,old_c55d_or8492_image_reused:false,
 profiles,comparison:basis.comparison,public_fields:basis.native_tensor_fields,archived_reference_fields:basis.original_tensor_fields,
 expected_populations:{per_image:{cases:56,cycles:448,snapshots:10864,fields:130368,frames:43788},both_images:totals,
 independent_native_case_processes:112,runtime_compiler_linker_children:128,separate_fresh_linker_children:8},
 historical_reference:{commit:"7a83af5b59c72345a105bb5794c82289bce93e30",consumer_path:"tests/adam_scalar66_powcompat3811_v1/actual-v1",
 publication:id(input.publication),transport:id(input.transport),archive:publication.archive,index:publication.archive_index,
 original_files:1630,original_bytes:263679133,complete_fixed_files:fixedFiles,
 original_fixed_Torch_full_custody_commit:publication.original_fixed_Torch_full_custody_commit,
 old_historical_consumer_source_publication:publication.source_publication_commit,
 archived_code_executed:false,current_private_custody_reconstructed:false,current_Torch_execution:false},
 historical_four_ULP_differences:id(input.boundary_files["boundaries/four-platform-ULP-differences.json"]),
 option_domain_426:{fixture:id(input.boundary_files["boundaries/option-fixture.json"]),option:280,defaults:146,
 standalone_defaults_not_runtime_export:true,current_runtime_executed:false},
 original_Adam16_gate_unchanged:true,old_Adam16_result_inherited:false,
 basis_resource:id(input.resource),basis_supervisor:id(input.supervisor),
 original_resource_limits:{schema:"heptatorch.f32-triple3410.paired-resource.v1",startup_disk_bytes:8589934592,disk_reserve_bytes:2147483648,
 startup_memory_bytes:3221225472,memory_reserve_bytes:2147483648,group_output_cap_bytes:4294967296,stop_before_group_bytes:3758096384,sample_interval_seconds:2,timeout_seconds:3600},
 effective_resource_child_timeout_seconds:1200,outer_phase_timeout_seconds:1800,
 original_wire_request_response_timeout_seconds:120,original_wire_finish_timeout_seconds:15,
 original_comparator_negative_controls:originalControls,
 context_keys:["GITHUB_REPOSITORY","GITHUB_SHA","GITHUB_REF","GITHUB_RUN_ID","GITHUB_RUN_ATTEMPT","GITHUB_JOB","GITHUB_WORKFLOW_REF"],
 source_contract:id(input.native_contract),original_reference_received:false,
 local_inputs:Object.fromEntries(Object.entries(files).map(([name,raw])=>[name,id(raw)])),
 application_executed:false,compiler_executed:false,linker_executed:false,Torch_executed:false,
 runtime_qualified:false,original14_qualified:false,original35_qualified:false,whole_PyTorch_rewrite_complete:false,
 scope:"SOURCE_ONLY_INACTIVE_COMPLETE48_AND8_ON_BOTH_NEW3870_COLD_IMAGES"};
 files["contract.json"]=encode(contract);
 return{schema:"heptatorch.wide3870.application-source-production.v1",namespace:ns,files,contract,complete_source_derivations:profile.complete_derivations,
 whole_resource_wrapper_derivation:input.resource_wrapper_derivation,complete_small_source_corrections:input.complete_small_source_corrections,
 input_identities:Object.fromEntries(Object.entries(input).filter(([k,v])=>typeof v==="string").map(([k,v])=>[k,id(v)])),
 Python_executed:false,native_executed:false,Torch_executed:false,execution_enabled:false};
}