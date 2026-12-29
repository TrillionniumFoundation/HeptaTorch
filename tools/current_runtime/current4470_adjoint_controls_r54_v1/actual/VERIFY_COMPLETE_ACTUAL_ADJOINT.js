function verifyCurrentAdjointActual(B,E,result,proof,negative,report,request){
 const need=(v,m)=>{if(!v)throw Error(m);},eq=(a,b)=>E(a)===E(b),pin=x=>B.pin(E(x)),ident=x=>({bytes:x.bytes,sha256:x.sha256}),NAME="normalization_cast_add_word_r46_v1";
 const current=result.current,prior=result.prior_e09_current,historical=result.historical_original;
 const fields=["/runtime","/spec","/primitives/"+NAME+"/bytes","/primitives/"+NAME+"/sha256","/primitives/"+NAME+"/whole_utf8"];
 need(eq(result.exact_current_normalized_fields,fields)&&eq(proof.exact_normalized_fields,fields),"exact5 declared normalized fields");
 for(const value of[current,prior,historical,result.normalized_e09_current,result.historical_projection]){
  need(value.status==="PASS_ISOLATED_COMPLEX_VIEW_ADJOINT_SOURCE_MODEL"&&value.total_controls===1115&&value.legacy_complete_trace_matches===745,"all complete original populations");
  need(value.controls.length===1100&&value.failures.length===10&&value.mutants.length===5&&value.mutants.every(v=>v.detected===true),"1100 ordinary/10 failure/5 mutation rows");
  need(value.compiler_executed===false&&value.native_executed===false&&value.original100_qualified===false,"original finite-cut scope");
 }
 need(eq(current.runtime,report.current_model_base)&&eq(current.spec,report.current_spec)&&eq(current.vm,ident(request.inputs.original_vm)),"entire current model input identities");
 need(eq(proof.current_result,pin(current))&&eq(proof.normalized_e09_current_result,pin(prior))&&eq(proof.historical_result,pin(historical)),"all complete result proof pins");
 need(eq(proof.current_model_base,current.runtime)&&eq(proof.current_spec,current.spec)&&eq(proof.current_semantic_runtime,ident(request.inputs.current_semantic_runtime)),"complete source endpoint pins");
 need(eq(result.normalized_e09_current,prior)&&eq(result.historical_projection,historical)&&result.complete_current_to_e09_and_e09_to_historical_equal===true,"entire recorded result relations");
 const restored=JSON.parse(JSON.stringify(current)),changes=[];
 for(const key of["runtime","spec"]){changes.push({path:"/"+key,current:restored[key],prior:prior[key]});restored[key]=prior[key];}
 for(const key of["bytes","sha256","whole_utf8"]){changes.push({path:"/primitives/"+NAME+"/"+key,current:restored.primitives[NAME][key],prior:prior.primitives[NAME][key]});restored.primitives[NAME][key]=prior.primitives[NAME][key];}
 need(eq(restored,prior),"all complete current fields after exactly5 replacements");
 restored.runtime=historical.runtime;restored.spec=historical.spec;
 need(eq(restored,historical),"all complete historical fields after exactly2 replacements");
 const identities=["runtime","spec"].map(key=>({path:"/"+key,before:historical[key],after:prior[key]}));
 need(eq(identities,result.prior_only_source_identities_changed)&&eq(identities,proof.original_historical_identity_changes),"whole prior two-record source identity history");
 need(eq(ident(current.primitives[NAME]),{bytes:2831,sha256:"6b9ebfd965ba73b138628682a1f03d86214962205cf5f382e666097e793f7b50"})&&eq(ident(prior.primitives[NAME]),{bytes:1169,sha256:"c67def37254a857b8ef2fdf918254fd0dc3a7c66e7393a6626ccc4f6b3ab9f03"}),"exact full scalar endpoints");
 for(const[name,p]of Object.entries(current.primitives))need(eq(B.pin(p.whole_utf8),ident(p)),"whole current primitive source "+name);

 const names=["dtype4-cannot-enter-added-complex-arm","dtype4-guard-cannot-add-a-read-effect","dtype4-original-left-right-order","dtype4-original-f64-flags","dtype0-must-take-original-f32-arm","no-hidden-instruction-after-terminal","current-runtime-identity","current-spec-identity","original-vm-identity","primitive-byte-count","primitive-digest","primitive-whole-text","primitive-semantics-must-stay-original","original-control-population","original-full-numeric-row","original-failure-transaction","original-mutant-result"];
 need(negative.status==="PASS_ALL17_RELATION_BOUNDARY_CONTROLS"&&eq(negative.controls.map(v=>v.name),names)&&negative.controls.every(v=>v.rejected===true),"all17 original controls exact order");
 const closure=proof.full_scalar_callee_closure,closed=Object.keys(closure).sort(),closureRows=[];
 need(closed.length===8&&proof.scalar_callee_count===8,"all8 complete recursive scalar bodies");
 for(const name of closed){
  const r=closure[name],body=r.whole_utf8;
  need(eq(B.pin(body),ident(r))&&body.startsWith("fn "+name+"(")&&body.endsWith("\nend\n"),"whole scalar body");
  const calls=[...new Set([...body.matchAll(/\bcall\([^\n]*\) (\{[^\n]*\})/g)].map(m=>JSON.parse(m[1]).function))].sort();
  need(eq(calls,r.callees)&&calls.every(n=>Object.hasOwn(closure,n)),"complete closed scalar call graph");
  closureRows.push({name,body:ident(r),callees:calls});
 }
 const flags=["all_other_complete_result_fields_equal","all_other_cutpoint_bodies_unchanged","both_original_main_loop_baseline_and_semantic_bodies_unchanged","complete_current_spec_forward_inverse","complete_two_loop_inverse_both_orders","full_current_model_base_reconstructs_every4470_semantic_definition","original_model_and_VM_whole_bytes_unchanged","original_e09_to_historical_comparison_still_required"];
 need(flags.every(k=>proof[k]===true)&&proof.full_SOURCE_admission===null&&proof.compiler_executed===false&&proof.native_executed===false,"truthful complete relation boundaries");
 need(report.original_controls===1115&&report.original_legacy_complete_trace_matches===745&&report.original_mutants===5&&report.independent_relation_negatives===17&&report.actual_adjoint_model_reexecuted===true&&report.full_SOURCE_admission===null,"actual diagnostic population");
 return {schema:"r54.c8fd.adjoint-independent-full-result-review.v1",status:"PASS_COMPLETE_DATA_RELATIONS_AND_ORIGINAL_POPULATION_READBACK",current:pin(current),prior:pin(prior),historical:pin(historical),complete_payload:pin(result),complete_relation_proof:pin(proof),all_current_numeric_failure_mutant_and_scope_fields_compared:true,exact_current_changes:changes,exact_prior_identity_records:identities,ordinary_rows:1100,expected_failure_rows:10,original_mutants:5,original_complete_legacy_traces:745,scalar_recursive_closure:closureRows,negative_names:names,full_SOURCE_admission:null};
}