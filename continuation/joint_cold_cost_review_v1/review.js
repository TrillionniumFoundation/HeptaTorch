async function reviewJointCost(IO,H,E) {
  function canonical(v) {
    if(Array.isArray(v)) return v.map(canonical);
    if(v && typeof v==="object") return Object.fromEntries(Object.keys(v).sort().map(k=>[k,canonical(v[k])]));
    return v;
  }
  const encode=v=>JSON.stringify(canonical(v),null,2)+"\n";
  const same=(a,b)=>encode(a)===encode(b);
  const checks=[];
  function need(ok,label,details=null) {
    if(!ok) throw Error(label);
    checks.push({label,pass:true,details});
  }
  function count(s,x) { return s.split(x).length-1; }
  function fn(s,name) {
    const a=s.indexOf("def "+name+"(");
    if(a<0)throw Error("missing function "+name);
    let b=s.indexOf("\ndef ",a+1);
    if(b<0)b=s.indexOf("\nif __name__",a);
    return s.slice(a,b<0?s.length:b);
  }
  function literals(raw,edits,oldKey,newKey,inverse=false) {
    for(const e of inverse?[...edits].reverse():edits) {
      const old=e[inverse?newKey:oldKey],next=e[inverse?oldKey:newKey];
      need(typeof old==="string"&&old.length>0&&typeof next==="string"&&count(raw,old)===1,
           "one complete literal "+checks.length);
      raw=raw.replace(old,next);
    }
    return raw;
  }
  const bodies={},pins={};
  async function read(p) {
    const key=p.path||("git:"+p.blob_sha);
    if(pins[key]) { need(same(pins[key],p),"same complete repeated input "+key);return bodies[key]; }
    const raw=await IO.read(p);
    const id=await H.identity(raw);
    need(same(id,{blob_sha:p.blob_sha,bytes:p.bytes,sha256:p.sha256}),"whole exact three identities "+key);
    pins[key]=p;bodies[key]=raw;return raw;
  }
  need(E.schema==="heptatorch.joint-cold-cost.hosted-review-entry.v1","fixed review schema");
  const W=JSON.parse(await read(E.inputs.workflow_input));
  const CI=JSON.parse(await read(E.inputs.comparison_input));
  const JW=JSON.parse(await read(E.inputs.original_workflow_input));
  const all=[...W.files,...Object.values(E.inputs),...E.payloads,...Object.values(E.call_programs),...E.git_originals];
  const unique=[];
  for(const p of all) {
    const key=p.path||("git:"+p.blob_sha);
    const found=unique.find(x=>(x.path||("git:"+x.blob_sha))===key);
    need(!found||same(found,p),"one immutable input per path "+key);
    if(!found)unique.push(p);
  }
  for(let i=0;i<unique.length;i+=6) {
    const results=await Promise.allSettled(unique.slice(i,i+6).map(read));
    for(const item of results)if(item.status!=="fulfilled")throw item.reason;
  }
  const get=p=>bodies[p.path||("git:"+p.blob_sha)];
  const D=JSON.parse(get(E.inputs.derivation));
  const C=JSON.parse(get(E.inputs.findings));
  const A=get(E.inputs.original_apply),N=get(E.inputs.candidate_apply);
  need(D.edits.length===2,"exact two calculation edits");
  need(literals(A,D.edits,"old","new")===N,"whole original to candidate");
  need(literals(N,D.edits,"old","new",true)===A,"whole candidate to original");
  const oldFunction=fn(A,"calculate"),newFunction=fn(N,"calculate");
  need(oldFunction===get(E.inputs.before_function)&&newFunction===get(E.inputs.after_function),
       "two complete function files");
  need(oldFunction===D.complete_before_function&&newFunction===D.complete_after_function,
       "complete function text inside derivation");
  need(A.replace(oldFunction,"@CALCULATE@")===N.replace(newFunction,"@CALCULATE@"),
       "every byte outside calculate remains original");
  need(count(newFunction,"standalone_parsed_cache = {}")===1
       &&count(newFunction,"standalone_parsed_cache[package] = (standalone[RUNTIME], parsed)")===1
       &&count(newFunction,"cached_raw is independent[package][3][RUNTIME]")===1,
       "one-call cache and actual immutable bytes identity");
  const repeated="        standalone = builder.parse_source(independent[package][3][RUNTIME])";
  const first="        parsed = builder.parse_source(standalone[RUNTIME])";
  need(count(oldFunction,repeated)===1&&count(newFunction,repeated)===0
       &&count(oldFunction,first)===1&&count(newFunction,first)===1,
       "same four first parses and no seven repeated route site");
  const builder=get(E.inputs.original_builder);
  for(const helper of D.original_pure_parser_helpers)
    need(fn(builder,helper.name)===helper.complete_function,"whole original parser helper "+helper.name);
  for(const name of ["verify_candidate","package_inputs","parsed_units","external_calls"])
    need(fn(A,name)===fn(N,name),"whole original control and source boundary "+name);
  const replay=get(E.inputs.comparison_program),parent=get(E.inputs.runner);
  for(const text of [
    "caller.f_code is original_calculate.__code__",
    "data is caller.f_locals[\"independent\"][package][3][M.RUNTIME]",
    "snapshot=copy.deepcopy(result)",
    "identical(row[\"live\"], row[\"snapshot\"])",
    "data = ordinary_read(path, expected, limit)",
    "M.verify_candidate(root, SI, parent, parent_client, candidate, client14, custody)",
    "identical(before[\"calculation\"], after[\"calculation\"])",
    "A.encode(before[\"report\"]) == A.encode(after[\"report\"])",
    "identical(before[\"reads\"], after[\"reads\"])",
    "identical(before[\"custody\"], after[\"custody\"])",
    "M.load_module = original_load",
    "M.calculate = original_calculate"])
    need(replay.includes(text),"complete actual replay mechanism "+text);
  need(!replay.includes("M.main(")&&!parent.includes("candidate_apply.main("),
       "candidate library verification without inherited CLI substitution");
  const cimap=Object.fromEntries(CI.files.map(p=>[p.path,p]));
  const wmap=Object.fromEntries(W.files.map(p=>[p.path,p]));
  need(CI.file_count===111&&CI.python_count===54&&CI.full_file_bytes===5745153,
       "exact independent111/54 byte closure");
  need(W.file_count===126&&W.python_count===65&&W.full_file_bytes===6040676,
       "exact workflow126/65 byte closure");
  for(const I of [CI,W,JW]) {
    const paths=I.files.map(p=>p.path);
    need(same(paths,[...new Set(paths)].sort()),"complete ordered unique closure "+I.schema);
    need(I.files.length===I.file_count&&I.files.filter(p=>p.path.endsWith(".py")).length===I.python_count
         &&I.files.reduce((s,p)=>s+p.bytes,0)===I.full_file_bytes,"full source population "+I.schema);
  }
  for(const p of [...CI.files,...JW.files])need(same(wmap[p.path],p),"all original closures fixed "+p.path);
  for(const p of Object.values(W.programs))need(same(wmap[p.path],p),"whole actual program "+p.path);
  need(same(CI.programs.original_apply,E.inputs.original_apply)
       &&same(CI.programs.candidate_apply,E.inputs.candidate_apply)
       &&same(CI.programs.controls,E.inputs.comparison_program)
       &&same(CI.source_input,JW.core_input),"exact original and candidate program/input wiring");
  const SI=JSON.parse(get(CI.source_input));
  for(const p of SI.fixed_dependencies)need(same(cimap[p.path],p),"all original108 SOURCE inputs "+p.path);

  const wf=get(E.inputs.workflow),oldWF=get(E.inputs.original_workflow);
  need(D.actual_ARM_caller.workflow_literal_template_edits.length===7,"exact seven workflow edits");
  const template=literals(oldWF,D.actual_ARM_caller.workflow_literal_template_edits,"before","after");
  need(template===W.workflow_template&&count(template,"@COST_WORKFLOW_SHA256@")===2,
       "whole fixed workflow template and two input bindings");
  need(template.replaceAll("@COST_WORKFLOW_SHA256@",E.inputs.workflow_input.sha256)===wf,
       "complete actual workflow equals its input-bound template");
  need(literals(template,D.actual_ARM_caller.workflow_literal_template_edits,"before","after",true)===oldWF,
       "complete workflow inverse");
  function step(raw,name) {
    const a=raw.indexOf("      - name: "+name+"\n");
    if(a<0)throw Error("missing step "+name);
    const b=raw.indexOf("      - name: ",a+1);
    return raw.slice(a,b<0?raw.length:b);
  }
  const sourceName="Run full original recovery and four-repair SOURCE composition";
  need(step(oldWF,sourceName)===step(wf,sourceName),"entire original SOURCE execution step unchanged");
  need(step(oldWF,"Allocate fresh same-job evidence scope")===step(wf,"Allocate fresh same-job evidence scope"),
       "entire original physical scope allocation unchanged");
  need(step(oldWF,"Check out fixed versioned source70 and toolchain carrier")===
       step(wf,"Check out fixed versioned source70 and toolchain carrier"),
       "entire original retained carrier checkout unchanged");
  const sparse=[...wf.matchAll(/          sparse-checkout: \|\n((?:            \/[^\n]+\n)+)/g)]
    .map(m=>m[1].trim().split("\n").map(s=>s.trim().slice(1)));
  const expectedCurrent=[...W.files.map(p=>p.path),E.inputs.workflow_input.path,W.workflow_path].sort();
  need(sparse.length===2&&same(sparse[0],expectedCurrent)&&sparse[0].length===128,
       "exact128 current paths no broad historical checkout");
  need(same(sparse[1],W.retained_files.map(p=>p.path).sort())&&sparse[1].length===68,
       "exact original68 retained paths");
  need(wf.includes("runs-on: ubuntu-24.04-arm")&&wf.includes("  joint-source:")
       &&wf.includes("    timeout-minutes: 130")&&!/\n    env:/.test(wf)
       &&!wf.includes("runner.temp"),"one ARM job and valid runner environment scope");
  need(step(wf,sourceName).includes("timeout-minutes: 80")
       &&step(wf,"Compare full original and cached SOURCE verifiers").includes("timeout-minutes: 40")
       &&same(JW.deadlines_seconds,{recovery:2040,apply:600})
       &&W.comparison_seconds===2040,"original phase budgets unchanged and separate fixed comparison");
  need(wf.includes("contents: read")&&!wf.includes("contents: write")
       &&wf.includes("compression-level: 0")&&wf.includes("retention-days: 30")
       &&wf.includes("include-hidden-files: true")
       &&step(wf,"Preserve complete inputs outputs and stopped failures").includes("always()"),
       "read-only job and complete always-retained failures");
  const emitter=get(E.inputs.emitter),oldEmitter=get(D.actual_ARM_caller.emitter_before);
  need(literals(oldEmitter,D.actual_ARM_caller.emitter_complete_literal_edits,"old","new")===emitter,
       "whole emitter three-literal forward");
  need(literals(emitter,D.actual_ARM_caller.emitter_complete_literal_edits,"old","new",true)===oldEmitter,
       "whole emitter three-literal inverse");
  const priority=["cost-summary","cost-original-observation","cost-cached-observation","cost-comparison-report"];
  need(W.console.roles.length===35&&same(W.console.roles.slice(0,4).map(r=>r[0]),priority)
       &&same(W.console.roles.slice(4,23),JW.console.roles),
       "four new complete evidence priorities then original19 in original relative order");
  need(new Set(W.console.roles.map(r=>r[0])).size===35
       &&new Set(W.console.roles.map(r=>r[1])).size===35
       &&W.console.one_shared_budget_bytes===2097152
       &&emitter.includes("E.LIMIT == 2 * 1024 * 1024")
       &&emitter.includes('receipt["partial_JSON_payload_emitted"] is False'),
       "one original2MiB emitter budget no truncated JSON");
  for(const item of [
    "J.run_phase(A, custody, S, R, W, root, argv, output / \"process\", 2040)",
    "source_admission(A, custody, R, S, root, scope, W, JW, public, exe)",
    "R.stopped(A, custody, S, output / \"process\", argv, 2040, phase[\"value\"], {0})",
    "A.same(before, after)",
    "A.same(slots, saved_slots)",
    "A.same(custody.files[path], fact)",
    "bodies[\"original_apply\"] == bodies[\"candidate_apply\"]",
    "A.inventory(directory) == sorted(paths) and len(paths) == 7",
    "report[\"complete_original_source_and_local_replay\"] = False"])
    need(parent.includes(item),"complete actual parent interface "+item);
  need(parent.includes('PUBLIC_FIELDS = ("GITHUB_ACTIONS", "GITHUB_REPOSITORY", "GITHUB_REF", "GITHUB_WORKFLOW"')
       &&parent.includes('public["GITHUB_JOB"] == "joint-source"')
       &&parent.includes('S.source_parent_environment() == dict(PATH=os.defpath, LANG="C.UTF-8", LC_ALL="C.UTF-8", **public)'),
       "same actual job and original BASE3 plus10 public fields");
  const reader=get(W.programs.phase_reader),oldRunner=get(W.programs.original_runner);
  need(fn(oldRunner,"run_phase").includes("S.supervise_parent")
       &&reader.includes("def stopped("),"original full process-tree and stopped-reader mechanisms bound");
  need(C.normal_success_call_graph.combined_normal_success.calculate===28
       &&C.precise_repeated_parser_inputs.bytes_per_calculate===102141164
       &&C.precise_repeated_parser_inputs.total28_calls===102141164*28,
       "exact repeated aggregate-byte arithmetic without elapsed prediction");
  for(const row of C.complete_call_path_evidence) {
    const [owner,name]=row.role.split(".");
    need(fn(get(E.call_programs[owner]),name)===row.complete_function,
         "complete original cost call path "+row.role);
  }
  const actual=JSON.parse(get(E.git_originals.find(p=>p.role==="joint_cold_readback")));
  need(actual.status==="PASS_COMPLETE_CURRENT_CORE_TWO_COLD_STOPPED_READBACK_ONLY"
       &&actual.original_output_file_count===336&&actual.original_output_bytes===172811525,
       "whole original successful cold readback bound");
  const b=actual.complete_cold_builds;
  need(b.length===2&&b.every(x=>Object.keys(x.products).length===56),"both original56 product sets");
  const sizes=b.map(x=>Object.values(x.products).reduce((s,p)=>s+p.bytes,0));
  need(same(sizes,[70043060,70043060]),"all original112 complete product bytes");
  const lower=2*(sizes[0]+sizes[1])+2*actual.original_output_bytes;
  need(lower===625795290&&C.preserved_whole_read_lower_bound.per_read_cold===lower,
       "explicit whole-read lower bound unchanged by candidate");
  need(C.risk_and_limits.no_memory_or_speedup_measurement_yet===true
       &&C.authority.actual_new_CPython===false
       &&D.actual_replay.status==="PENDING_ACTUAL_CPYTHON"
       &&D.authority.actual_CPython_replay===false,
       "hosted source review grants no actual replay or performance result");
  const orderedChecks=[...checks].sort((a,b)=>encode(a)<encode(b)?-1:encode(a)>encode(b)?1:0);
  const orderedPins=Object.keys(pins).sort().map(k=>pins[k]);
  return {
    schema:"heptatorch.joint-cold-cost.complete-hosted-review.v1",
    status:"PASS_COMPLETE_LOCAL_CACHE_AND_ACTUAL_ARM_CALLER_SOURCE_REVIEW_ONLY",
    checks:orderedChecks,checks_passed:checks.length,
    complete_whole_inputs:orderedPins,
    whole_input_files:orderedPins.length,whole_input_bytes:orderedPins.reduce((s,p)=>s+p.bytes,0),
    original_comparison_input_files:111,original_comparison_python_files:54,
    actual_workflow_input_files:126,actual_workflow_python_files:65,
    current_sparse_paths:128,retained_sparse_paths:68,
    original_SOURCE_execution_step_unchanged:true,
    exact_two_local_calculate_edits:true,all_complete_literal_routes_forward_and_inverse:true,
    console_roles:35,console_budget_bytes:2097152,new_summary_observations_and_report_first:true,
    actual_CPython_replay:false,actual_HIA:false,actual_Torch:false,
    native_qualification:false,performance_improvement_measured:false
  };
}
