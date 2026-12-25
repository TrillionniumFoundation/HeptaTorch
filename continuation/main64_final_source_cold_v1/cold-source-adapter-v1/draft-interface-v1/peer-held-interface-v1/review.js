return async function reviewFinalQInterface(IO,H,spec) {
  const checks=[],whole=[],raws={};
  function need(ok,label) { if(!ok) throw Error("final Q peer: "+label); checks.push(label); }
  function same(a,b) {
    if(a===null||b===null||typeof a!=="object"||typeof b!=="object")return a===b;
    if(Array.isArray(a)!==Array.isArray(b))return false;
    const x=Object.keys(a).sort(),y=Object.keys(b).sort();
    return x.length===y.length&&x.every((k,i)=>k===y[i]&&same(a[k],b[k]));
  }
  function pin3(p){return {blob_sha:p.blob_sha,bytes:p.bytes,sha256:p.sha256};}
  function has(raw,text,label){need(raw.includes(text),label);}
  function defs(raw) {
    const ms=[...raw.matchAll(/^def (\w+)\(/gm)];
    return Object.fromEntries(ms.map((m,i)=>{
      let end=i+1<ms.length?ms[i+1].index:raw.indexOf("\nif __name__",m.index);
      if(end<0)end=raw.length;
      return [m[1],raw.slice(m.index,end).trimEnd()+"\n"];
    }));
  }
  function args(raw,name) {
    const m=new RegExp("^def "+name+"\\(([\\s\\S]*?)\\):","m").exec(raw);
    need(!!m,"complete signature: "+name);
    return m[1].replace(/\s+/g," ").split(",").map(x=>x.trim()).filter(Boolean);
  }
  function ordered(raw,items,label) {
    let pos=-1;
    for(const item of items) {const next=raw.indexOf(item,pos+1);need(next>pos,label+": "+item);pos=next;}
  }
  const entries=Object.entries(spec.pins);
  const fetched=await Promise.allSettled(entries.map(async([role,pin])=>({role,pin,raw:await IO.read(pin)})));
  for(let i=0;i<entries.length;i++) {
    const result=fetched[i];need(result.status==="fulfilled","whole selected read: "+entries[i][0]);
    const {role,pin,raw}=result.value;
    need(same(H.identity(raw),pin3(pin)),"complete three identities: "+role);
    raws[role]=raw;whole.push({role,...pin});
  }
  const D=JSON.parse(raws.derivation),plan=JSON.parse(raws.plan),oldI=JSON.parse(raws.old_input);
  const q=defs(raws.draft),old=defs(raws.old),m=defs(raws.materializer),b=defs(raws.batch);
  const o=defs(raws.objects),p=defs(raws.utility),om=defs(raws.original_materializer),conv=defs(raws.original_conv_Q);
  need(D.complete_before_program===raws.old&&D.complete_after_program===raws.draft,"complete authored preimage and draft bodies");
  need(same(D.before_program,spec.pins.old)&&same(D.after_program,spec.pins.draft),"declared whole program identities");
  let text=raws.old;
  need(D.ordered_exact_whole_source_replacements.length===10,"exact ten whole source edits");
  for(const edit of D.ordered_exact_whole_source_replacements) {
    need(text.split(edit.before).length===2,"unique forward edit: "+edit.role);
    text=text.replace(edit.before,edit.after);
  }
  need(text===raws.draft,"whole draft forward reconstruction");
  for(const edit of [...D.ordered_exact_whole_source_replacements].reverse()) {
    need(text.split(edit.after).length===2,"unique inverse edit: "+edit.role);
    text=text.replace(edit.after,edit.before);
  }
  need(text===raws.old,"whole original Q inverse reconstruction");
  need(D.top_level_original_function_map.length===15,"all fifteen original definitions mapped");
  for(const row of D.top_level_original_function_map) {
    need(same(H.identity(old[row.name]),row.before),"complete original function: "+row.name);
    need(same(H.identity(q[row.name]),row.after),"complete candidate function: "+row.name);
    need((old[row.name]===q[row.name])===row.whole_function_unchanged,"exact function preservation flag: "+row.name);
  }
  need(same(D.preserved_whole_functions,["require","identity","initial_read","module","elf_header","verify_cold","output_tree"]),
       "seven unchanged complete functions including physical cold verifier");
  let cmp=old.compare_builds;
  need(D.compare_builds_exact_replacements.length===5,"only five exact compare substitutions");
  for(const edit of D.compare_builds_exact_replacements) {
    need(cmp.split(edit.before).length===2,"unique complete compare substitution");
    cmp=cmp.replace(edit.before,edit.after);
  }
  need(cmp===q.compare_builds,"complete compare function after exact five substitutions");
  for(const edit of [...D.compare_builds_exact_replacements].reverse())cmp=cmp.replace(edit.after,edit.before);
  need(cmp===old.compare_builds,"complete compare function inverse");

  for(const name of plan.unbound_constant_roles)has(raws.draft,"\n"+name+" = None\n","unbound final role: "+name);
  for(const name of ["bootstrap","commands","source_state","calculate","read_complete","run","main","final_source_authority"])
    need(q[name].slice(q[name].indexOf("):")+3).startsWith("    require_bound()\n"),
         "first refusal before work: "+name);
  for(const key of ["final_runtime_input","final_input_sha256","final_profile","final_source_census",
                    "final_source82","final_client14","original_object_expectations",
                    "final_runtime_file_count","final_runtime_python_count","final_runtime_bytes"])
    need(plan[key]===null,"no fabricated final value: "+key);
  need(same(args(raws.draft,"bootstrap"),["repository","input_path","input_sha256","retained_root"]),
       "four original bootstrap arguments");
  need(same(args(raws.materializer,"bind"),["repository","input_path","input_sha256","retained_root"]),
       "matching M bind four arguments");
  const m10=["repository","old_M","old_binding","batch","batch_binding","O","I","input_fact","parent_output","output"];
  for(const name of ["run_source","read_source"])need(same(args(raws.materializer,name),m10),"M exact ten arguments: "+name);
  has(q.bootstrap,"old = binding[2][2]","original fifteen-slot Q is nested in actual eight-slot M");
  has(q.bootstrap,"len(binding) == 8","M eight-slot shape checked");
  has(q.bootstrap,"chain = (*original_chain, M, binding)","original six-slot chain plus explicit provider");
  has(q.bootstrap,"return repository, retained_root, P, S, U, R, I, SI, source_fact, PI, C, custody, bodies, interpreter, chain",
      "Q retains original fifteen-slot return");
  has(q.final_source_authority,"M.source_contract(*binding[:7])","exact seven source-contract arguments");
  has(q.final_source_authority,'M.lookup_census(FD, MI["final_census_paths"])',"counts from real sealed final derivation route");
  has(m.source_contract,'P.same(OI["source_input"], FINAL_SOURCE["input"])',"M requires true final object authority");
  has(m.source_contract,'P.same(OI["source_derivation"], FINAL_SOURCE["derivation"])',"M complete final derivation authority");
  has(m.source_contract,'P.same(OI["source_ready"], FINAL_SOURCE["ready"])',"M complete final READY authority");

  const strictSame=p.same;
  const recovery=defs(raws.recovery);
  has(recovery.same,"if type(left) is not type(right):","original R.same retains exact Python types");
  has(recovery.same,"isinstance(left, list)","original R.same retains JSON list domain");
  has(strictSame,"if type(a) is not type(b):","original equality retains exact Python type check");
  has(q.bootstrap,'donor["build_scope"]["source_chain_order"] + list(batch.NAMES)',"source-chain comparison is list plus explicit list");
  has(raws.batch,'R.same(I["stage_rows"], list(STAGE_ROWS))',"batch v2 compares JSON list to explicit list");
  has(q.source_state,'P.same(transfer, dict(',"whole transfer dictionary compared with strict original equality");
  has(q.source_state,'P.same(I["unchanged_original_objects"], domain["unchanged_original_objects"])',"entire expected original object map compared");
  has(q.final_source_authority,'P.same(counts, MI["final_census"])',"whole actual final census compared");
  has(raws.materializer,'CENSUS_KEYS = ("functions", "blocks", "instructions", "units", "external_calls")',"complete M sealed census key set");
  has(m.lookup_census,"for name in CENSUS_KEYS:","lookup visits every required sealed final count");
  has(m.lookup_census,"type(value) is int and value > 0","final counts remain positive exact Python integers");

  ordered(q.commands,['("source-batch", batch + ["--mode", "run"], 600)',
                      '("source-batch-read", batch + ["--mode", "read"], 600)',
                      'for label in STAGES'],"separate batch processes precede both cold branches");
  has(q.commands,'output / "observing-source/source82"',"builder uses actual observing root");
  has(q.commands,'SOURCE_BATCH_INPUT["sha256"]',"actual batch CLI binds complete fixed input SHA");
  has(q.commands,'[interpreter, "-I", "-S", "-B", str(repository / SOURCE_BATCH["path"]),',"batch child real isolated flags");
  has(m.parent_source,"batch.read_source(batch_binding, parent_output,","M invokes independent batch read");
  has(m.parent_source,'batch_read["independent_batch_report_recomputed"] is True',"M refuses saved run result as independent read");
  has(m.parent_source,'parent_output / "source-cascade", 7)',"M independently reads final index7");
  has(b.read_source,"independent_batch_report_recomputed=True","batch independent read return flag true");
  has(b.run_source,"independent_batch_report_recomputed=False","batch saved run return flag false");
  need(!b.read_source.includes("run_source("),"batch pure read does not run saved producer");
  for(const fn of ["read_source","calculate","parent_source","source_contract"])
    need(!m[fn].includes(".before_cold("),"M post-cold readable function has no absence gate: "+fn);
  need((raws.materializer.match(/old_M\.before_cold\(/g)||[]).length===
       (m.run_source.match(/old_M\.before_cold\(/g)||[]).length,
       "all M cold absence calls are confined to materialization run");
  need(!q.calculate.includes("M.run_source(")&&!q.source_state.includes("M.run_source("),
       "Q post-cold calculate and source_state do not rematerialize");
  has(q.source_state,'M.read_source(*binding, output, output / "observing-source")',
       "Q post-cold source_state uses exact ten-argument independent M reader");
  need(!om.paths.includes("before_cold(")&&!conv.source_state.includes("before_cold("),
       "fixed path and original Conv read helpers introduce no cold absence gate");
  need(!b.scope_paths.includes('"cold-a"')&&!b.scope_paths.includes('"cold-b"')
       &&!b.scope_paths.includes("inventory(scope)"),"batch read scope allows later cold sibling directories");
  ordered(q.run,[
    'if label == STAGES[0]:',
    'admitted = M.run_source(*binding, output, output / "observing-source")',
    'independently_read = M.read_source(*binding, output, output / "observing-source")',
    "require(P.same(admitted, independently_read),",
    "if label in STAGES:",
    "(output / label).mkdir()",
    "receipt = P.run_process("
  ],"complete equal admission before first cold directory or child launch");
  ordered(m.run_source,[
    "old_M.before_cold(Q, parent_output)",
    "value = calculate(",
    "old_M.before_cold(Q, parent_output)",
    "P.put(output / REPORT, P.encode(value))",
    "result = read_source(",
    "old_M.before_cold(Q, parent_output)"
  ],"M's original no-cold guards are retained only in first materialization");
  has(m.calculate,'P.inventory(output) in (wanted, sorted(wanted + [REPORT]))',
      "M output inventory is only its observing subtree, not cold siblings");

  for(const item of [
    'O.derive_domain(C, source82, manifest)',
    'P.same(derived, domain)',
    'object_admission["candidate_root"] == str(output / "closed-round/source82")',
    'P.same(object_admission["source82"], FI["source82"])',
    'P.same(object_admission["source_authorities"], dict(',
    'binding[4][4][7][0]["read_status"]',
    'P.same(I["original_contract"], O.CONTRACT)',
    'summary["source_sha256"] == FI["source_runtime"]["sha256"]',
    'P.same(admission["report"]["value"]["source_checks"]["census"], counts)'
  ])has(q.source_state,item,"actual final source_state interface: "+item);
  for(const item of [
    'original_names = set(domain["unchanged_original_objects"])',
    'changed = set(unit_names) - original_names',
    'unit_names == domain["manifest_unit_order"]',
    '[name for name in unit_names if name in changed] == domain["changed_units"]',
    'expected_original_objects=len(original_names)',
    'expected_external_calls=counts["external_calls"]',
    'source["candidate"], changed_units=changed'
  ])has(q.calculate,item,"cold uses full admitted actual domain: "+item);
  for(const item of [
    '== expected_original_objects',
    '== expected_external_calls',
    'len(left["products"]) == 68',
    'if name.endswith(".o")]) == 64',
    'custody.read(Path(a["path"]), a) == custody.read(Path(b["path"]), b)'
  ])has(q.compare_builds,item,"complete two-cold comparison: "+item);
  for(const item of [
    'len(B["processes"]) == 65',
    '0 < relocations == source_report["external_call_sites"] < 32768',
    'if name not in changed_units:',
    'original = C["products"][name + ".o"]',
    'len(products) == 68',
    'A.need(not err, "all original tool stderr remains empty")',
    'p["stdout_EOF"] is True and p["stderr_EOF"] is True',
    'custody.read(directory / "link.request.bin") == packet',
    'A.same(B["limits"], C["limits"])'
  ])has(q.verify_cold,item,"unchanged complete physical verification: "+item);
  has(q.run,'P.run_process(P.api(), custody, S, argv,',"original supervised phase execution");
  has(q.calculate,'complete=P.observed_terminal(',"original full stopped process/stream reread");
  has(p.run_process,'not value["running_descendants_after_cleanup"]',"original descendant stop gate");
  has(p.run_process,'value["stdout_EOF"] is True and value["stderr_EOF"] is True',"original full EOF gates");
  has(q.run,'traceback=traceback.format_exc()',"whole original failure traceback retained");
  has(q.run,'P.put_report(output / "FAILURE.json", failure)',"whole original failure report retained");
  has(q.read_complete,'raw == P.encode(result) and P.same(P.decode(raw), result)',"whole final report recomputed bytes and value");

  const fixedCaps=[2040,600,600,600,600,600,600,600,600,600,600,600,600,600,330,330];
  need(fixedCaps.length===16&&fixedCaps.reduce((a,b)=>a+b,0)===10500,"all sixteen declared phase caps sum exactly10500");
  for(const [name,value] of Object.entries({RUN_PHASE_SECONDS:10500,PHASE_COUNT:16,RUN_SECONDS:11524,
                                          READ_SECONDS:600,CONTROLLER_SECONDS:12424}))
    has(raws.draft,"\n"+name+" = "+value+"\n","explicit unbound phase/envelope value: "+name);
  need(10500+16*31+528===11524&&11524+600+300===12424,"exact waits, unmeasured validation margin and parent arithmetic");
  has(q.bootstrap,'RUN_SECONDS == RUN_PHASE_SECONDS + PHASE_COUNT * 31 + 528',"runtime input must carry same exact worker arithmetic");
  has(q.bootstrap,'CONTROLLER_SECONDS == RUN_SECONDS + READ_SECONDS + 300',"runtime input must carry same parent arithmetic");
  has(q.bootstrap,'I["budget"]["actual_runtime_pending"] is True',"runtime remains explicitly pending");
  has(q.bootstrap,'I["budget"]["actual_duration_pending"] is True',"duration remains explicitly pending");
  need(D.schedule.remaining_IO_margin_proven_sufficient===false
       &&D.schedule.measured_runtime===false
       &&D.schedule.outer_workflow_not_created===true,"no claimed worst-case IO fit or implemented outer workflow");
  need(oldI.budget.builder_seconds_each===330&&oldI.budget.tool_seconds_each===120
       &&oldI.budget.independent_complete_reader_seconds===600,"original per-cold/tool/read caps retained");
  has(q.bootstrap,'for key in set(donor) - changed:',"all unmodified original input fields preserved exactly");
  has(q.bootstrap,'P.same(I["limits"], C["limits"]) and len(I["limits"]) == 14',"whole original14 limits");
  has(q.bootstrap,'P.same(I["compiler"], C["compiler"]) and P.same(I["linker"], C["linker"])',"whole original compiler and linker identities");
  has(q.bootstrap,'len(I["retained_files"]) == 68',"retained68 count stays whole");
  has(q.bootstrap,'donor["files"] + MI["files"] + batch_binding[2]["files"] + FI["files"]',"complete parent/runtime union required when final pins exist");
  has(q.bootstrap,'[pin["path"] for pin in I["files"]] == sorted(expected)',"no declared runtime path omitted or extra");
  has(q.bootstrap,'compiled == I["python_count"]',"future actual full Python compilation census, not a present execution");
  const actual_read_boundary={
    post_cold_M_read_legal_in_fixed_interfaces:true,
    M_cold_absence_guards_only_in_run:true,
    Q_first_cold_created_after_saved_and_independently_read_admission:true,
    batch_saved_run_not_substituted_for_independent_read:true,
    final_original_SOURCE_implementations_and_inputs_pending:true,
    entire_final_SOURCE_closure_not_reviewed:true
  };

  return {
    schema:"heptatorch.main64-final-Q.peer-interface-review.v1",
    status:"NO_CONFIRMED_BLOCKER_WITHIN_UNBOUND_FIXED_INTERFACE_SCOPE",
    reviewed_program:spec.pins.draft,derivation:spec.pins.derivation,input_plan:spec.pins.plan,
    check_count:checks.length,checks,whole_file_count:whole.length,
    whole_file_bytes:whole.reduce((n,r)=>n+r.bytes,0),whole,
    complete_ten_edit_forward_inverse:true,
    complete_original_functions_preserved:D.preserved_whole_functions,
    compare_five_literal_forward_inverse:true,
    actual_interface:{
      M_bind_slots:8,M_run_read_positions:10,Q_bootstrap_slots:15,final_chain_slots:8,
      original_Q_binding:"M_binding[2][2]",source_contract:"M.source_contract(*binding[:7])",
      counts:"M.lookup_census(finalD, MI.final_census_paths), physical M full checks and explicit final authority",
      object_domain:"real closed-round O admission plus observing81/64 equality and complete Q rederivation",
      physical_relocations:"actual two-cold ELF table totals compared with physical final_SOURCE external_calls",
      final_input_and_profile:null
    },
    read_lifecycle:actual_read_boundary,
    budget:{phase_count:16,phase_caps_sum:10500,explicit_waits:496,
      validation_IO_margin:528,worker_cap:11524,reader_cap:600,controller_margin:300,
      parent_cap:12424,actual_elapsed_not_observed:true,IO_sufficiency_not_proven:true,
      final_outer_not_created_or_reviewed:true},
    authorship:{
      reviewer:"native_held_review",candidate_author:"source33_branch_recovery",
      reviewer_wrote_M427f:true,
      independent_scope:"new Q producer/consumer interfaces, changed lifecycle and complete source derivation only",
      not_an_independent_reaudit_of_M_source_or_original_64unit_semantics:true
    },
    qualification:{
      Python_compile_or_execution:false,fake_runtime_fixture:false,large_SOURCE_read:false,
      full_final_dependency_inventory_read:false,source_aggregate_assembled:false,
      ELF_or_actual_cold_image_read:false,Actions_log_or_artifact_GET:false,
      new_cases_or_populations:false,ref_written:false,qualification_transferred:false
    }
  };
};
