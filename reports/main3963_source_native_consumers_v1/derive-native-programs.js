function deriveUnified3963NativePrograms(I,U,G,D) {
 D.check(I.parent_contract_raw,I.parent_contract_pin,"entire fixed repaired native parent");
 D.check(I.snippets_raw,I.snippets_pin,"native two-layer insertions");
 const parent=JSON.parse(I.parent_contract_raw),S=JSON.parse(I.snippets_raw),NS="tools/current_runtime/main3908_unified_f64_cumsum_native_v1";
 const map={"3960":"3963","3988":"3991","3971":"3974","44405":"44529","31812":"31933","3989":"3992","3972":"3975","44413":"44537","31819":"31940"},out=[];
 const oldCommon=parent.local_inputs["common.py"],common=D.editor(I.bodies["common.py"],oldCommon);
 D.check(I.bodies["common.py"],oldCommon,"common");
 common.population(map);
 common.once("heptatorch.main3908.unified-training-native.v1","heptatorch.main3908.unified-f64-cumsum-native.v1","independent native schema");
 common.once("main3908-unified-training-v1","main3908-unified-f64-cumsum-native-v1","independent native profile");
 common.once("deterministic-adjacent-whole-function-repartition-v1","preserve3960-whole-function-placement-add-three-local-cumsum-helpers-v1","exact unchanged-placement strategy");
 const commonResult=common.finish(NS+"/common.py");out.push(commonResult);
 for(const[name,pin]of Object.entries(parent.local_inputs)){
  if(name==="common.py")continue;
  const raw=I.bodies[name];D.check(raw,pin,"whole native "+name);
  const E=D.editor(raw,pin);
  if(!["cases.json","probe.hepta","portable.py","public.py"].includes(name)){
   E.population(map);
   E.once(oldCommon.sha256,commonResult.after.sha256,"one complete common source identity");
  }
  if(name==="state_copy_join.py")E.once("tools/current_runtime/main3908_unified_training_native_v1/state_copy_reference.py",NS+"/state_copy_reference.py","new fixed reference pathname");
  if(name==="prepare.py"){
   E.once('    manifest_raw = inputs.bind(C.relative(C.ROOT, source["manifest"]["path"]), source["manifest"])',
          '    checker.validate_two_layer_source_report(report,source)\n    manifest_raw = inputs.bind(C.relative(C.ROOT, source["manifest"]["path"]), source["manifest"])',"read complete current and ancestor SOURCE reports");
   E.once('        packing_strategy=source["packing_strategy"], original_compiler_bounds_preserved=True,',
          '        complete_immediate_component_inverse=report["complete_immediate_component_inverse"],\n        complete_parent3960_source_report=report["complete_parent3960_source"]["complete_report_identity"],\n        both_source_inverse_layers_completed=True,\n        packing_strategy=source["packing_strategy"], original_compiler_bounds_preserved=True,',"prepared source binds both exact inverses");
  }
  if(name==="build.py"){
   const prior='    prior = C.decode(inputs.bind(C.relative(C.ROOT, q["complete_source_report"]["path"]),\n';
   E.once(prior,S.build_prefix+prior,"load only fixed exact new SOURCE reader after original early refusals");
   E.once("    for value in (prior, current):\n","    for value in (prior, current):\n"+S.build_report_gate,"entire two-layer report validation");
   E.once('    prepared = C.decode(inputs.bind(source / "source.json"))\n',S.build_join+'    prepared = C.decode(inputs.bind(source / "source.json"))\n',"full prior/fresh SOURCE joins with separate physical custody");
   E.once('    facts = C.decode(inputs.bind(source / "complete-source-facts.json", prepared["complete_source_facts"]))\n',S.prepared_gate+'    facts = C.decode(inputs.bind(source / "complete-source-facts.json", prepared["complete_source_facts"]))\n',"preparation binds current whole reports");
  }
  out.push(E.finish(NS+"/"+name));
 }
 D.need(out.length===14,"all14 original role bodies");
 return {schema:"heptatorch.unified3963.complete-native-program-derivation.v1",source_only:true,actual_Python:false,actual_native:false,actual_Torch:false,programs:out,original_regression_population:parent.regression_population,original_limits:parent.original_source_object_stack_limits};
}
