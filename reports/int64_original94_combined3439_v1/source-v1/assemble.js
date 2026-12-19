function assembleOriginal94Combined3439Application(input,commonCold,reference,adapter,runtime,archive,checkBody,readme,gateContractRaw,gateWorkflowRaw,identity){
 const need=(x,m)=>{if(!x)throw Error(m)},encode=x=>JSON.stringify(x,null,2)+"\n";
 const ns="tests/int64_original94_combined3439_v1";
 const gate="tools/current_runtime/retained_bool_ordinary57_int64_affinity_native3439_v1";
 const gc=JSON.parse(gateContractRaw);
 need(gc.candidate.sha256==="9e6dc820385807e5a357a23bd912653a3a339d33c03f1c5529ae83beb2d3cf51"&&gc.functions===3439&&gc.units===62,"exact3439 native source");
 const files={...commonCold.complete_files,...reference.files,
  "adapt.py":adapter.complete_source,"run.py":runtime.complete_run_result.complete_source,
  "stage.py":runtime.complete_stage_source,"qualify.py":runtime.complete_qualify_source,
  "archive.py":archive.complete_current,
  "check.py":checkBody.replace("__COMMON_SHA__",identity(commonCold.complete_files["common.py"]).sha256),
  "README.md":readme};
 const derivations={
  "common.py":commonCold.complete_common_and_cold_reader_generation.complete_common_derivation,
  "complete-cold-reader.py":commonCold.complete_common_and_cold_reader_generation.complete_cold_reader_derivation,
  "cold_binding.py":commonCold.complete_cold_binding_derivation,
  "reference.py":reference.complete_reader_derivation,
  "historical-reference-block.py":reference.complete_reference_block_derivation,
  "adapt.py":adapter.complete_derivation,"run.py":runtime.complete_run_result.complete_derivation,"archive.py":archive};
 for(const [name,d]of Object.entries(derivations))need(d.complete_current===files[name],"whole production derivation "+name);
 const os=input.complete_original_suite;
 const oldPins=Object.fromEntries(Object.entries(os).map(([name,row])=>[name,{bytes:row.bytes,sha256:row.sha256}]));
 const fixture=identity(os["basis-native/cases94-original.json"].content);
 const sourceProvenance={
  schema:"heptatorch.int64-original94-combined3439.complete-source-provenance.v1",
  current_source_publication:"ce82af886ec3a956a7d2eafa6ce824935bd04620",
  native_gate_publication:"7b105ca0e37a90bafe07d4a4aff632b30b747455",
  complete_native_gate_contract:identity(gateContractRaw),complete_inherited_native_workflow:identity(gateWorkflowRaw),
  original_suite_publication:"34da88afacfc5680dc3274f8082edca87be4206a",original_suite_inputs:oldPins,
  original_suite_raw_fixture:fixture,reference_restoration_publication:"30bd71279d376e80333b0fb4d249c74df189a3a1",
  complete_production_derivations:derivations,new_modules:["stage.py","qualify.py","check.py"],
  original_strict_pure_audit_preserved:identity(runtime.complete_original_audit),
  whole_original_pure_source:identity(os["basis-pure/pure.py"].content),
  dynamic_producer_derivation:{native_original:oldPins["basis-native/prepare-v6.py"],strict_original:oldPins["basis-strict/prepare.py"],
   bound_source:gc.candidate,native_identity:"accepted whole same-workspace cold image, determined only at execution",
   actual_output_full_inverse_required:true},
  execution_location:"same-producer-workspace-only",copied_artifact_physical_records_accepted:false,
  original11_reference_provenance_predicates_unchanged:true,original14_tensor_fields_unchanged:true,
  Python_executed:false,native_executed:false,Torch_executed_this_run:false,qualification:"HOLD"};
 files["source-provenance.json"]=encode(sourceProvenance);
 const suiteRow=Object.values(input.complete_reference_sources_and_actual_reports).find(x=>x.path.endsWith("/reference/005.raw"));
 need(suiteRow&&suiteRow.content,"whole fixed suite source");
 const suite=JSON.parse(suiteRow.content);
 const producerInputs=Object.fromEntries(Object.entries(gc.local_inputs).map(([name,pin])=>[gate+"/"+name,pin]));
 producerInputs[gate+"/contract.json"]=identity(gateContractRaw);
 const fixedReference={
  publication:"30bd71279d376e80333b0fb4d249c74df189a3a1",input_prefix:reference.config.input_prefix,
  suite:identity(suiteRow.content),
  actual_matmul_report:{bytes:suite.actual_matmul_report.bytes,sha256:suite.actual_matmul_report.sha256},
  actual_eleven_report:{bytes:suite.actual_eleven_report.bytes,sha256:suite.actual_eleven_report.sha256},
  original_cases92:reference.config.files["reference/025.raw"],complete_custody:reference.config.custody,
  complete_gzip:reference.config.gzip,source_files:26,custody_parts:43,private_files:17467,official_members:12567,
  original_reference_cases:92,Torch_executed_this_run:false};
 const contract={
  schema:"heptatorch.int64-original94-combined3439.native-contract.v1",qualification:"HOLD",
  baseline_commit:"34da88afacfc5680dc3274f8082edca87be4206a",namespace:ns,
  workflow_path:".github/workflows/hia-int64-original94-combined3439.yml",
  source:gc.candidate,source_publication_commit:"ce82af886ec3a956a7d2eafa6ce824935bd04620",
  candidate_native:null,actual_native_run:null,actual_reference_run:null,Torch_executed_this_run:false,
  planned_population:{recipes:94,sides:2,native_processes:190,native_recipe_processes:188,
   prerequisite_factory_processes:2,forward_cases_per_side:80,matmul_refusals_per_side:11,
   factory_only_cases_per_side:1,resource_cases_per_side:2,historical_reference_cases:92,tensor_field_comparisons_per_side:3668},
  execution_location:"same-producer-workspace-only",copied_artifact_physical_records_accepted:false,
  new_compiler_linker_children_in_application_stage:0,workflow_fresh_compiler_linker_children:126,
  native_gate:{publication:"7b105ca0e37a90bafe07d4a4aff632b30b747455",namespace:gate,
   baseline_commit:gc.baseline_commit,upstream_commit:gc.upstream_commit,
   contract:identity(gateContractRaw),inherited_workflow_path:gc.workflow_path,
   inherited_workflow:identity(gateWorkflowRaw),native_functions:3439,units:62,cold_builds:2,
   native_definitions:3467,global_exports:3450,source_external_call_prediction:32129,
   compiler:gc.compiler,linker:gc.linker,limits:gc.limits,source_partition_limits:gc.source_partition_limits,
   Owner_source:gc.Owner_source,original_Owner_source:gc.original_Owner_source},
  producer_inputs:producerInputs,
  original_stage_inputs:{"tools/current_runtime/current_f32_small_reduce_validation_v1/common.py":{
    bytes:9237,sha256:"ba93d9bf7b6fb2699dd38bc47403186ea6221f7a33d23a5f424e2d2069fd2188"}},
  original_suite_root:"tests/int64_matmul3033_v1",original_suite_inputs:oldPins,
  original94_fixture:fixture,fixed_reference:fixedReference,
  budgets:{workflow_timeout_minutes:360,stack_kib:8192,source_phase_seconds:600,cold_binding_seconds:1800,
   reference_restore_seconds:600,original_side_phases:[600,600,600,5400,10800,1800,5400]},
  local_inputs:Object.fromEntries(Object.entries(files).map(([name,raw])=>[name,identity(raw)])),
  required_actual_before_qualification:["whole actual same-workspace source/cold binding","complete historical92 reports and custody",
   "original94 actual native on both current images","unchanged pure94 whole Owner/transport replay for both images",
   "all14 fixed-reference fields and3668 comparisons for each side","every actual child stdout/stderr EOF and process cleanup"],
  scope:{standalone_source_VM_qualification_transferred:false,old_native_qualification_transferred:false,
   current_private_installation_scan:false,UInt64_native_Tensor_or_matmul_claimed:false,
   historical_reference_execution_repeated:false,full_pytorch_rewrite_complete:false}
 };
 files["contract.json"]=encode(contract);
 return{namespace:ns,files,contract,source_provenance:sourceProvenance,
  production_file_count:Object.keys(files).length,production_bytes:Object.values(files).reduce((n,x)=>n+identity(x).bytes,0),
  Python_executed:false,native_executed:false,Torch_executed_this_run:false,qualification:"HOLD"};
}