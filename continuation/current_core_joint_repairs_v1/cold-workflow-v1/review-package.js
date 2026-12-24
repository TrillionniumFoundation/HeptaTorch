async function reviewJointCold(spec, H, IO) {
  function canonical(v) {
    return Array.isArray(v) ? v.map(canonical) : v && typeof v === "object"
      ? Object.fromEntries(Object.keys(v).sort().map(k => [k, canonical(v[k])])) : v;
  }
  const encode=v=>JSON.stringify(canonical(v),null,2)+"\n";
  const same=(a,b)=>encode(a)===encode(b), checks=[], bodies=new Map();
  function check(name,value) {
    if(value!==true) throw Error(name);
    checks.push({name,pass:true});
  }
  async function whole(p) {
    const key=p.path+"@"+p.blob_sha;
    if(!bodies.has(key)) {
      const raw=await IO.read(p);
      check("whole:"+key,same(H.identity(raw),{blob_sha:p.blob_sha,bytes:p.bytes,sha256:p.sha256}));
      bodies.set(key,{pin:p,raw});
    }
    return bodies.get(key).raw;
  }
  function fn(raw,name) {
    const start=raw.indexOf("def "+name+"("),next=raw.indexOf("\ndef ",start+1);
    check("function:"+name,start>=0);
    const end=next<0?raw.indexOf('\nif __name__',start):next;
    return raw.slice(start,end<0?raw.length:end);
  }
  async function route(x,label) {
    const before=await whole(x.before),after=await whole(x.after);
    if(x.complete_before)check(label+":complete-before",x.complete_before===before);
    if(x.complete_after)check(label+":complete-after",x.complete_after===after);
    let s=before;
    for(const[i,e]of x.edits.entries()){
      check(label+":forward:"+i,e.count===1&&s.split(e.before).length===2);
      s=s.replace(e.before,e.after);
    }
    check(label+":forward-complete",s===after);
    for(let i=x.edits.length-1;i>=0;i--){
      const e=x.edits[i];check(label+":inverse:"+i,s.split(e.after).length===2);s=s.replace(e.after,e.before);
    }
    check(label+":inverse-complete",s===before);
    for(const row of x.unchanged_functions||[])
      check(label+":original-whole-function:"+row.name,
        fn(before,row.name)===row.complete_source&&fn(after,row.name)===row.complete_source);
    return {before,after};
  }
  const raw={},v={};
  for(const name of Object.keys(spec.pins).sort()){
    raw[name]=await whole(spec.pins[name]);
    v[name]=spec.pins[name].path.endsWith(".json")?JSON.parse(raw[name]):raw[name];
  }
  const W=v.workflow_input,J=v.cold_input,I=v.source_input,D=v.derivation;
  check("same-frozen-source",same(W.core_program,spec.pins.source_apply)&&same(W.core_input,spec.pins.source_input)
      &&same(J.source_input,spec.pins.source_input)&&same(J.programs.apply,spec.pins.source_apply));
  check("source-identity-not-rewritten",same(W.core_program,v.source_workflow_input.core_program)
      &&same(W.core_input,v.source_workflow_input.core_input));
  const declared=new Map();
  for(const p of W.files){
    check("unique-fixed-file:"+p.path,!declared.has(p.path)&&same(Object.keys(p).sort(),["blob_sha","bytes","path","sha256"])
      &&Number.isSafeInteger(p.bytes)&&p.bytes>=0);
    declared.set(p.path,p);await whole(p);
  }
  check("whole-runtime-counts",W.file_count===W.files.length&&W.python_count===W.files.filter(p=>p.path.endsWith(".py")).length
    &&W.full_file_bytes===W.files.reduce((n,p)=>n+p.bytes,0));
  check("Python-path-order",same(W.files.map(p=>p.path),W.files.map(p=>p.path).sort()));
  check("cold-path-order",same(J.files.map(p=>p.path),J.files.map(p=>p.path).sort()));
  check("cold-whole-counts",J.file_count===J.files.length&&J.python_count===J.files.filter(p=>p.path.endsWith(".py")).length
    &&J.full_file_bytes===J.files.reduce((n,p)=>n+p.bytes,0));
  for(const p of J.files)check("cold-dependency:"+p.path,same(p,declared.get(p.path)));
  for(const p of I.fixed_dependencies)check("joint-source-dependency:"+p.path,same(p,declared.get(p.path)));
  for(const [role,p]of Object.entries(W.programs))check("program:"+role,same(p,declared.get(p.path)));
  for(const p of [W.cold_input,W.core_input])check("complete-input:"+p.path,same(p,declared.get(p.path)));
  check("cold-input-programs",same(J.programs.cold,W.programs.cold)&&same(J.programs.supervisor,W.programs.supervisor));
  check("original-process-boundaries",same(W.programs.outer,v.source_workflow_input.programs.outer)
    &&same(W.programs.supervisor,v.source_workflow_input.programs.supervisor)
    &&same(W.programs.phase_reader,v.source_workflow_input.programs.phase_reader));
  check("exact-four-units",same(J.changed_owner_units,["scan3920v1_01","scan3920v1_08","scan3920v1_13","owners"])
    &&same(J.changed_owner_units,I.changed_owner_units)&&J.unchanged_object_count===48);
  check("exact-53-56-two",J.cold_count===2&&J.processes_each===53&&J.products_each===56&&J.builder_seconds===330
    &&J.external_source_call_sites===22177&&J.numeric_qualification===false);
  check("fixed-original-recovery",same(W.recovery_input,v.source_workflow_input.recovery_input)
    &&same(W.recovery_program_files,v.source_workflow_input.recovery_program_files)
    &&same(W.recovery_programs,v.source_workflow_input.recovery_programs)
    &&same(W.retained_files,v.source_workflow_input.retained_files)
    &&W.retained_commit===v.source_workflow_input.retained_commit&&W.retained_tree===v.source_workflow_input.retained_tree);
  const cold=await route(D.cold,"cold"),runner=await route(D.runner,"runner");
  await route(D.emitter,"emitter");
  check("all14-original-limits",Object.keys(D.preserved.full_original_14_limits).length===14
    &&D.preserved.full_original_14_limits.instructions===8192&&D.preserved.original_tool_seconds===120);
  check("actual-physical-RELA",[
    'if h[1] == 4:', 'h[9] == 24 and h[5] % 24 == 0', 'relocations += h[5] // 24',
    'relocations == source_report["external_source_call_sites"] == 22177',
    'if name not in source_report["changed_owner_units"]:', 'C["products"][name + ".o"]',
    'A.need(len(unchanged_objects) == 48',
    'A.need(len(products) == 56', 'len(B["processes"]) == 53',
    'b"HIACGS01" + struct.pack("<3Q", 52, 4, 0) + b"step"'
  ].every(t=>cold.after.includes(t)));
  check("two-complete-product-compares",cold.after.includes('for name in cold[0]["products"]:')
    &&cold.after.includes('A.need(left == right, "two complete independent cold products differ")')
    &&cold.after.includes('A.need(A.same(cold[0]["stack"], cold[1]["stack"])'));
  check("complete-current-source-repeated",fn(cold.before,"source_state")===fn(cold.after,"source_state")
    &&cold.after.includes('verified_again = A.verify_candidate(')
    &&fn(runner.before,"read_source")===fn(runner.after,"read_source"));
  const reader=fn(runner.after,"read_cold");
  check("stopped-cold-uses-original-whole-checkers",[
    'Q.source_state(A, custody, root, I, scope / "repair")',
    'R.stopped(A, custody, T, location / "supervisor", argv, 330,',
    'observed = Q.verify_cold(A, custody, C, candidate, location / "native", source)',
    'A.same(observed, saved)',
    'set(builds[0]["products"]) == set(builds[1]["products"])',
    'A.inventory(directory) == sorted([*before["files"], "REPORT.json"])',
    'A.same(custody.files[name], fact)',
    'original_report=complete["fact"]',
    'actual_physical_relocations_each=22177'
  ].every(t=>reader.includes(t)));
  check("both-build-stdout-mirrors-preserved",reader.includes('supervisor/supervisor-mirror.stdout')
    &&reader.includes('mirror == custody.read(location / "supervisor/runner.stdout"'));
  check("original-cold-process-and-EOF-code-preserved",fn(cold.before,"run_process")===fn(cold.after,"run_process"));
  check("no-Torch-or-native-application",W.compilation_only===true&&W.source_execution_only===false
    &&W.scope.native_HIA_application_execution===false&&W.scope.Torch_execution===false
    &&W.scope.native_numeric_qualification===false&&W.scope.full_PyTorch_qualification===false
    &&runner.after.includes('"actual_Torch": true')===false);
  check("bounded-original-stage-deadlines",same(W.deadlines_seconds,{recovery:2040,apply:600,cold:2040})
    &&runner.after.includes('report["phase_intents"]["cold"] = dict(argv=argv, seconds=2040')
    &&cold.after.includes('directory / "supervisor", 330,'));
  check("exact-three-phase-contract",runner.after.includes('{"recovery", "apply", "cold"}')
    &&runner.after.includes('for name in ("recovery", "apply", "cold"):'));
  check("repeat-entire-after-stop-readbacks",runner.after.includes('A.same(read_cold(A, custody, R, root, scope, W, I, exe), frozen_cold)')
    &&runner.after.includes('A.same(read_source(A, custody, R, root, scope, W, I), frozen)'));
  check("failure-revokes-complete-cold",runner.after.includes('report["complete_same_job_two_cold"] = False')
    &&runner.after.includes('report["physical_relocation_verification"] = False')
    &&cold.after.includes('report["complete_same_job_two_cold"] = False'));
  check("input-construction-complete",same(D.workflow_input.complete_before,v.source_workflow_input)
    &&same(D.workflow_input.complete_after,W)&&same(D.cold_input,spec.pins.cold_input));
  const lists=[];
  for(const m of raw.workflow.matchAll(/          sparse-checkout: \|\n((?:            \/[^\n]+\n)+)/g))
    lists.push(m[1].trimEnd().split("\n").map(s=>s.trim().slice(1)));
  const current=[...W.files.map(p=>p.path),spec.pins.workflow_input.path,spec.pins.workflow.path].sort();
  const retained=W.retained_files.map(p=>p.path).sort();
  check("exact-two-sparse-checkouts",lists.length===2&&same(lists,[current,retained])&&current.length===123&&retained.length===68);
  let constructed=raw.source_workflow;
  for(const e of D.workflow.global_replacements){
    const a=e[0]||e.before,b=e[1]||e.after;
    check("workflow-global-literal:"+a,constructed.includes(a));constructed=constructed.split(a).join(b);
  }
  const trigger="      - '.github/workflows/hia-current-core-joint-two-cold.yml'";
  constructed=constructed.replace(trigger,D.workflow.added_trigger_paths.map(p=>"      - '"+p+"'").join("\n")+"\n"+trigger);
  let index=0;
  constructed=constructed.replace(/          sparse-checkout: \|\n(?:            \/[^\n]+\n)+/g,
    ()=>"          sparse-checkout: |\n"+[current,retained][index++].map(p=>"            /"+p+"\n").join(""));
  check("entire-workflow-reconstructed",constructed===raw.workflow&&index===2);
  check("one-x86-job-no-new-schedule",raw.workflow.includes("  joint-cold:\n")
    &&raw.workflow.includes("runs-on: ubuntu-24.04\n")
    &&(raw.workflow.match(/    runs-on:/g)||[]).length===1
    &&!raw.workflow.includes("runner.temp")&&!raw.workflow.includes("schedule:"));
  check("two-current-input-SHAs",raw.workflow.split(spec.pins.workflow_input.sha256).length===3);
  check("whole-artifact-and-no-credential-retention",raw.workflow.includes("contents: read")
    &&raw.workflow.includes("persist-credentials: false")&&raw.workflow.includes("include-hidden-files: true")
    &&raw.workflow.includes("always() && steps.scope.outcome == 'success'"));
  check("32-roles-one-original-budget",W.console.roles.length===32&&new Set(W.console.roles.map(r=>r[0])).size===32
    &&new Set(W.console.roles.map(r=>r[1])).size===32&&W.console.one_shared_budget_bytes===2097152
    &&raw.emitter.includes("E.LIMIT == 2 * 1024 * 1024")&&raw.emitter.includes("len(roles) == 32"));
  check("early-cold-failure-evidence",W.console.roles.findIndex(r=>r[0]==="cold-report")<W.console.roles.findIndex(r=>r[0]==="core-source-report"));
  check("actual-execution-remains-pending",D.authority.actual_HIA_compilation===false
    &&D.authority.actual_HIA_execution===false&&D.authority.actual_Torch===false);
  const pins=[...bodies.values()].map(x=>x.pin).sort((a,b)=>a.path<b.path?-1:a.path>b.path?1:a.blob_sha.localeCompare(b.blob_sha));
  return {schema:"heptatorch.current-core.joint-repairs.cold-hosted-review.v1",
    status:"PASS_COMPLETE_JOINT_COLD_CONSTRUCTION_ONLY",check_count:checks.length,
    whole_read_count:pins.length,whole_read_bytes:pins.reduce((n,p)=>n+p.bytes,0),pins,checks,
    runtime_files:W.file_count,runtime_Python:W.python_count,runtime_bytes:W.full_file_bytes,
    current_sparse_count:current.length,retained_sparse_count:retained.length,
    actual_CPython:false,actual_HIA_compilation:false,actual_HIA_execution:false,actual_Torch:false,
    physical_relocation_verification:false,native_numeric_qualification:false,full_PyTorch_qualification:false};
}

