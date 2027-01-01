function reviewAdjointSources(current, prior, relationText, hashes) {
 const findings=[];
 function need(ok,label){if(!ok)throw Error(label);findings.push({label,passed:true});}
 need(hashes(current).git_blob_sha==="5c4193154794c53c185761add288c9286d73e189","complete reviewed controller");
 need(hashes(prior).git_blob_sha==="96cddd31ede6423128d57ebd7f547c12f3764861","complete independent original relation");
 need(hashes(relationText).git_blob_sha==="c1e48a338001a5b5b5f719043ce1c87e5de90649","complete published prefix inverse");
 need(current.slice(0,prior.length)===prior && hashes(prior).bytes===29484,"every original 29484 prefix byte retained");
 const relation=JSON.parse(relationText);
 need(relation.whole_before_utf8===prior && relation.whole_after_utf8===current,
      "both complete inverse source endpoints equal independently read files");
 need(prior+relation.appended_complete_utf8===current && current.slice(0,current.length-relation.appended_complete_utf8.length)===prior,
      "complete source forward and inverse replay");
 need(relation.complete_forward===true && relation.complete_inverse===true &&
      relation.original_functions_modified===false && relation.original_model_or_VM_modified===false,
      "prefix relation scope flags agree with actual complete bytes");
 const tail=current.slice(prior.length);
 function body(name,next){
  const start=tail.indexOf("def "+name+"(");need(start>=0,"definition exists "+name);
  const end=next?tail.indexOf("def "+next+"(",start+1):tail.length;need(end>start,"complete boundary "+name);return tail.slice(start,end);
 }
 const prep=body("prepare_current4483","adjoint4483_reduce_actual_result");
 const reduce=body("adjoint4483_reduce_actual_result","normalize_current4483");
 const neg=body("negative_controls_current4483","verify_current4483");
 const verify=body("verify_current4483",null);
 need(prep.includes('enc(request)==enc(CURRENT4483_ADJOINT_ORIGINAL_REQUEST)') &&
      prep.includes('reference=prepare(read,request)'),"all original eight roles and unchanged original prepare are required");
 need(prep.includes('len(current_functions)==len(current_semantic)==4483') &&
      prep.includes('len(reference_functions)==len(reference_semantic)==4470') &&
      prep.includes('len(set(current_functions)-set(reference_functions))==13'),"both full populations and exact thirteen additions");
 need(prep.includes('reference_functions[name]==current_functions[name]==old_spec["functions"][name]["before"]["text"]') &&
      prep.includes('reference_semantic[name]==current_semantic[name]==old_spec["functions"][name]["after"]["text"]'),"both entire baseline and semantic loop bodies compared");
 need(prep.includes('set(cuts)==CURRENT4483_ADJOINT_CUTS') &&
      prep.includes('reference_functions[name]==current_functions[name]'),"all eleven original cutpoint whole bodies explicitly retained");
 need(prep.includes('name in loop_closure or name in cuts') &&
      prep.includes('reference_semantic[name]==current_semantic[name]') &&
      prep.includes('pending.extend(target for target in targets if target not in cuts)'),"complete recursive loop source traversal stops only at explicit cuts");
 need(prep.includes('need(name not in required,') &&
      prep.includes('enc(back)==reference["spec_raw"]'),"changed body exclusion and one-field full spec inverse");
 const assignments=[...reduce.matchAll(/result\["([^"]+)"\]=/g)].map(m=>m[1]);
 need(JSON.stringify(assignments)===JSON.stringify(["runtime","spec"]) &&
      reduce.includes('need(enc(result)==context["reference_result_raw"]'),"exactly two new normalizable identities and full result byte equality");
 need(reduce.includes('current["total_controls"]==1115') &&
      reduce.includes('current["legacy_complete_trace_matches"]==745') &&
      reduce.includes('len(current["mutants"])==5'),"complete original control populations remain required");
 need(neg.includes('negative_controls(context["reference_context"],reference)') &&
      neg.includes('len(original["controls"])==17') &&
      neg.includes('len(rows)==14 and len(rows)==len(current)'),"seventeen original and fourteen actual-field refusals remain required");
 need(verify.includes('need(enc(projected)==enc(historical)') &&
      verify.includes('changes==context["reference_context"]["prior_results"]["only_source_identities_changed"]'),"full historical reduction and both original ordered identity records retained");
 need(verify.includes('full_SOURCE_admission=None,Core_grant=False'),"current verifier issues no Core or SOURCE permission");
 return {status:"PASS_INDEPENDENT_STATIC_SOURCE_RELATION_REVIEW_ONLY",checks:findings,
   Python_executed:false,original_models_executed:false,native_executed:false,
   conclusion:"No new source-identity or result-field normalization bypass identified in the inspected layer.",
   limitations:[
    "The prepared context and read callback must originate from the exact prepare_current4483 invocation; this static review does not authenticate a caller process.",
    "The eleven declared cutpoints retain the original synthetic memory/allocation/scalar contracts; equality is not physical Owner qualification.",
    "Full current model execution, its resource terminal and original complete observations remain separate admission obligations.",
    "These executable review checks assert the explicitly inspected source relations; they do not constitute a general Python control-flow theorem."
   ]};
}
