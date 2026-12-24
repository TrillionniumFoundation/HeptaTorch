/* Whole-byte hosted derivation review. This does not execute Python or HIA. */
async function runBackwardInputsColdReview(IO, H) {
  const D_PIN = {"path":"continuation/public_backward_inputs_v1/cold-workflow-v1/complete-derivation.json","blob_sha":"c845c618c2a7f47483dc3156fc88e560b82747ca","bytes":232260,"sha256":"05084314eed0b200ed9090cd6c112c638d6af614e25ca906edf2ce1ff922a94f"};
  const findings = [], readFacts = new Map(), cache = new Map();
  const canonical = x => Array.isArray(x) ? x.map(canonical) : x && typeof x === "object" ?
    Object.fromEntries(Object.keys(x).sort().map(k => [k, canonical(x[k])])) : x;
  const same = (a,b) => JSON.stringify(canonical(a)) === JSON.stringify(canonical(b));
  const check = (name, value) => { if (value !== true) throw Error(name); findings.push({name,pass:true}); };
  const identity = p => ({blob_sha:p.blob_sha,bytes:p.bytes,sha256:p.sha256});
  async function read(p) {
    const key = p.path + "\0" + p.blob_sha;
    if (cache.has(key)) return cache.get(key);
    const raw = await IO.read(p); check("whole identity: "+p.path,same(H.identity(raw),identity(p)));
    readFacts.set(key,{path:p.path,...H.identity(raw)}); cache.set(key,raw); return raw;
  }
  function functions(raw) {
    const matches = [...raw.matchAll(/^(?:def|class) ([A-Za-z_][A-Za-z_0-9]*)[(:]/gm)], out={};
    for (let i=0;i<matches.length;i++) {
      let end = i+1<matches.length?matches[i+1].index:raw.length;
      const main=raw.indexOf('\nif __name__ == "__main__":',matches[i].index);
      if(main>=0 && main<end)end=main;
      out[matches[i][1]]=raw.slice(matches[i].index,end);
    } return out;
  }
  const D = JSON.parse(await read(D_PIN)), routeRaw={};
  for (const r of D.program_routes) {
    const before=await read(r.before), after=await read(r.after);
    let forward=before;
    for (const [i,e] of r.complete_function_and_prefix_edits.entries()) {
      check(r.role+" complete edit "+i,typeof e.old==="string" && e.old.length>0 && typeof e.new==="string" &&
        e.new.length>0 && e.old!==e.new && e.count===1 && forward.split(e.old).length-1===e.count);
      forward=forward.replaceAll(e.old,e.new);
    }
    check(r.role+" complete forward",forward===after);
    let reverse=after;
    for(const [i,e] of [...r.complete_function_and_prefix_edits].reverse().entries()){
      check(r.role+" complete inverse occurrence "+i,reverse.split(e.new).length-1===e.count);
      reverse=reverse.replaceAll(e.new,e.old);
    }
    check(r.role+" complete inverse",reverse===before);
    const bf=functions(before), af=functions(after);
    for(const f of r.whole_unchanged_functions){
      check(r.role+" whole unchanged function "+f.name,bf[f.name]===f.complete_body &&
        af[f.name]===f.complete_body && same(H.identity(f.complete_body),f.identity));
    }
    routeRaw[r.role]=after;
  }
  const core=await read(D.unchanged_core_program), I=JSON.parse(await read(D.unchanged_core_input));
  const originalReady=JSON.parse(await read(D.unchanged_core_ready));
  const J=JSON.parse(await read(D.inputs.cold)), W=JSON.parse(await read(D.inputs.workflow));
  const S=await read(D.new_source_adapter.program);
  const C=JSON.parse(await read(J.original_contract));
  const M=JSON.parse(await read(D.unchanged_runtime_derivation.manifest));
  const B=await read(D.unchanged_runtime_derivation.original_builder);
  const files = W.files;
  check("workflow census166/94/7958946",files.length===166 && W.file_count===166 &&
    files.filter(x=>x.path.endsWith(".py")).length===94 && W.python_count===94 &&
    files.reduce((a,x)=>a+x.bytes,0)===7958946 && W.full_file_bytes===7958946);
  check("cold census150/82/7621923",J.files.length===150 && J.file_count===150 &&
    J.files.filter(x=>x.path.endsWith(".py")).length===82 && J.python_count===82 &&
    J.files.reduce((a,x)=>a+x.bytes,0)===7621923 && J.full_file_bytes===7621923);
  const fmap=new Map(files.map(x=>[x.path,x]));
  check("all workflow paths unique and sorted",fmap.size===files.length &&
    same(files.map(x=>x.path),files.map(x=>x.path).slice().sort()));
  check("core145/78/7461110",I.fixed_dependencies.length===145 && I.file_count===145 &&
    I.python_count===78 && I.complete_file_bytes===7461110);
  for(const p of [...I.fixed_dependencies,...J.files,D.unchanged_core_program,D.unchanged_core_input,D.inputs.cold])
    check("full runtime inclusion "+p.path,same(fmap.get(p.path),p));
  for(const p of Object.values(W.programs))check("workflow program full pin "+p.path,same(fmap.get(p.path),p));
  for(const p of Object.values(J.programs))check("cold program full pin "+p.path,same(fmap.get(p.path),p));
  for(let n=0;n<files.length;n+=4){
    const settled=await Promise.allSettled(files.slice(n,n+4).map(read));
    for(const result of settled)if(result.status!=="fulfilled")throw result.reason;
  }
  const OW=JSON.parse(await read(W.original_source_workflow_input));
  check("original SOURCE closure125 preserved",OW.files.length===125);
  for(const p of OW.files)check("original SOURCE fixed input "+p.path,same(fmap.get(p.path),p));
  check("exact original core program remains",same(I.programs.apply,D.unchanged_core_program) &&
    same(W.core_program,D.unchanged_core_program) && same(W.core_input,D.unchanged_core_input));
  check("source phase self and original entry bound",S.includes(D.unchanged_core_program.blob_sha) &&
    S.includes(D.unchanged_core_input.sha256) &&
    S.includes("A.run(root, I, ip, parent_source, parent_client, output, custody)") &&
    S.includes("A.read_source_report(root, I, ip, parent_source, parent_client, output, custody)"));
  check("source full fact domain400 preserved",S.includes('len(paths) == 400') &&
    S.includes('len(A.expected_output_names(I)) == 170'));
  check("producer keeps original run and independent read implementations",core.includes("def run(") &&
    core.includes("def read_source_report(") && core.includes("PASS_COMPLETE_STOPPED_BACKWARD_INPUTS_SOURCE_ONLY"));
  const V=D.unchanged_runtime_derivation, units=M.units.map(x=>x.name), changed=J.changed_owner_units;
  check("manifest exact53 unit order",units.length===53 && same(units,V.unit_order));
  check("new module and original owners final order",units[51]==="public_backward_inputs_v1" && units[52]==="owners");
  check("manifest runtime bound",M.runtime.sha256===V.runtime.sha256);
  check("old4211/52 retained separately",same(C.counts,V.original_contract_counts) &&
    C.counts.functions===4211 && C.counts.units===52 && C.counts.cold_processes===53);
  check("current4230/43415/199407",same(J.runtime_counts,{functions:4230,blocks:43415,instructions:199407}) &&
    same(J.runtime_counts,V.current_runtime_counts) && same(J.runtime_counts,W.source_gate.runtime_counts));
  check("all14 builder limits unchanged",Object.keys(C.limits).length===14 && same(C.limits,V.all14_limits) &&
    C.limits.objects===64 && C.limits.image_bytes===16777216);
  const products=[...units.map(x=>x+".o"),"heptatorch","link.request.bin","runtime.hepta","manifest.json"];
  check("original builder population confirms53 compile plus link",B.includes('for entry, raw, parsed in units:') &&
    B.includes('link.request.bin') && V.compile_processes.length===53 && V.final_process.name==="link");
  check("54 complete tool processes and57 products",same(products,V.products) && products.length===57 &&
    V.processes_per_cold===54 && J.processes_each===54 && J.products_each===57);
  check("exact7 changed objects and46 preserved original objects",changed.length===7 &&
    same(changed,V.changed_or_new_objects_in_manifest_order) &&
    Object.keys(V.unchanged_original_objects).length===46 && J.unchanged_object_count===46);
  for(const [name,pin] of Object.entries(V.unchanged_original_objects))
    check("unchanged original object "+name,same(C.products[name],pin) && !changed.includes(name.slice(0,-2)));
  check("22396 source and required physical relocations",V.external_source_call_sites===22396 &&
    V.actual_physical_relocations_required_each===22396 && J.external_source_call_sites===22396);
  check("original phase bounds unchanged",same(W.deadlines_seconds,{recovery:2040,apply:600,read:600,cold:2040}) &&
    J.builder_seconds===330 && J.tool_seconds===120 && W.execution.execution_step_minutes===100 && W.execution.job_minutes===110);
  check("complete report64MiB receipt4MiB console2MiB",J.complete_report_bytes===67108864 &&
    J.process_receipt_bytes===4194304 && W.console.one_shared_budget_bytes===2097152);
  const q=routeRaw["cold-controller"],r=routeRaw["parent-controller"],pf=routeRaw["complete-Python-preflight"],e=routeRaw["one-budget-emitter"];
  check("new cold scopes and physical gates",q.includes('struct.pack("<3Q", 53, 4, 0)') &&
    q.includes('len(B["processes"]) == 54') && q.includes('len(products) == 57') &&
    q.includes('all46_original_objects_exact_each=True') && q.includes('physical_relocations_each=22396'));
  check("whole original tool stdout and all products retained",q.includes('supervisor-mirror.stdout') &&
    q.includes('all_output_files(') && q.includes('read_complete('));
  check("fresh independent SOURCE run/read600 invocation",r.includes('"run",') &&
    r.includes('read_argv[5] = "read"') && r.includes('scope / "read-process", 600)'));
  check("preflight complete census derives fromW",pf.includes('value["full_file_bytes"]') &&
    pf.includes('value["python_count"]') && pf.includes('compile('));
  check("no replacement of numeric fixtures",W.source_gate.preserved_None_plan.cases===28 &&
    W.source_gate.preserved_None_plan.attempts===46 && W.source_gate.new_inputs_plan.cases===35 &&
    W.source_gate.new_inputs_plan.attempts===48 && W.native_numeric_qualification===false);
  const wf=await read(D.workflow.after), builderRaw=await read(D.workflow.complete_renderer);
  const render=Function(builderRaw+";return renderBackwardInputsColdWorkflow")();
  check("whole workflow exact rendering",wf===await render(IO,D.workflow.before,W,D.inputs.workflow,
    W.programs.syntax_preflight,D.unchanged_core_program,D.unchanged_core_input,
    {"path":"continuation/current_operator_union_v1/cold-workflow-v1/workflow-input.json","blob_sha":"00c75cc869d9af64ac89dd37b83ce6a3c8f696be","bytes":110132,"sha256":"57cea5fca3cee3f3bf1b6426f0ba7fb74f6b26e5c56213f24f22017fe82fee22"},{"path":"continuation/current_operator_union_v1/cold-workflow-v1/verify_python.py","blob_sha":"2442afe1f3911ccbb71f179e721706514c4674d2","bytes":14027,"sha256":"9454174f6bc1db28e259ce9349e8dad751a19369e5f63ab59186c5aee12a25e0"}));
  const sparse=[...wf.matchAll(/          sparse-checkout: \|\n((?:            \/[^\n]+\n)+)/g)]
    .map(m=>m[1].trimEnd().split("\n").map(x=>x.trim().slice(1)));
  check("exact168+68 checkout rosters",sparse.length===2 &&
    sparse[0].length===168 && sparse[1].length===68 &&
    same(sparse[0],D.workflow.exact_current_checkout) && same(sparse[1],D.workflow.retained_checkout));
  check("complete current runtime checkout",same(sparse[0],
    [...files.map(x=>x.path),D.inputs.workflow.path,D.workflow.after.path].sort()));
  check("seven steps and ten exact trigger paths",(wf.match(/^      - name:/gm)||[]).length===7 &&
    D.workflow.complete_trigger_paths.length===10 &&
    same([...wf.matchAll(/^      - '([^']+)'$/gm)].map(m=>m[1]),D.workflow.complete_trigger_paths));
  check("preflight runs before project runner",wf.indexOf("Compile every whole pinned Python")<
    wf.indexOf("Recover original86, run600, read600"));
  check("all45 roles and one shared emitter",same(W.console.roles,D.output_contract.console_roles) &&
    W.console.roles.length===45 && e.includes('len(roles) == 45') && e.includes('E.LIMIT == 2 * 1024 * 1024'));
  check("failure retention and compression unchanged",wf.includes("include-hidden-files: true") &&
    wf.includes("compression-level: 0") && wf.includes("retention-days: 30") &&
    wf.includes("always() && steps.scope.outcome == 'success'"));
  const readList=[...readFacts.values()].sort((a,b)=>a.path.localeCompare(b.path,"en"));
  return {schema:"heptatorch.backward-inputs.cold-workflow.hosted-review.v1",
    status:"PASS_COMPLETE_HOSTED_DERIVATION_ONLY",checks:findings.length,findings,
    whole_files:readList.length,whole_file_bytes:readList.reduce((a,p)=>a+p.bytes,0),complete_whole_file_reads:readList,
    fixed_runtime:{files:166,python:94,bytes:7958946},fixed_cold:{files:150,python:82,bytes:7621923},
    counts:{units:53,tool_processes_each:54,products_each:57,total_processes:108,total_product_instances:114,
      unchanged_original_objects_each:46,required_physical_relocations_each:22396},
    actual_CPython:false,actual_HIA_compilation:false,actual_Torch:false,native_numeric_qualification:false,
    qualification_note:"Hosted whole-byte/interface review only. Workflow must execute all fixed SOURCE and cold gates."};
}
