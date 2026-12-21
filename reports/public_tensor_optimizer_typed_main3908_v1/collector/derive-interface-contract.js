function deriveTypedInterfaceContract(I,U,G){
 const before=I.parent.raw,old=JSON.parse(before),out=JSON.parse(before),checks=[];
 function need(v,m){if(!v)throw Error(m);checks.push({label:m,passed:true,scope:"SOURCE_ONLY"});}
 need(G(before,U)===I.parent.pin.blob_sha&&U.identity(before).sha256===I.parent.pin.sha256,"complete original interface contract");
 out.schema="heptatorch.public.optimizer3924.typed-state.native-interface-contract.v1";
 out.status="SOURCE_ONLY_TYPED3924_PUBLIC_RUNTIME_MODULE_ADAM_STATE";
 out.source_parents={...old.source_parents,public_own3924_interface:I.parent.pin,typed_HIA_SOURCE:I.source_ready_pin,old_Automatic3924_unchanged:true};
 out.candidate_source=I.native_value.candidate_source;
 out.source_population={core_functions:3924,objects:64,all_calls:43729,external_calls:32639,probe_external_calls:32646,changed_units:1,whole_unchanged_units:63};
 out.native_template=I.native_contract;
 out.runtime_source=I.installed["heptatorch/tensors.py"];
 out.installed_package=I.installed;
 out.production_files={};
 for(const row of I.production){need(!Object.hasOwn(out.production_files,row.path),"unique current production path "+row.path);out.production_files[row.path]=row;}
 out.basis_files={...old.basis_files};
 for(const pin of [I.parent.pin]){
  const path=pin.path;need(typeof path==="string"&&!!path,"complete original history path");const {ordinal,offset,...fixed}=pin;
  need(!out.basis_files[path]||out.basis_files[path].blob_sha===fixed.blob_sha,"same original history path");out.basis_files[path]=fixed;
 }
 out.optimizer_sources=Object.fromEntries(Object.entries(old.optimizer_sources).map(([name,row])=>{
  const path=row.path.replace("public_tensor_optimizer_main3908_v1","public_tensor_optimizer_typed_main3908_v1");
  need(!!out.production_files[path],"each exact typed optimizer source "+name);return[name,out.production_files[path]];
 }));
 out.interface_controls=out.production_files["tests/public_tensor_optimizer_typed_main3908_v1/interface_controls.py"];
 out.shared_scenarios=[...old.shared_scenarios,...I.typed_scenarios];
 need(old.shared_scenarios.length===15&&I.typed_scenarios.length===15&&new Set(out.shared_scenarios).size===30,"whole original15 plus distinct typed15 order");
 out.complete_derivation=I.ledger;
 out.actual_gate={...old.actual_gate,shared_reference_cases:30,exact_comparisons:60,original_Owners_per_native_worker:4,state_read_purity_cases:2};
 out.typed_policy={SGD_parameter_dtypes:[0],AdamW_parameter_dtypes:[0,4],moment_dtype:"parameter",scalar_step_dtypes:[0,4],cast_opcode:60018,import_opcode:60202,Python_tensor_arithmetic:false};
 out.current_scope={...old.current_scope,dtype:{SGD:["F32"],AdamW:["F32","F64","mixed F32/F64"]},
  scalar_step:"independent native default0/4; imported Tensor step retains dtype",
  moment_import:"parameter-directed original native60018, exact dtype/width under typed60202",
  supported_shared_scenarios:out.shared_scenarios,
  original15_prefix_unchanged:true,typed15_native_reference_pending:true,
  limitations:["dense CPU F32 SGD; F32/F64 or mixed AdamW parameters and moments, ranks0..4",
   ...old.current_scope.limitations.slice(1)]};
 out.activation={...old.activation,native_contract:I.native_contract,native_job_enabled:false,native_execution_enabled:false,actual_SOURCE_receipt:null,own_native_image:null,old_Automatic3924_snapshot_unchanged:true,actual_same_typed_image_required:true};
 need(out.pinned_Torch_source_tag==="v2.15.0"&&out.pinned_Torch_source_files.length===4,"same complete official four-source policy");
 need(JSON.stringify(out.actual_gate.lowlevel_prerequisite)===JSON.stringify(old.actual_gate.lowlevel_prerequisite),"all old130+2/110/17+2/41/82 low-level gate populations intact");
 need(JSON.stringify(out.immutable_bounds)===JSON.stringify(old.immutable_bounds),"all compiler/Owner/image/stack limits intact");
 need(Object.keys(out.installed_package).length===22,"one complete same-image22 installed package");
 for(const k of ["actual_native_qualified","actual_Module_Torch_qualified","actual_Optimizer_Torch_qualified","old_image_qualification_transferred"])need(out[k]===false,"no transferred qualification "+k);
 const raw=JSON.stringify(out,null,2)+"\n";
 return {schema:"heptatorch.optimizer3924.typed-state.interface-contract-derivation.v1",before:{...I.parent.pin,complete_utf8:before},after:{blob_sha:G(raw,U),...U.identity(raw),complete_utf8:raw},complete_edit:{ordinal:0,offset:0,before,after:raw},complete_checks:checks,checks:checks.length,actual_CPython:false,actual_native:false,actual_Torch:false};
}