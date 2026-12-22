function buildDepth3Fixture(base, programs, casePlan, sourceInput, constructionPins) {
 const copy=x=>JSON.parse(JSON.stringify(x)), f=copy(base);
 if(f.schema!=="heptatorch.f64.nested-binary.native-fixture-input.v1")throw Error("Unexpected fixture baseline");
 if(f.case_plan.length!==81||casePlan.case_plan.length!==153)throw Error("Population mismatch");
 if(JSON.stringify(f.case_plan)!==JSON.stringify(casePlan.case_plan.slice(0,81)))throw Error("Original 81 case plan changed");
 const prefix="continuation/f64_nested_binary_depth3_v1/native-qualification-v1/";
 for(const role of ["prepare","build","run","gate"]) {
  const p=programs[role];
  if(!p||p.path!==prefix+role+".py"||!/^[0-9a-f]{40}$/.test(p.blob_sha)||!/^[0-9a-f]{64}$/.test(p.sha256)||!(p.bytes>0))throw Error("Unpinned depth3 program: "+role);
 }
 function selected(name) {
  const rows=constructionPins.filter(p=>p.path===prefix+name);
  if(rows.length!==1)throw Error("Construction pin "+name);return copy(rows[0]);
 }
 f.schema="heptatorch.f64.nested-binary-depth3.native-fixture-input.v1";
 f.programs=copy(programs);
 f.source_constructor=selected("construct-source.js");
 f.source_constructor_input=selected("source-construction-input.json");
 f.source_construction=selected("complete-source-construction-return.json");
 if(JSON.stringify(f.base_source)!==JSON.stringify(sourceInput.base_source)||f.base_SOURCE_snapshot!==sourceInput.base_SOURCE_snapshot)throw Error("Historical SOURCE binding changed");
 f.candidate_component=copy(sourceInput.component);
 f.candidate_units=copy(sourceInput.candidate_units);
 f.case_plan=copy(casePlan.case_plan);
 f.expected_case_names=f.case_plan.map(c=>c.id);
 if(new Set(f.expected_case_names).size!==153)throw Error("Repeated case");
 Object.assign(f.scope,{main_functions:4009,main_calls:45502,main_external_calls:31794,probe_calls:45510,probe_external_calls:31801,binary_depth:3,cases_per_cold_image:153,total_native_case_executions:306,
 original_binary_cases_per_cold_image:81,additional_depth3_numeric_cases_per_cold_image:63,additional_depth3_saved_transaction_cases_per_cold_image:9,
 existing_boundary_case_dispatch:"Original three boundary IDs now build depth3 chain graphs; direct depth4 and unqualified wrapped parent still refuse without owner mutation.",
 analytic_reference:"Explicit dyadic F64 derivatives for chain, shared-intermediate and shared-leaf-diamond depth3 Add/Sub/Mul graphs; exact first and retained second gradients, final Saved consumption, and preexisting-gradient Saved failure rollback; Tensor arithmetic and gradients execute in candidate HIA",
 depth3_backward_cycles:{first_retain:1,second_retain:0,consumed_replay_error:5},
 depth3_saved_preflight:{leaf_depths:[1,2],single_refusal_error:6,batch_good_before_bad_refusal_error:6,all_owner_state_rollback_required:true}});
 return f;
}
