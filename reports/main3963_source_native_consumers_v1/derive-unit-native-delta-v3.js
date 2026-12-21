function deriveUnitReconstructionNativeDelta(I,U,G,D) {
 D.check(I.prior_raw,I.prior_pin,"complete historical14-program derivation");D.check(I.insertions_raw,I.insertions_pin,"explicit strict64-unit native insertions");
 const prior=JSON.parse(I.prior_raw),S=JSON.parse(I.insertions_raw),outputs=[];
 for(const name of ["prepare.py","build.py"]){
  const row=prior.programs.find(p=>p.path.endsWith("/"+name)),E=D.editor(row.complete_after,{path:row.path,...row.after});
  if(name==="prepare.py"){
   const before='    aggregate = b"".join(inputs.bind(C.relative(C.ROOT, row["path"]), row)\n                         for row in source["aggregate_parts"])\n    C.need(C.identity(aggregate) == spec["candidate_source"], "entire3963 aggregate bytes")\n';
   const B='    B = inputs.module(HERE / "portable.py", spec["local_inputs"]["portable.py"],\n                      "unified3963_original_portable")\n';
   E.once(B,"","same original portable module is loaded once before reconstruction");
   E.once(before,S.prepare_aggregate,"no aggregate-parts fallback: reconstruct from all physical units and exact plan");
   E.once('        complete_immediate_component_inverse=report["complete_immediate_component_inverse"],',S.prepare_result+'        complete_immediate_component_inverse=report["complete_immediate_component_inverse"],',"full reconstruction association in preparation report");
  }else{
   E.once('"duplicate-unit","swapped-pieces"]','"duplicate-unit","changed-reconstruction"]',"match exact current strict-unit SOURCE refusal names");
   E.once('"all8 original actual source refusals"','"all8 current SOURCE refusals; original ancestor controls remain separately bound"',"distinguish current storage control from unchanged ancestor controls");
   E.once('"complete_immediate_component_inverse","source_interface",','"complete_immediate_component_inverse","source_interface","complete_current_source_reconstruction",',"full prior/fresh reconstruction join");
   const at='    facts = C.decode(inputs.bind(source / "complete-source-facts.json", prepared["complete_source_facts"]))\n';
   E.once(at,S.build_gate+at,"current prepared reconstruction matches exact source result");
  }
  outputs.push(E.finish(row.path));
 }
 return{schema:"heptatorch.unified3963.strict-unit-native-delta.v1",source_only:true,actual_CPython:false,actual_native:false,unchanged_other12_programs:prior.programs.filter(p=>!outputs.some(x=>x.path===p.path)).map(p=>({path:p.path,...p.after})),programs:outputs};
}
