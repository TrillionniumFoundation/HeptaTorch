function reviewOriginal35CoordinatorSources(input,U) {
  const checks=[], observations=[], findings=[];
  function check(value,label,detail=null) {
    const passed=value===true;
    checks.push({ordinal:checks.length,label,passed,detail});
    if(!passed) throw Error("independent original35 source review: "+label);
  }
  const same=(a,b)=>JSON.stringify(a)===JSON.stringify(b);
  function blocks(raw) {
    const matches=Array.from(raw.matchAll(/^(?:def|class) ([A-Za-z_][A-Za-z0-9_]*)[(:]/gm));
    const result={};
    for(let i=0;i<matches.length;i++) {
      const m=matches[i];
      check(!Object.hasOwn(result,m[1]),"unique complete top-level definition "+m[1]);
      result[m[1]]={start:m.index,end:i+1<matches.length?matches[i+1].index:raw.length,
        raw:raw.slice(m.index,i+1<matches.length?matches[i+1].index:raw.length)};
    }
    return result;
  }
  function literal(raw,name) {
    const start=raw.indexOf(name+" = ");
    check(start>=0,"literal exists "+name);
    const tail=raw.slice(start),end=tail.search(/\n\n(?:[A-Z_]+ = |def )/);
    return end<0?tail:tail.slice(0,end);
  }
  let outcome;
  try {
    const S={};
    for(const entry of input.complete_sources) {
      check(typeof entry.name==="string"&&!Object.hasOwn(S,entry.name),"unique complete source "+entry.name);
      check(typeof entry.raw==="string"&&same(U.identity(entry.raw),entry.identity),
        "complete source byte identity "+entry.name);
      S[entry.name]=entry.raw;
    }
    const originalInput=JSON.parse(S["coordinator-input.json"]);
    const declaration=JSON.parse(S["coordinator-derivation.json"]);
    const original=originalInput.complete_original_coordinator,current=S["qualify.py"];
    check(same(U.identity(original),{bytes:120839,sha256:"ad0beeee9884c313db46a089011043e634cc255d06718f6349b3377ecfc98618"}),
      "entire fixed original coordinator, not an inferred baseline");
    check(original===declaration.complete_original_coordinator&&current===declaration.complete_current_coordinator,
      "both complete coordinator bodies bound to author derivation");
    check(originalInput.complete_edit_plan.length===76&&declaration.complete_edits.length===76,"all76 original edits");
    let working=original;
    for(let n=0;n<declaration.complete_edits.length;n++) {
      const e=declaration.complete_edits[n],p=originalInput.complete_edit_plan[n],before=working;
      check(e.ordinal===n&&["label","scope","before","after","count"].every(k=>same(e[k],p[k])),
        "edit plan equals complete record "+n);
      check(same(U.identity(working),e.complete_input),"complete before identity "+n);
      const offsets=e.original_character_offsets;
      check(Array.isArray(offsets)&&offsets.length===e.count&&offsets.every((v,i)=>Number.isSafeInteger(v)&&v>=0&&(i===0||v>=offsets[i-1]+e.before.length)),
        "ordered nonoverlapping original offsets "+n);
      for(const at of offsets) check(working.slice(at,at+e.before.length)===e.before,"exact preimage "+n+"/"+at);
      if(e.scope!==null) {
        const all=Array.from(working.matchAll(/^(?:def|class) ([A-Za-z_][A-Za-z0-9_]*)[(:]/gm));
        const i=all.findIndex(m=>m[1]===e.scope);
        const left=i<0?-1:all[i].index,right=i+1<all.length?all[i+1].index:working.length;
        check(left>=0&&offsets.every(v=>v>=left&&v+e.before.length<=right),"complete declared definition scope "+n);
      }
      for(let i=offsets.length-1;i>=0;i--) {
        const at=offsets[i];working=working.slice(0,at)+e.after+working.slice(at+e.before.length);
      }
      check(same(U.identity(working),e.complete_output),"complete after identity "+n);
      let inverse=working;
      for(let i=offsets.length-1;i>=0;i--) {
        const at=offsets[i]+i*(e.after.length-e.before.length);
        check(inverse.slice(at,at+e.after.length)===e.after,"exact postimage for inverse "+n+"/"+i);
        inverse=inverse.slice(0,at)+e.before+inverse.slice(at+e.after.length);
      }
      check(inverse===before,"whole independent per-edit inverse "+n);
    }
    check(working===current,"all76 edits reproduce entire production coordinator");
    for(let n=declaration.complete_edits.length-1;n>=0;n--) {
      const e=declaration.complete_edits[n];
      for(let i=e.original_character_offsets.length-1;i>=0;i--) {
        const at=e.original_character_offsets[i]+i*(e.after.length-e.before.length);
        check(working.slice(at,at+e.after.length)===e.after,"whole reverse postimage "+n+"/"+i);
        working=working.slice(0,at)+e.before+working.slice(at+e.after.length);
      }
      check(same(U.identity(working),e.complete_input),"whole reverse intermediate "+n);
    }
    check(working===original,"independent entire76-edit inverse restores original120839 bytes");
    const before=blocks(original),after=blocks(current);
    check(same(Object.keys(before),Object.keys(after))&&Object.keys(before).length===23,"same23 complete definitions and order");
    const expectedUnchanged=["require","sha","dump","Inputs","public_f64_arithmetic_observer_binding","same_f64_arithmetic_observer_binding",
      "half_mul_observer_binding","typed_relu_observer_binding","half_addsub_observer_binding","Fixtures","qualify_legacy","qualify_sum32",
      "qualify_logical","execute","observer_intent","check_observer_intent","save_physical_qualification"];
    const unchanged=Object.keys(before).filter(k=>before[k].raw===after[k].raw);
    check(same(unchanged,expectedUnchanged),"exact17 complete unchanged definitions");
    for(const name of expectedUnchanged)check(before[name].raw===after[name].raw,"whole original body preserved "+name);
    check(same(Object.keys(before).filter(k=>before[k].raw!==after[k].raw),
      ["build_binding","cat_source_binding","public_f64_view_binding","runner_command","qualify_resource7","main"]),
      "only six reviewed coordinator definitions change");
    for(const name of ["FORWARD_PROOFS","WHEEL_PROOF","GROUPS","SUITE_TIMEOUT_SECONDS"])
      check(literal(original,name)===literal(current,name),"whole original fixed literal preserved "+name);
    const groupMatch=current.match(/^GROUPS = \(([^\n]*)\)$/m);
    check(groupMatch!==null,"entire single-line original GROUPS tuple boundary");
    const groupText=groupMatch[1];
    const groups=Array.from(groupText.matchAll(/"([A-Za-z0-9_]+)"/g),m=>m[1]);
    const expectedGroups=["bool27","original76","integral24","sum_f32_17","current35","base270","sum32","live32","logical147",
      "resource7","asstrided16","cat4","metadata10","generator131","public_f64_logical192","f64_48","half47","half_logical264",
      "half_transactions12","numeric_predicates","bf16_copy","half_mul","half_neg","half_addsub","wide_neg","half_div",
      "public_f64_arithmetic","same_f64_arithmetic","typed_relu","signbit","typed_index_select","indexed_f32",
      "forward_nograd","join_forward","spatial_forward"];
    check(same(groups,expectedGroups)&&groups.length===35,"exact35 group order");
    const main=after.main.raw;
    const countStart=main.indexOf('"required_cases":'),countEnd=main.indexOf('"required_cases_total":',countStart);
    check(countStart>=0&&countEnd>countStart,"complete original comparison mapping boundaries");
    const caseMap={};
    for(const m of main.slice(countStart,countEnd).matchAll(/"([A-Za-z0-9_]+)":\s*(\d+)/g))caseMap[m[1]]=Number(m[2]);
    const expectedCounts=[27,76,24,17,35,270,32,32,147,7,16,4,10,131,192,48,47,264,12,485,280,312,371,1006,405,1196,2541,5088,776,97,866,331,462,414,344];
    check(Object.keys(caseMap).length===35,"complete exact35 comparison keys");
    for(let i=0;i<groups.length;i++)check(caseMap[groups[i]]===expectedCounts[i],"original required comparisons "+groups[i]);
    check(Object.values(caseMap).reduce((a,b)=>a+b,0)===16365&&main.includes('"required_cases_total": 16365'),"sum16365 unchanged");
    const view=after.public_f64_view_binding.raw;
    check(view.includes("1124")&&view.includes("1175")&&view.includes("188"),"separateF64view1124/1175/188 retained");
    check(view.includes("inputs.candidate_context")&&view.includes("StrictInputs(inputs)"),"view receives complete explicit context and original strict inputs");
    check(main.includes("for name in GROUPS:")&&main.includes("SUITE_TIMEOUT_SECONDS[name]"),"original ordered loop and exact per-suite timeout");
    check(before.execute.raw===after.execute.raw&&before.observer_intent.raw===after.observer_intent.raw&&before.check_observer_intent.raw===after.check_observer_intent.raw,
      "unchanged actual process supervisor and preexecution identity checks");
    check(main.includes('generator.custody(')&&main.includes('generator_custody_error=')&&main.includes('qualified=False'),
      "separate final Generator custody failure cannot report qualification");
    const spec=JSON.parse(S["generator-contract.json"]),common=S["generator-common.py"],controller=S["generator-controller.py"];
    check(spec.native_execution_enabled===false&&spec.actual_source_qualification===null&&spec.future_execution.enabled===false,
      "published Generator native gate remains disabled with null actual qualification");
    check(common.includes("actual_source_gate")&&common.includes('spec["native_execution_enabled"]')&&common.includes("actual_source_qualification"),
      "complete native activation gate still consumed by original common");
    check(controller.includes("C.actual_source_gate(")&&controller.includes("source.verify("),
      "controller reaches source gate and original whole source verification");
    const helper=S["coordinator-generator.py"];
    check(helper.includes('{"qualify": 600, "custody": 600}')&&helper.includes('"original_run_timeout_seconds": 600'),
      "run600 and separate qualify/custody600 bounds are independent");
    check(helper.includes('["actual_preparation_processes"] == 9')&&helper.includes('["original11_compiles_claimed"] == 0')
      &&helper.includes('["original71_processes_claimed"] == 0')&&helper.includes('["original131_qualified"] is False'),
      "nine preparation processes never replace original11/71/131");
    check(helper.includes('counts["cases"] == 131')&&helper.includes('counts["entry_tool_and_probe_processes"] == 71')
      &&helper.includes('counts["dispatcher_probe_processes"] == 31')&&helper.includes('counts["separate_preparation_processes"] == 9'),
      "complete original Generator denominator checks retained");
    check(helper.includes('self.phase_report("run")')&&helper.includes('["complete_original_report"] == report')
      &&helper.includes('["full_readback_required"] is True'),
      "full run phase and original application report are bound before qualification");
    check(helper.includes('saved == phase["complete_result"]')&&helper.includes('counts == saved["complete_original_readback"]'),
      "independent qualify phase full saved object and second complete readback agree");
    check(helper.includes('population == set(report["complete_files"]) | set(report["self_exclusions"])')
      &&helper.includes('before == after and self.inputs.bind(path) == value'),
      "complete Generator census, whole bytes, mode and seven physical fields remain required");
    check(S["oracle.py"].includes("support = runpy.run_path")&&S["oracle-support.py"].includes("    import torch\n")
      &&S["oracle-support.py"].includes("importlib.metadata.distribution"),
      "original oracle imports actual Torch and independently verifies installed provenance");
    observations.push({kind:"SOURCE_ONLY",original_groups:35,original_comparisons:16365,separate_F64_view:1124,separate_F64_sessions:1175,
      Generator:{original_cases:131,original_entry_tool_and_probe_processes:71,dispatcher_probe_processes:31,separate_preparation:9},
      numerical_execution:false,CPython_execution:false,native_execution:false,Torch_execution:false});
    if(input.confirmed_interpreter_blocker_unfixed===true) {
      findings.push({kind:"CONFIRMED_SOURCE_BLOCKER",message:"The original private Torch interpreter route is missing from the isolated Generator run phase; no actual execution is claimed."});
      outcome="HOLD_CONFIRMED_GENERATOR_INTERPRETER_BRIDGE_REQUIRED";
    } else outcome="PASS_COMPLETE_FINITE_COORDINATOR_SOURCE_REVIEW";
  } catch(error) {
    outcome="FAIL_COMPLETE_FINITE_COORDINATOR_SOURCE_REVIEW";
    findings.push({message:String(error),stack:error?.stack??null});
  }
  return {schema:"heptatorch.main3908.original35.independent-source-peer.v1",status:outcome,
    complete_checks:checks,check_count:checks.length,complete_source_read_roster:input.complete_sources.map(x=>({name:x.name,origin:x.origin,identity:x.identity})),
    observations,findings,qualification:"SOURCE_ONLY",CPython_executed:false,native_executed:false,Torch_executed:false,
    actual_outputs_received:false,reference_values_recomputed:false};
}
