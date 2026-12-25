
return async function reviewFinalObservingDraft(IO,H,spec) {
  const checks=[],whole=[],texts={};
  function need(ok,label) { if(!ok) throw Error("final M draft review: "+label); checks.push(label); }
  function same(a,b) {
    if(a===null||b===null||typeof a!=="object"||typeof b!=="object") return a===b;
    if(Array.isArray(a)!==Array.isArray(b)) return false;
    const ak=Object.keys(a).sort(),bk=Object.keys(b).sort();
    return ak.length===bk.length&&ak.every((k,i)=>k===bk[i]&&same(a[k],b[k]));
  }
  function id3(p) { return {blob_sha:p.blob_sha,bytes:p.bytes,sha256:p.sha256}; }
  async function get(pin,role,provided=null) {
    const raw=provided===null ? await IO.read(pin) : provided;
    need(same(H.identity(raw),id3(pin)),role+": complete three-identity read");
    whole.push({role,path:pin.path,...H.identity(raw)});
    texts[role]=raw; return raw;
  }
  function definition(raw,name) {
    const re=new RegExp("^def "+name+"\\(([\\s\\S]*?)\\):","m"), m=re.exec(raw);
    need(!!m,"complete definition exists: "+name);
    const tail=raw.slice(m.index),next=/\n(?=def \w+\()/.exec(tail);
    return (next?tail.slice(0,next.index):tail).trimEnd()+"\n";
  }
  function parameters(raw,name) {
    const m=new RegExp("^def "+name+"\\(([\\s\\S]*?)\\):","m").exec(raw);
    need(!!m,"signature exists: "+name);
    return m[1].replace(/\s+/g," ").split(",").map(x=>x.trim()).filter(Boolean);
  }
  function contains(raw,text,label) { need(raw.includes(text),label); }
  function order(raw,items,label) {
    let position=-1;
    for(const item of items) {
      const next=raw.indexOf(item,position+1);
      need(next>position,label+": "+item); position=next;
    }
  }
  function balanced(raw) {
    const stack=[]; let i=0;
    while(i<raw.length) {
      const c=raw[i];
      if(c==="#") { const n=raw.indexOf("\n",i); i=n<0?raw.length:n+1; continue; }
      if(c==="'"||c==='"') {
        const triple=raw.slice(i,i+3)===c+c+c,delim=triple?c+c+c:c; i+=delim.length;
        let closed=false;
        while(i<raw.length) {
          if(raw[i]==="\\") { i+=2;continue; }
          if(raw.slice(i,i+delim.length)===delim) { i+=delim.length;closed=true;break; }
          i++;
        }
        need(closed,"complete Python string lexical boundary");continue;
      }
      if("([{".includes(c))stack.push(c);
      else if(")]}".includes(c))need(stack.pop()==="([{"[")]}".indexOf(c)],"matching Python bracket");
      i++;
    }
    need(stack.length===0,"complete Python lexical brackets; not a Python execution claim");
  }
  const D=JSON.parse(await get(spec.derivation,"derivation"));
  const plan=JSON.parse(await get(D.input_plan,"input_plan"));
  const code=await get(D.program,"program");
  need(same(D.program,plan.program),"plan and derivation name same complete draft");
  need(D.status==="UNBOUND_SOURCE_INTERFACE_ONLY"&&plan.status==="UNBOUND_INTERFACE_DRAFT_NOT_EXECUTABLE",
       "all draft status fields explicitly unbound");
  const fetched=await Promise.allSettled(D.basis.map(row=>IO.read(row)));
  for(let i=0;i<D.basis.length;i++) {
    const row=D.basis[i],result=fetched[i];
    need(result.status==="fulfilled","selected original whole read completed: "+row.role);
    const pin={path:row.path,blob_sha:row.blob_sha,bytes:row.bytes,sha256:row.sha256};
    await get(pin,row.role,result.value);
  }
  need(same(D.basis,plan.review_sources),"same selected small original-file scope");
  need(same(plan.unbound,{BATCH:null,FINAL_SOURCE:null,ORIGINAL_OBJECT_INPUT:null}),
       "all three final authority roles remain null");
  need(plan.executable_input_not_created===true,"plan is not an executable input");
  for(const [name,value] of Object.entries(plan.pending_final_values))need(value===null,"pending final value: "+name);
  for(const name of ["BATCH","FINAL_SOURCE","ORIGINAL_OBJECT_INPUT"])
    contains(code,"\n"+name+" = None\n","unbound constant: "+name);
  for(const name of ["bind","source_contract","parent_source","calculate","run_source","read_source"])
    need(/\):\n    require_bound\(\)/.test(definition(code,name).split("\n\n")[0]),
         name+" rejects unbound before its file work");
  const old=texts.old_M;
  const edits=D.complete_component_source_relation.literal_edits;
  need(edits.length===1&&edits[0].before===old&&edits[0].after===code,
       "complete new component source and whole original retained preimage");
  let forward=old,inverse=code;
  for(const edit of edits) {
    need(forward.split(edit.before).length===2,"unique complete forward component");
    forward=forward.replace(edit.before,edit.after);
  }
  for(const edit of [...edits].reverse()) {
    need(inverse.split(edit.after).length===2,"unique complete inverse component");
    inverse=inverse.replace(edit.after,edit.before);
  }
  need(forward===code&&inverse===old,"whole component source forward and inverse exact");
  for(const row of D.preserved_top_level_helpers) {
    need(definition(old,row.name)===row.before,"original complete helper "+row.name);
    need(definition(code,row.name)===row.after,"new complete helper "+row.name);
    need(row.before===row.after&&row.equal===true,"whole helper preservation "+row.name);
  }
  for(const row of D.delegated_whole_original_helpers) {
    need(definition(old,row.name)===row.definition,"original delegated body "+row.name);
    contains(code,row.target_usage+"(","actual original helper call "+row.name);
  }
  balanced(code);

  const B=definition(code,"bind"),C=definition(code,"source_contract");
  const P=definition(code,"parent_source"),K=definition(code,"calculate");
  const RUN=definition(code,"run_source"),READ=definition(code,"read_source");
  const expected10=["repository","old_M","old_binding","batch","batch_binding","O","I","input_fact","parent_output","output"];
  need(same(parameters(code,"bind"),["repository","input_path","input_sha256","retained_root"]),"four positional bind arguments");
  for(const name of ["calculate","run_source","read_source"])
    need(same(parameters(code,name),expected10),name+": exact ten positional arguments");
  contains(B,"return repository, old_M, old_binding, batch, batch_binding, O, I, custody.files[str(input_path)]",
       "exact eight bind slots and actual input custody");
  for(const item of [
      "old_M.bind(repository, repository / prior[\"path\"],",
      "old = old_binding[2]","len(old_binding[2]) == 15",
      "batch.bind(repository, repository / BATCH[\"input\"][\"path\"],",
      "len(batch_binding) == 5","len(batch_binding[4]) == 8",
      "batch.CAP_SECONDS == 600","row, final_module, final_binding = batch_binding[4][7]",
      "len(final_binding) == 6",
      "(*old_binding[3][\"files\"], *batch_binding[2][\"files\"])",
      "compiled == I[\"python_count\"]","len(I[\"retained_files\"]) == 68",
      "len(I[\"original14_limits\"]) == 14","custody.stable()"])
    contains(B,item,"binding contract: "+item);
  for(const item of [
      "sys.version_info[:2] == (3, 12)","sys.flags.isolated",
      "sys.flags.no_site","sys.dont_write_bytecode","not sys.flags.optimize"])
    contains(B,item,"actual process flag retained: "+item);
  const originalBind=definition(texts.old_M,"bind");
  contains(originalBind,"Q.bootstrap(","original M still enters unchanged Q bootstrap");
  const originalQ=definition(texts.original_cold,"bootstrap");
  contains(originalQ,"dict(os.environ) == BASE3","original actual BASE3 environment");
  contains(originalQ,"Path.cwd() == repository","original real checkout cwd");
  for(const item of [
      "P.same(OI[\"source_input\"], FINAL_SOURCE[\"input\"])",
      "P.same(OI[\"source_derivation\"], FINAL_SOURCE[\"derivation\"])",
      "P.same(OI[\"source_ready\"], FINAL_SOURCE[\"ready\"])",
      "P.same(OI[\"source82\"], before)",
      "P.same(before, final_I[\"source82\"])",
      "P.same(before, D[\"source82_after\"])",
      "== [BUILDER]","old_M.FIXED[\"builder_before\"]","old_M.FIXED[\"builder_after\"]",
      "lookup_census(D, I[\"final_census_paths\"])"])
    contains(C,item,"final SOURCE authority: "+item);
  order(P,[
      "Q.source_state(*old[:13], parent_output, *old[13:])",
      "batch.read_source(batch_binding, parent_output,",
      "batch_read[\"independent_batch_report_recomputed\"] is True",
      "batch.checked_read(batch_binding, parent_output,",
      "parent_output / \"source-cascade\", 7)",
      "old_M.whole_tree(P, custody, source, I[\"source82_before\"])"
    ],"original parent reads precede final physical read");
  contains(P,"batch_binding[1].encode(result[\"report\"][\"value\"])","original parent canonical encoder retained");
  contains(P,"final_read[\"report\"][\"value\"]","complete final original report retained");
  const batchRead=definition(texts.batch_v2,"read_source");
  order(batchRead,["value = calculate(bound, scope, output)","raw, fact = R.complete(output / \"REPORT.json\")","independent_batch_report_recomputed=True"],
        "actual independent batch API");
  const batchChecked=definition(texts.batch_v2,"checked_read");
  contains(batchChecked,"S.read_source(*stage_arguments(bound, scope, output, index))","original final SOURCE call is not reconstructed");
  contains(batchChecked,"R.same(fact, report[\"fact\"])","batch validates full original report custody");
  contains(texts.batch_v2,'R.same(I["stage_rows"], list(STAGE_ROWS))',"batch v2 tuple/list boundary preserved");
  for(const item of [
      "originals[BUILDER], observing[BUILDER]",
      'all(observing[name] == originals[name]',
      "A = old[14][3][3][1]",
      "A.check_sources(\n        B0, R, original_root, originals)",
      "A.check_sources(\n        B1, R, source, observing)",
      "P.same(units0, units1)","external0 == external1",
      "P.same(census, lookup_census(final_D, I[\"final_census_paths\"]))",
      "originals[MANIFEST] == observing[MANIFEST]",
      "O.admit_original_object_domain(\n        custody, repository, original_root,",
      "O.derive_domain(original_contract, I[\"source82_after\"], manifest)",
      "P.same(domain, admission[\"domain\"])",
      "domain[\"counts\"][\"omitted_original_units\"] == 0",
      "sorted(domain[\"unchanged_original_objects\"])"
    ])contains(K,item,"complete physical transfer gate: "+item);
  for(const forbidden of [
      "external0 == external1 == 24247","external1 == 24247",
      'summary1["blocks"] == 44831','summary1["instructions"] == 208993',
      'len(original_objects) == 25'])
    need(!code.includes(forbidden),"no historical Conv final-count admission: "+forbidden);
  need(same(parameters(texts.adamw_helpers,"check_sources"),["B","R","base","expected"]),
       "unchanged physical checker accepts exactly four arguments");
  const O=definition(texts.objects,"admit_original_object_domain");
  need(same(parameters(texts.objects,"admit_original_object_domain"),
       ["custody","repository","candidate","input_path","input_sha256"]),
       "unchanged object helper accepts exact five arguments");
  for(const key of ["candidate_root","source82","domain","physical_source82_whole_read",
                    "physical_unit64_whole_read","admission_must_be_saved_before_first_cold",
                    "cold_processes_required_per_build","whole_products_required_per_build",
                    "two_independent_cold_builds_required"])
    contains(O,'"'+key+'":',"original object return field: "+key);
  const domain=definition(texts.objects,"derive_domain");
  for(const key of ["unchanged_original_objects","original14_limits","original_compiler",
                    "original_linker","omitted_original_units","all_eligible_original_object_gates_retained"])
    contains(domain,'"'+key+'":',"unchanged full domain field: "+key);

  order(RUN,[
      "old_M.before_cold(Q, parent_output)",
      "parent_source(repository, old_M, old_binding, batch, batch_binding, O, I, parent_output)",
      "output.mkdir(mode=0o700)",
      'parent_output / "closed-round/source82" / name',
      "value = calculate(",
      "old_M.before_cold(Q, parent_output)",
      "P.put(output / REPORT, P.encode(value))",
      "result = read_source(",
      "old_M.before_cold(Q, parent_output)",
      "return result"],"complete admission precedes any original cold");
  contains(RUN,'complete_calculated_admission_if_available=value',"retain computed admission on failure when available");
  contains(RUN,'exception_type=type(exc).__name__, message=str(exc)',"retain original failure type and message");
  contains(RUN,'except BaseException as retention_error:',"secondary retention failure is separately handled");
  contains(RUN,'exc.add_note("failure evidence retention: " + repr(retention_error))',"primary failure is not replaced");
  contains(READ,"P.same(value, complete) and saved == P.encode(complete)","independent whole admission value and bytes");
  contains(READ,'status="'+plan.api.read_status+'"',"readback status matches advertised API");
  contains(code,'PROFILE = "'+plan.api.profile+'"',"materializer profile matches advertised API");
  for(const key of Object.keys(plan.return_contract))
    contains(READ,key+"=","actual advertised readback field: "+key);
  for(const key of plan.return_contract.object_domain_transfer)
    contains(K,key+"=","actual advertised domain transfer field: "+key);
  contains(K,"helper_invoked_on_observing_root=False","no fake observing authority alias");
  contains(K,"pure_authority_substituted=False","no relabelled pure object input");
  need(plan.object_authority.hash_cycle_avoided===true
       &&plan.object_authority.source_input===null
       &&plan.object_authority.object_input===null,"no circular or fabricated authority pins");
  need(same(plan.limits.original14_limits,JSON.parse(texts.old_I).original14_limits)
       &&Object.keys(plan.limits.original14_limits).length===14,"full original14 limit dictionary");
  need(same(plan.limits.compiler,JSON.parse(texts.old_I).compiler)
       &&same(plan.limits.linker,JSON.parse(texts.old_I).linker),"both exact original native tool identities");
  need(plan.limits.retained_count===68
       &&JSON.parse(texts.old_I).retained_files.length===68,"complete retained68 descriptor count");
  need(plan.limits.worst_case_stage_fit_established===false
       &&plan.limits.new_process_limit_added===false,"no new deadline or claimed worst-case fit");
  need(!/\b(subprocess|Popen|ProcessPoolExecutor|ThreadPoolExecutor)\b/.test(code),
       "M draft adds no process, thread, tool, native or test execution path");
  need(plan.evidence_boundary.Python_compile_executed===false
       &&plan.evidence_boundary.Python_materializer_executed===false
       &&plan.evidence_boundary.full_final_source_closure_read===false
       &&plan.evidence_boundary.source_aggregate_assembled===false
       &&plan.evidence_boundary.actual_object_or_ELF_read===false
       &&plan.evidence_boundary.Actions_or_artifact_GET===false
       &&plan.evidence_boundary.ref_written===false,"exact limited static review boundary");
  return {
    schema:"heptatorch.main64-final-observing-source.unbound-static-review.v1",
    status:"PASS_LIMITED_STATIC_UNBOUND_INTERFACE_REVIEW",
    program:D.program,input_plan:D.input_plan,derivation:spec.derivation,
    check_count:checks.length,checks,
    whole_file_count:whole.length,whole_file_bytes:whole.reduce((n,x)=>n+x.bytes,0),whole,
    API:plan.api,object_authority:plan.object_authority,
    unbound_roles:plan.unbound,pending_final_values:plan.pending_final_values,
    complete_component_inverse:true,preserved_helper_count:D.preserved_top_level_helpers.length,
    original_modules_changed:false,source82_or_aggregate_reconstructed:false,
    final_runtime_identity_closure_read:false,Python_compilation_or_execution:false,
    native_or_cold_or_Torch_execution:false,actual_success_record_created:false,
    original_cases_expanded:false,ref_written:false,
    time_budget_fit_measured:false,qualification_transferred:false
  };
};
