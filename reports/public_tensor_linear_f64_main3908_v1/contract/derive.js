function deriveLinearF64PublicContract(I){
"use strict";
const copy=x=>JSON.parse(JSON.stringify(x)),pin=x=>({blob_sha:x.blob_sha,bytes:x.bytes,sha256:x.sha256});
const old=I.parent, C=copy(old), base="tools/public_tensor_linear_f64_main3908_v1",
 tests="tests/public_tensor_linear_f64_main3908_v1", source="tools/current_runtime/main3908_linear_f64_source_v1",
 native="tools/current_runtime/main3908_linear_f64_native_v1";
const map={runtime:"heptatorch/tensors.py",nn:"heptatorch/nn.py",initialization:"heptatorch/_initialization.py",
 admission:"heptatorch/_linear_f64_admit.py",joint_source_spec:"heptatorch/profiles/linear-f64-source-spec.json",
 joint_runtime_profile:"heptatorch/profiles/linear-f64-runtime.json",
 native_source_contract:"heptatorch/profiles/linear-f64-native-source-contract.json"};
const aliases={joint_source_spec:"spec",joint_runtime_profile:"inactive_profile",native_source_contract:"native_contract"};
C.schema="heptatorch.linear-f64.source-component-contract.v1";
C.status="SOURCE_ONLY_OWN3940_FLOAT64_LINEAR_ACTUAL_PENDING";
C.parent_Linear_publication="297d0433dd21be05cdb374dd7c802938ab8bd50b";
C.HIA_source_publication=null;C.HIA_source_publication_pending=true;
C.candidate_HIA_source=copy(I.source.source);C.candidate_source=copy(I.source.source);
C.HIA_full_plan={storage:"four-ordered-complete-text-parts",...copy(I.plan_manifest)};
C.complete_inputs={};C.production_files={};C.installed_package={};
for(const [role,row]of Object.entries(old.complete_inputs)){
 if(row.path.includes("/package/")){
  const original=row.path.split("/package/")[1],relative=map[role]||original,
   chosen=I.public[aliases[role]||role]||row;
  const value={path:base+"/package/"+relative,...pin(chosen)};
  C.complete_inputs[role]=value;C.production_files[value.path]=pin(value);
  C.installed_package[relative]=pin(value);
 }
}
const rolemap={"common.py":"common","install.py":"installer","backends.py":"backends",
 "scenarios.py":"scenarios","regression.py":"regression","worker.py":"worker",
 "run.py":"runner","readback.py":"reader","reader_controls.py":"reader_controls","source_controls.py":"controls"};
for(const row of I.consumer_roster){
 const role=rolemap[row.name];if(!role)throw Error("unknown consumer");
 C.complete_inputs[role]={path:row.path,...pin(row)};C.production_files[row.path]=pin(row);
}
C.complete_inputs.source_checker={path:tests+"/check_source.py",...pin(I.checker)};
C.production_files[tests+"/check_source.py"]=pin(I.checker);
C.basis_files=copy(old.basis_files);
function basis(role,row){C.complete_inputs[role]=copy(row);C.basis_files[row.path]=pin(row);}
basis("parent_runtime",old.complete_inputs.runtime);
basis("parent_nn",old.complete_inputs.nn);
basis("parent_initialization",old.complete_inputs.initialization);
basis("parent_scenarios",old.complete_inputs.scenarios);
basis("parent_contract",{path:"tools/public_tensor_linear_main3908_v1/contract.json",...I.parent_contract});
for(const role of ["original_module_cases","original_module_backends","original_module_common",
 "original_wire","optimizer_public_map","pinned_torch_sources"])
 basis(role,old.complete_inputs[role]);
function evidence(role,name,value){const row={path:base+"/"+name,...pin(value)};
 C.complete_inputs[role]=row;C.production_files[row.path]=pin(row);}
evidence("public_derivation","complete-public-derivation.json",I.public_derivation);
evidence("consumer_derivation","complete-consumer-derivation.json",I.consumer_derivation);
evidence("native_derivation","complete-native-derivation.json",I.native_derivation);
evidence("F64_scenarios","f64-scenario-suffix.py",I.scenario_suffix);
basis("HIA_source_contract",{path:source+"/contract.json",...pin(I.source_contract)});
basis("HIA_plan_manifest",{path:source+"/complete-plan.manifest.json",...pin(I.plan_manifest)});
C.original_Module_case_count=27;C.original_Linear_case_count=17;C.new_F64_case_count=26;
C.new_shared_case_count=43;C.total_shared_case_count=70;C.eventual_native_Torch_comparisons=140;
C.new_F64_cases=copy(I.new_cases);C.new_shared_cases=old.new_shared_cases.concat(I.new_cases);
C.shared_scenarios=old.shared_scenarios.concat(I.new_cases);
C.new_native_refusals={"f64-uniform-grad-refusal":[5],"f64-saved-version-refusal":[6],
 "f64-wrong-dtype":[7],"f64-wrong-shape":[2]};
C.source_checks={original_complete_Module_and_Parameter_bodies:"unchanged",
 original_F32_runtime:"Only _load/linear/_retain_grad/_uniform and Tensor.__init__ plus one separate _linear_f64 slot differ; exact full derivation and old bodies retained.",
 original_F32_cases:"All17 complete old scenario bytes are an unchanged prefix; original27 Module source is unchanged.",
 genuine_binary64_forward:"Original mul64/add64 matmul; own63291 bias add64, no binary32 staging arithmetic.",
 genuine_binary64_uniform:"Original 64-bit CPU Generator draws,53-bit uniform and native FMA64; no Python random or Tensor arithmetic.",
 SOURCE_checker:"isolated CPython3.12 -I -S -B; compiles complete files and actual extracted controls without constructing an Owner.",
 complete_public_derivation:copy(I.public_derivation),complete_consumer_derivation:copy(I.consumer_derivation),
 complete_native_derivation:copy(I.native_derivation),complete_core_functions:3940,complete_native_definitions:3968,
 complete_new_or_changed_functions:27,changed_units:6,whole_unchanged_units:58,
 source_graph_checker:copy(I.source_checker),named_saved_reader_controls:copy(old.source_checks.named_saved_reader_controls),
 input_weight_bias_requires_grad_after_forward:"Original terminal accumulation current requires_grad guard inspected; exact native/Torch scenarios remain pending.",
 new_bias_node_limit:16777216,old_binary_validator_limit:256,old_binary_validator_unchanged:true};
C.public_interfaces.Linear={device:"cpu",dtype:["float32","float64"],ranks:[1,2,3,4],
 forward:"original public15 dispatches dtype4 to own native binary64 affine; original F32 body is preserved under exact alias",
 backward:"captured input/weight edges plus own63291 vector-leaf bias; current leaf requires_grad is checked at terminal accumulation",
 initialization:"native68; native 53-bit binary64 draw/FMA64 or unchanged F32 path; weight before bias",
 arbitrary_F64_DAG_qualified:false,multilayer_F64_qualified:false,Float16_BFloat16:"future genuine typed native kernels required"};
C.public_interfaces.uniform_.dtype=["float32","float64"];
C.public_interfaces.uniform_.equal_bounds="nonempty consumes the original dtype-specific draw per element; binary64 uses two original32-bit draws";
C.public_interfaces.uniform_.binary64_random_bits=53;
C.public_interfaces.empty.actual_typed_qualification=false;
C.required_joint_image_integration.current_component_admission=
 "Complete own3940 Runtime/spec/admitter/installer binding; activation/image remain null until a real complete new low-level gate is admitted.";
C.required_joint_image_integration.next=
 "Execute own3940 SOURCE/cold/native/ELF/stack/Owner/reference gates, then original dtype installation and this installer; execute two native70 workers and one pinned-reference70 worker.";
C.required_joint_image_integration.must_retain=[
 "all27 original Module and17 original F32 Linear cases","all26 new complete F64 cases",
 "two native executions and140 whole exact comparisons","pinned actual Torch2.15.0+cpu and all11 provenance checks",
 "original supervised process tree and strict empty stderr","complete raw Owner request/response journals",
 "initial exact empty bootstrap only","all new own3940 source/cold/native/ELF/stack gates",
 "same Generator66 release and whole63 state payload","full original optimizer modules remain separately qualified"];
C.required_joint_image_integration.optimizer_training_collector=
 "The unchanged eleven original F32 optimizer modules are source-bound to this Runtime. Separate optimizer collectors remain required; this70-case HTORCH03 reader does not grant optimizer qualification.";
C.actual_qualification={CPython_SOURCE:"PENDING",native_Linear_Generator:"PENDING",
 pinned_Torch70:"PENDING",joint_optimizer_training:"PENDING",complete_PyTorch_API:false,native_execution:false,
 joint_image_installation:"SOURCE_IMPLEMENTED_ACTUAL_PENDING",optimizer_collector:"SEPARATE_SCOPE_PENDING",
 arbitrary_F64_DAG:"PENDING_SEPARATE_SUCCESSOR",Float16_BFloat16:"PENDING"};
C.native_template={path:native+"/contract.json",...pin(I.public.native_contract)};
C.runtime_source=copy(C.complete_inputs.runtime);
C.source_binding={Runtime:copy(C.complete_inputs.runtime),source_spec:copy(C.complete_inputs.joint_source_spec),
 inactive_profile:copy(C.complete_inputs.joint_runtime_profile),admitter:copy(C.complete_inputs.admission),
 source_native_contract:copy(C.complete_inputs.native_source_contract),
 optimizer_public_map:copy(old.complete_inputs.optimizer_public_map),complete_optimizer_modules:11,
 installed_package_files:23,actual_image_qualification:null};
C.actual_gate={...copy(old.actual_gate),shared_reference_cases:70,exact_comparisons:140,
 lowlevel_prerequisite:"Own3940 complete immutable gate with130 cold products,2 probe products,110 cases,17 owned cases,82 fixed references and unchanged ELF/stack limits; no parent image transfer.",
 original_Module_cases:27,original_F32_Linear_Generator_cases:17,new_F64_Linear_Generator_cases:26,
 new_Linear_Generator_cases:43,explicit_native_refusal_cases:6,
 optimizer_joint_training_qualified:false,arbitrary_F64_DAG_qualified:false,
 new_source_population:copy(I.source.complete_counts),qualification_only_external_calls:32765,
 strict_external_calls:32768,new_bias_node_element_work_limit:16777216};
C.current_scope={CPU:true,Linear_F32_ranks:[1,2,3,4],Linear_F64_ranks:[1,2,3,4],
 F64_AD:"original admissible matmul/unary suffix, own63291 vector-leaf bias; arbitrary DAG and chainedLinear are separate future work",
 captured_edges_and_current_leaf_requirements:"kept distinct; input/weight/bias after-forward toggles are mandatory actual cases",
 state_loading:"all original27 scenario bodies retained",Generator_same_Runtime:true,public_byte_state:true,
 ByteTensor_state_interface:false,typed_uniform_native_kernel:"F64 SOURCE_IMPLEMENTED_ACTUAL_PENDING",
 typed_Linear_native_kernel:"F64 SOURCE_IMPLEMENTED_ACTUAL_PENDING",
 F16_BF16:"PENDING_GENUINE_NATIVE_IMPLEMENTATION",native_qualification:false,global_qualification:false};
C.preserved_source_discoveries={...copy(old.preserved_source_discoveries),F64:copy(I.histories)};
if(Object.keys(C.installed_package).length!==23||C.shared_scenarios.length!==70||
 new Set(C.shared_scenarios).size!==70||C.native_execution_enabled!==false)throw Error("contract population");
return C;
}