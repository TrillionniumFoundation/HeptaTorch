/* Whole-file source derivation only. No CPython, tensor math, HIA, or Torch execution. */
async function deriveF64MeanADSuite(I, readWhole, H) {
  const checks = [];
  const same = (a, b) => JSON.stringify(a) === JSON.stringify(b);
  function need(ok, name) { if (!ok) throw new Error(name); checks.push({name, status:"PASS"}); }
  function identity(raw, pin, name) {
    const id = H.identity(raw);
    need(id.blob_sha === pin.blob_sha && id.bytes === pin.bytes && id.sha256 === pin.sha256, name);
    return id;
  }
  function functions(raw) {
    const found = [...raw.matchAll(/^def ([A-Za-z_][A-Za-z_0-9]*)\(/gm)];
    const out = {};
    for (let i=0; i<found.length; i++) {
      need(!(found[i][1] in out), "unique function " + found[i][1]);
      out[found[i][1]] = raw.slice(found[i].index, i+1<found.length ? found[i+1].index : raw.length);
    }
    return out;
  }
  function apply(before, edits, label) {
    let current=before;
    const observed=[];
    for (const e of edits) {
      const start=current.indexOf(e.before);
      need(e.before.length>0 && start>=0 && start===current.lastIndexOf(e.before), label+" unique before "+e.name);
      need(H.utf8(current.slice(0,start)).length===e.offset_in_current_before_bytes, label+" sequential byte offset "+e.name);
      current=current.slice(0,start)+e.after+current.slice(start+e.before.length);
      observed.push(e);
    }
    const after=current;
    for (const e of [...observed].reverse()) {
      const start=current.indexOf(e.after);
      need(e.after.length>0 && start>=0 && start===current.lastIndexOf(e.after), label+" unique inverse "+e.name);
      need(H.utf8(current.slice(0,start)).length===e.offset_in_current_before_bytes, label+" inverse sequential offset "+e.name);
      current=current.slice(0,start)+e.before+current.slice(start+e.after.length);
    }
    need(current===before, label+" whole exact inverse");
    return {before_identity:H.identity(before),after_identity:H.identity(after),before,after,edits,restored:current};
  }
  need(I.schema==="heptatorch.f64.mean-ad.actual-suite-derivation-input.v1", "fixed derivation input schema");
  const suiteBefore=await readWhole(I.original.suite);
  const apiBefore=await readWhole(I.original.api);
  const planBefore=await readWhole(I.original.plan);
  identity(suiteBefore,I.original.suite,"whole original suite three identities");
  identity(apiBefore,I.original.api,"whole original API three identities");
  identity(planBefore,I.original.plan,"whole original plan three identities");
  need(I.edits.suite.length===7 && I.edits.api.length===1,"seven suite and one API exact edits");
  const suite=apply(suiteBefore,I.edits.suite,"suite");
  const api=apply(apiBefore,I.edits.api,"API");
  const oldFunctions=functions(suiteBefore), newFunctions=functions(suite.after);
  const preserved=Object.keys(oldFunctions).filter(x=>x!=="run_suite" && x!=="compare_paired");
  need(preserved.length===14,"fourteen complete original helpers");
  for(const name of preserved) need(oldFunctions[name]===newFunctions[name],"whole original helper unchanged "+name);
  const added=Object.keys(newFunctions).filter(x=>!(x in oldFunctions));
  need(same(added,["ad_input","ad_seed","ad_gradient","ad_result","run_ad_case","run_ad_native_control"]),"six independent actual AD helpers");
  need(apiBefore.slice(apiBefore.indexOf("def torch_api_class"))===api.after.slice(api.after.indexOf("def torch_api_class")),"original complete Torch API factory unchanged");
  need(!api.after.includes("_grad_acquires ="),"original public91 acquisition semantics unchanged");
  need((api.after.match(/_training_f64_graph =/g)||[]).length===1,"only original metadata-based tracked graph flag");
  need(api.after.includes('runtime._exchange_locked([(4, 8, value._handle)])'),"original command4 selector8 wire unchanged");
  const oldPlan=JSON.parse(planBefore), p=I.plan_after;
  need(p.schema==="heptatorch.f64.mean-ad.actual-plan.v1","new independent AD profile schema");
  need(p.paired_case_count===71 && p.retained_noAD_paired_case_count===36 && p.new_AD_paired_case_count===35,"71 equals original36 plus new35");
  need(p.native_only_case_count===14 && p.empty_owner_proofs_per_native===1,"fourteen controls and one unchanged final empty proof");
  need(p.cases.length===71 && p.native_only.length===14,"complete fixed populations");
  need(same(p.cases.slice(0,36),oldPlan.cases),"all36 original noAD forward case objects unchanged");
  const keptNative=oldPlan.native_only.filter(x=>x.kind!=="tracked");
  need(keptNative.length===10 && same(p.native_only.slice(0,10),keptNative),"all10 original nontracked native controls unchanged");
  need(same(p.expected_case_names,p.cases.map(x=>x.name)),"complete paired order");
  need(same(p.expected_native_only_names,p.native_only.map(x=>x.name)),"complete native control order");
  need(new Set([...p.expected_case_names,...p.expected_native_only_names]).size===85,"85 unique names");
  need(p.explicit_profile_migrations.length===2,"two old tracked refusals explicitly migrated");
  for(const m of p.explicit_profile_migrations) {
    need(oldPlan.native_only.some(x=>same(x,m.original_noAD_case)) && m.original_noAD_source_and_artifacts_unchanged===true,"original tracked refusal retained in explicit migration "+m.original_noAD_case.name);
    need(p.cases.some(x=>x.name===m.new_AD_case && x.ad_case===true),"new acceptance has actual case "+m.new_AD_case);
  }
  function count(shape) {
    need(Array.isArray(shape) && shape.every(x=>Number.isSafeInteger(x)&&x>=0),"fixed nonnegative integer shape");
    return shape.reduce((x,y)=>x*y,1);
  }
  for(const c of p.cases.slice(36)) {
    need(c.ad_case===true && c.dtype==="float64" && c.shape.length<=4,"fixed actual F64 AD case domain "+c.name);
    need(/^[0-9a-f]*$/.test(c.input_hex) && c.input_hex.length===count(c.shape)*16,"complete raw input words "+c.name);
    need(c.seeds.length===1 || c.seeds.length===2,"one or two real original backward calls "+c.name);
    for(const s of c.seeds) if(s!==null) need(s.dtype==="float64" && /^[0-9a-f]*$/.test(s.input_hex) && s.input_hex.length===count(s.shape)*16,"complete original seed words "+c.name);
  }
  for(const name of ["ad-three-seed-five","ad-three-seed-negative-five","ad-matrix-six-seed-five","ad-seven-seed-five"]) need(p.cases.some(x=>x.name===name),"actual division-order discriminator "+name);
  need(p.native_only.find(x=>x.kind==="tracked_retain_two").status===7,"unchanged original public57 retain2 status7");
  need(p.comparison.reciprocal_multiplication_not_an_accepted_substitute===true && p.comparison.source_predictions_used_as_oracle===false,"actual fixed Torch division remains the oracle");
  need(p.actual_CPython===false && p.actual_native===false && p.actual_Torch===false,"construction makes no execution claim");
  const planAfter=JSON.stringify(p,null,2)+"\n";
  const plan={before_identity:H.identity(planBefore),after_identity:H.identity(planAfter),before:planBefore,after:planAfter,
    edits:[{name:"explicit independent AD plan retaining every original forward case and nontracked refusal",offset_in_current_before_bytes:0,before:planBefore,after:planAfter}],restored:planBefore};
  identity(suite.after,I.expected_after.suite,"candidate suite expected complete identity");
  identity(api.after,I.expected_after.api,"candidate API expected complete identity");
  identity(planAfter,I.expected_after.plan,"candidate plan expected complete identity");
  return {schema:"heptatorch.f64.mean-ad.complete-actual-suite-forward-inverse.v1",
    status:"PASS_FINITE_SOURCE_DERIVATION_ONLY",
    original:I.original, outputs:{suite,api,plan}, preserved_original_helpers:preserved,
    added_actual_helpers:added, complete_checks:checks, check_count:checks.length,
    actual_CPython:false, actual_native:false, actual_Torch:false, HIA_compiler_executed:false,
    source_predictions_used_as_numerical_oracle:false};
}
