function deriveUnified3963NativeContract(I,U,G,D) {
 for(const [raw,pin,label]of[[I.parent_raw,I.parent_pin,"complete native parent"],[I.source_contract_raw,I.source_contract_pin,"complete new SOURCE contract"],[I.source_checker_raw,I.source_checker_pin,"complete new SOURCE checker"]])D.check(raw,pin,label);
 const before=JSON.parse(I.parent_raw),SC=JSON.parse(I.source_contract_raw),E=D.editor(I.parent_raw,I.parent_pin);
 E.population({"3960":"3963","3988":"3991","3971":"3974","44405":"44529","31812":"31933","3989":"3992","3972":"3975","44413":"44537","31819":"31940"});
 const value=JSON.parse(E.get()),ns="tools/current_runtime/main3908_unified_f64_cumsum_native_v1";
 value.schema="heptatorch.main3908.unified-f64-cumsum-native.v1";value.profile="main3908-unified-f64-cumsum-native-v1";
 value.status="SOURCE_TEMPLATE_OWN3963_IMAGE_REQUIRED";value.source_contract=D.clean(I.source_contract_pin);value.source_checker=D.clean(I.source_checker_pin);
 value.candidate_source=SC.source;value.candidate_manifest=D.clean(SC.manifest);
 value.source_population={...value.source_population,previous_Unified_core_functions:3960,whole_unchanged_units:60,changed_units:4};
 value.source_publication=null;value.native_execution_enabled=false;value.actual_source_qualification=null;value.actual_native_image=null;value.native_qualification=null;
 value.packing_strategy=SC.packing_strategy;
 D.need(I.programs.length===14,"complete original14 local native roles");
 const names=Object.keys(before.local_inputs);
 value.local_inputs={};
 for(const name of names){const p=I.programs.find(p=>p.path===ns+"/"+name);D.need(!!p,"exact new native local role "+name);value.local_inputs[name]={blob_sha:p.blob_sha,bytes:p.bytes,sha256:p.sha256};}
 for(const[role,name]of[["reference","state_copy_reference.py"],["runner","state_copy_join.py"]])value.reference_inputs[role]={path:ns+"/"+name,...value.local_inputs[name]};
 value.parent_SOURCE_publication="c5a60dfa16d0391c753aa29dfc606f6158efb51c";
 value.parent_native_contract={...D.clean(I.parent_pin),source_publication:value.parent_SOURCE_publication,actual_native_qualification_inherited:false};
 value.complete_parent_native_lineage=before.parent_native_contract;
 value.source_interface=SC.source_interface;value.tracked_cumsum_component=SC.tracked_cumsum_component;
 value.complete_source_inverse_layers={immediate_parent_contract:SC.immediate_parent_contract,immediate_parent_checker:SC.immediate_parent_checker,ancestor_model:SC.ancestor_model,ancestor_plan_manifest:SC.ancestor_plan_manifest};
 value.semantics.F64_cumsum_AD="exact new nine-body component with singleton raw-word preservation and both-Saved binary-parent validation; separate actual same-image gate required";
 value.semantics.F32_singleton="axis extent-one backward raw-word correction is explicit; no claim of byte-identical original F32 backward";
 value.scope.F64_cumsum_AD_application_qualification=false;value.scope.F32_singleton_backward_qualified=false;
 value.required_future_native_evidence.push("complete new3963 SOURCE inverse to3960 followed by the entire unchanged3960 checker and3940 inverse","separate fixed-Torch/current-image tracked F64 cumsum and singleton gates, with original30 and declared92 populations kept independent");
 D.need(JSON.stringify(value.regression_population)===JSON.stringify(before.regression_population),"all original55x2/82/Owner/process obligations");
 for(const key of ["tools","original_source_object_stack_limits","native_address_limit","explicit_existing_image16_profile","dependencies","probe","owners_probe"])D.need(JSON.stringify(value[key])===JSON.stringify(before[key]),"exact original hardware/tool/custody limit "+key);
 const after=JSON.stringify(value,null,2)+"\n";E.once(E.get(),after,"complete own3963 source/native contract and unchanged original numerical predicates");
 return E.finish(ns+"/contract.json");
}
