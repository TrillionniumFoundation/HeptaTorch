(async function reviewIntegratedHeavisideWorkflow(readWholePinnedBlob, identityUTF8) {
  const DERIVATION = {"path":"continuation/integrated_operator_profile_v1/actual-heaviside-v1/complete-derivation.json","blob_sha":"38e5f5f0f53884a3ed544949944b09aeaddb06f3","bytes":325706,"sha256":"8c6599e61fad65188c416875560677f23bf33eedb4a4f0d09c217ecaf4f4d5b0"};
  const checks=[], whole=[], cache=new Map();
  function need(ok,message){if(!ok)throw Error(message);checks.push(message);}
  function same(a,b){
    if(typeof a!==typeof b||a===null||b===null)return a===b;
    if(Array.isArray(a)||Array.isArray(b))return Array.isArray(a)&&Array.isArray(b)&&a.length===b.length&&a.every((v,i)=>same(v,b[i]));
    if(typeof a==="object")return Object.keys(a).length===Object.keys(b).length&&Object.keys(a).every(k=>Object.hasOwn(b,k)&&same(a[k],b[k]));
    return a===b;
  }
  function defs(raw){const starts=[...raw.matchAll(/^(?:(?:async\s+)?(?:def|class)\s+([A-Za-z_]\w*)\b|if __name__\s*==|[A-Za-z_]\w*\s*(?::[^=\n]+)?=(?!=))/gm)];const out={};for(let i=0;i<starts.length;i++){if(starts[i][1])out[starts[i][1]]=raw.slice(starts[i].index,i+1<starts.length?starts[i+1].index:raw.length).trimEnd()+"\n";}return out;}
  function key(p){return p.path+"@"+p.blob_sha;}
  async function read(p){const k=key(p);if(cache.has(k))return cache.get(k);const raw=await readWholePinnedBlob(p),id=identityUTF8(raw);for(const f of ["blob_sha","bytes","sha256"])need(id[f]===p[f],"whole "+f+": "+k);cache.set(k,raw);whole.push({...p});return raw;}
  async function readOrdered(pins){
    for(let at=0;at<pins.length;at+=8){
      const rows=pins.slice(at,at+8),r=await Promise.allSettled(rows.map(async p=>({p,raw:cache.has(key(p))?cache.get(key(p)):await readWholePinnedBlob(p)})));
      for(let i=0;i<rows.length;i++){
        if(r[i].status!=="fulfilled")throw Error("complete input "+key(rows[i])+": "+r[i].reason);
        const {p,raw}=r[i].value,k=key(p);if(cache.has(k))continue;
        const id=identityUTF8(raw);for(const f of ["blob_sha","bytes","sha256"])need(id[f]===p[f],"whole "+f+": "+k);
        cache.set(k,raw);whole.push({...p});
      }
    }
  }
  function apply(raw,edits,reverse,tag){
    let value=raw;const rows=reverse?[...edits].reverse():edits;
    for(const [i,e] of rows.entries()){
      need(Object.keys(e).sort().join(",")==="after,before,count","exact literal keys "+tag+" "+i);
      need(typeof e.before==="string"&&e.before.length>0&&typeof e.after==="string"&&e.after.length>0&&e.before!==e.after,"complete distinct literals "+tag+" "+i);
      need(Number.isSafeInteger(e.count)&&e.count>0,"exact positive literal count "+tag+" "+i);
      const prior=reverse?e.after:e.before,after=reverse?e.before:e.after;
      need(value.split(prior).length-1===e.count,"exact literal occurrence "+tag+" "+i);
      value=value.split(prior).join(after);
    }return value;
  }
  const D=JSON.parse(await read(DERIVATION));
  need(D.schema==="heptatorch.integrated-heaviside-profile.actual-workflow-derivation.v1","exact complete derivation schema");
  need(D.complete_program_routes.length===2&&D.complete_program_routes.reduce((n,r)=>n+r.edits.length,0)===31,"two programs and31 complete literal groups");
  need(D.workflow_input.changed_complete_fields.length===21,"twenty-one complete W fields");
  await readOrdered(D.current_runtime);
  const W=JSON.parse(await read(D.workflow_input.after)),OLD=JSON.parse(await read(D.workflow_input.before));
  need(same(W.files,D.current_runtime),"entire current runtime list matches W");
  const paths=W.files.map(p=>p.path),sorted=[...new Set(paths)].sort();
  need(same(paths,sorted),"all current runtime paths in exact Python ordinal order");
  need(paths.length===190&&W.file_count===190&&D.census.files===190,"complete190 runtime files");
  need(W.files.filter(p=>p.path.endsWith(".py")).length===103&&W.python_count===103&&D.census.python===103,"complete103 Python programs");
  need(W.files.reduce((n,p)=>n+p.bytes,0)===28300628&&W.full_file_bytes===28300628&&D.census.bytes===28300628,"whole28300628 runtime bytes");
  const indexed=new Map(W.files.map(p=>[p.path,p]));
  for(const p of OLD.files)need(same(indexed.get(p.path),p),"entire original131 input retained: "+p.path);
  need(OLD.files.length===131,"original runtime population131");
  for(const [kind,roles] of [["program",W.programs],["input",W.inputs]])for(const [name,p] of Object.entries(roles))need(same(indexed.get(p.path),p),"complete exact "+kind+" role "+name);
  const routes=[];
  for(const r of D.complete_program_routes){
    const before=await read(r.before),after=await read(r.after);
    need(apply(before,r.edits,false,r.role)===after,"whole forward program "+r.role);
    need(apply(after,r.edits,true,r.role)===before,"whole inverse program "+r.role);
    const a=defs(before),b=defs(after);
    for(const name of r.unchanged_complete_definitions)need(typeof a[name]==="string"&&a[name]===b[name],"complete unchanged "+r.role+"."+name);
    routes.push({role:r.role,before:r.before,after:r.after,literal_groups:r.edits.length,unchanged_complete_definitions:r.unchanged_complete_definitions});
  }
  const undo=JSON.parse(JSON.stringify(W)),redo=JSON.parse(JSON.stringify(OLD));
  for(const e of D.workflow_input.changed_complete_fields){
    need(Object.keys(e).sort().join(",")==="after,after_present,before,before_present,key","exact complete JSON-field record "+e.key);
    need(Object.hasOwn(OLD,e.key)===e.before_present&&Object.hasOwn(W,e.key)===e.after_present,"exact JSON presence "+e.key);
    if(e.before_present)need(same(OLD[e.key],e.before),"whole previous JSON field "+e.key);
    if(e.after_present)need(same(W[e.key],e.after),"whole current JSON field "+e.key);
    if(e.before_present)undo[e.key]=e.before;else delete undo[e.key];
    if(e.after_present)redo[e.key]=e.after;else delete redo[e.key];
  }
  need(same(undo,OLD)&&same(redo,W),"entire W forward and inverse value equality");
  const current=await read(W.programs.workflow),C=defs(current),parent=defs(await read(D.complete_program_routes[0].before));
  const preflight=await read(W.programs.preflight),PF=defs(preflight);
  const baseRaw=await read(D.original_base_controller),BASE=defs(baseRaw),base=JSON.parse(await read(D.original_base_input));
  const functional=JSON.parse(await read(D.current_functional_input)),installed=JSON.parse(await read(D.current_installed_runtime));
  const nativeRaw=await read(W.programs.native),N=defs(nativeRaw),parentFunctionalRaw=await read(W.programs.functional),F=defs(parentFunctionalRaw);
  const producerRaw=await read(D.current_producer.program),PROD=defs(producerRaw),producer=JSON.parse(await read(D.current_producer.input));
  need(same(W.inputs.functional,D.current_functional_input)&&same(W.inputs.installed_runtime,D.current_installed_runtime),"exact current functional/installation inputs");
  need(same(W.programs.build,D.current_producer.program)&&same(W.inputs.build,D.current_producer.input),"same fixed integrated build and input");
  need(same(installed.producer.program,W.programs.build)&&same(installed.producer.input,W.inputs.build),"whole factory producer linkage");
  need(same(functional.programs.runner,W.programs.functional)&&same(functional.programs.native,W.programs.native),"whole finite caller/native linkage");
  need(same(functional.programs.profile_reader,W.programs.build)&&same(functional.inputs.profile,W.inputs.build),"whole native reader linkage");
  need(same(functional.programs.profile_installer,W.programs.installer)&&same(functional.inputs.installed_runtime,W.inputs.installed_runtime),"whole native installation linkage");
  need(same(functional.programs.variant_source,W.programs.variant_source)&&same(functional.programs.variant_installer,W.programs.variant_installer),"exact historical19 providers retained separately");
  for(const [label,list] of [["base",base.files],["functional",functional.files],["installed",installed.files],["producer",producer.files]])for(const p of list)need(same(indexed.get(p.path),p),"complete "+label+" dependency "+p.path);
  need(C.profile_phase_command===BASE.phase_command.replace("def phase_command(","def profile_phase_command("),"whole original phase command copied with name only");
  const expectedCheck=BASE.check_phase.replace("def check_phase(A, custody, scope, label, stdout, previous):","def profile_check_phase(BW, A, custody, scope, label, stdout, previous):\n    def complete_json(A, custody, path):\n        return BW.complete_json(A, custody, path)").replace('"heptatorch.explicit-operator-profile.python-install-result.v1"','"heptatorch.integrated-operator-profile.python-install-result.v1"');
  need(C.profile_check_phase===expectedCheck,"whole original first-five phase validators preserved with explicit schema");
  for(const helper of D.complete_copied_helpers){
    need(helper.original_complete_body===BASE[helper.original_name],"complete supplied helper origin "+helper.name);
    need(helper.new_complete_body===C[helper.name],"complete supplied helper endpoint "+helper.name);
  }
  need(D.complete_new_installation_reader===C.read_installation,"complete new pure installation reader");
  const earlier=await read(D.explicit_context_successor.before);
  need(apply(earlier,D.explicit_context_successor.edits,false,"BASE3 successor")===current,"whole33f-to-current context forward");
  need(apply(current,D.explicit_context_successor.edits,true,"BASE3 successor")===earlier,"whole current-to33f context inverse");
  const oldContext=D.explicit_context_successor.parent_complete_context_body;
  need(parent.setup.includes(oldContext),"complete actual original ten-field parent predicates");
  const indented=oldContext.split("\n").map(x=>x?"    "+x:x).join("\n");
  need(indented===D.explicit_context_successor.parent_complete_context_body_in_new&&C.setup.includes('    if producer_context == "parent":\n'+indented),"parent environment gate retained as one complete branch");
  need(C.setup.includes('dict(os.environ) == {"PATH": os.defpath, "LANG": "C.UTF-8", "LC_ALL": "C.UTF-8"}'),"child exact original BASE3 gate");
  need(C.setup.includes('set(context) == set(FIELDS)')&&C.setup.includes('context = B.decode(custody.read(scope / "current-job.json", limit=1 << 20))'),"child complete saved parent record");
  need(C.main.includes('producer_context="child" if args.mode == "installation-read" else "parent"'),"only explicit pure reader enters child context");
  need(!/os\.environ\s*\[[^\]]+\]\s*=(?!=)|os\.environ\.(?:update|clear|pop|setdefault)\s*\(/.test(current),"no fabricated or injected GitHub environment");
  const sup=await read(D.explicit_context_successor.original_supervisor);
  need(sup.includes("env={'PATH': os.defpath, 'LANG': 'C.UTF-8', 'LC_ALL': 'C.UTF-8'}"),"original immutable supervisor actually supplies BASE3");
  need(!earlier.includes('producer_context="child"')&&earlier.includes('context = {key: os.environ[key] for key in FIELDS}'),"earlier missing-context source counterexample retained");
  need(C.phase_command.includes('stages = dict(W, programs=dict(W["programs"], functional=W["programs"]["base_functional"]))'),"first-five functional role explicitly maps to original smoke adapter");
  need(C.profile_phase_command.includes('entry("functional", site=True)')&&C.profile_phase_command.includes('flags = ["-I", "-B"] if site else ["-I", "-S", "-B"]'),"original three-smoke isolated site-enabled command flags");
  need(C.phase_command.includes('entry("workflow") + ["--mode", "installation-read"')&&!C.phase_command.includes('entry("variant_installer")'),"no second three-file variant insertion");
  need(C.phase_command.includes('return ["/bin/bash", str(root / W["programs"]["prepare"]["path"]),\n                str(root), str(scope / "reference-preparation")]'),"entire original private preparation command");
  need(same(W.programs.prepare,OLD.programs.prepare)&&W.original_preparation_verify_seconds===900&&W.private_reference_child_seconds===600,"original preparation900 and private600");
  const expectedPhases=["python-source","build","read","install","functional","variant-source","installation-read","prepare","heaviside","heaviside-read"],caps=[300,4200,600,600,600,600,600,2040,4200,600];
  need(same(W.ordered_phases,expectedPhases)&&same(expectedPhases.map(n=>W.phase_seconds[n]),caps),"exact ten ordered phases and original caps");
  for(const [name,seconds] of Object.entries(OLD.phase_seconds))need(W.phase_seconds[name==="variant-install"?"installation-read":name]===seconds,"unchanged original cap "+name);
  need(caps.reduce((a,b)=>a+b,0)===14340&&W.serial_phase_seconds===14340,"exact14340 critical path");
  need(W.workflow_seconds===OLD.workflow_seconds&&W.workflow_seconds===14700&&W.workflow_kill_grace_seconds===30,"original14700 and30 outer limits");
  need(W.workflow_step_minutes===247&&W.job_minutes===285,"original247 step and285 job limits");
  need(W.workflow_seconds-W.serial_phase_seconds===360&&W.workflow_step_minutes*60-W.workflow_seconds-30===90,"explicit360 outer and90 step residual bounds");
  need(functional.cases===52&&functional.primary_calls===104&&functional.reference_successes===100&&functional.shape_refusals===4&&functional.continuations===4&&functional.native_operations===108,"all fixed52/104/100/4/4/108");
  need(same(functional.phase_seconds,{source:600,"source-read":600,reference:2040,native:600})&&functional.serial_phase_seconds===3840,"original four inner phases3840 within4200");
  need(C.check_phase.includes('value["source_profile"] == "operator-inputs-gc-775ed"')&&C.check_phase.includes('value["client_variant"] == "i64-heaviside-v1"'),"old SOURCE19 labelled only as original historical client");
  need(C.read_installation.includes('B.same(final19, historical["complete_original19"])')&&C.read_installation.includes('source["complete_integrated_SOURCE_controls"]["complete_original_heaviside"]'),"whole original19 equality on actual final14 producer");
  need(C.read_installation.includes('N.read_installed_profile(A, inner, I, root, package, scope / "installation")')&&C.read_installation.includes('B.put_report(target, current)'),"actual full installed reader and unreduced saved result");
  for(const token of ['profile["runtime_counts"]','profile["source_runtime"]','profile["units"] == 53','profile["external_calls"] == 22463','profile["all44_original_objects_exact_each"] is True','profile["all108_tool_processes_stopped"] is True','profile["all114_product_instances_read"] is True','profile["all57_products_equal"] is True'])need(C.read_installation.includes(token),"current complete producer consumer "+token);
  for(const name of ["runtime_counts","source_runtime","units","external_calls","all44_original_objects_exact_each","all108_tool_processes_stopped","all114_product_instances_read","all57_products_equal"])need(PROD.read_profile.includes(name),"whole actual producer returns "+name);
  need(N.read_installed_profile.includes('source_profile_readback=dict(path=str(installation / "install-readback.json"),')&&N.read_installed_profile.includes('**A.identity(current_raw), value=current)'),"whole actual installed reader shape");
  need(F.bootstrap.includes("return N, A, custody, I, root, bodies, modules"),"seven-slot original functional bootstrap");
  for(const name of ["verify_stopped_phases","preserve_case_results","write_once_or_equal","emit"])need(C[name]===parent[name],"complete stopped/retention/emitter body "+name);
  need(C.run_workflow.includes('row["terminal"] = BW.run_phase(B, custody, S, argv, directory, seconds, root)')&&C.run_workflow.includes("complete_final_process_readback"),"same original supervisor and final complete stopped replay");
  need(C.run_workflow.includes('primary_failure=dict(type=type(error).__name__, message=str(error),')&&C.run_workflow.includes('report["retention_errors"].append')&&C.main.includes('return 0 if result["status"] == STATUS else 1'),"primary and retention failures remain failures");
  need(C.check_phase.includes('len(native["value"]["records"]) == 108')&&C.check_phase.includes('len(native["value"]["cases"]) == 52'),"all final original case and call records retained");
  need(same(W.case_ids,OLD.case_ids)&&same(W.layouts,OLD.layouts),"all original ordered case identities and layouts");
  need(same(W.emission_roles.slice(0,267),OLD.emission_roles)&&OLD.emission_role_count===267&&W.emission_role_count===272,"whole original267 roles plus five new");
  need(new Set(W.emission_roles.map(r=>r.role)).size===272&&new Set(W.emission_roles.map(r=>r.path)).size===272,"unique complete272 role roster");
  need(same(W.priority_roles.filter(r=>OLD.priority_roles.includes(r)),OLD.priority_roles),"entire old priority order preserved");
  need(W.priority_roles.every(r=>W.emission_roles.some(x=>x.role===r)),"all priority roles declared");
  need(W.console_bytes===OLD.console_bytes&&W.console_bytes===2097152&&same(W.programs.emitter_original,OLD.programs.emitter_original),"same one2MiB emitter");
  need(same(W.retained_files,OLD.retained_files)&&W.retained_files.length===68&&W.retained_commit===OLD.retained_commit&&W.retained_tree===OLD.retained_tree,"all original68 retained inputs and sole retained checkout");
  need(C.setup.includes('CURRENT')&&current.includes('CURRENT = ".operator-profile-current"')&&current.includes('RETAINED = ".operator-profile-retained"')&&current.includes('JOB = "public-heaviside-profile"'),"actual unchanged job and checkout names");
  need(PF.main.includes('context["GITHUB_JOB"] == "public-heaviside-profile"')&&PF.main.includes('compile(body, str(repository / relative), "exec", dont_inherit=True, optimize=0)'),"actual full preflight before project loading");
  const consumed=[...new Set([...current.matchAll(/\bW\["([^"]+)"\]/g),...preflight.matchAll(/\bW\["([^"]+)"\]/g)].map(x=>x[1]))].sort();
  for(const k of consumed)need(Object.hasOwn(W,k),"complete W literal top-level consumer "+k);
  const literalRoles=[...new Set([...current.matchAll(/\bW\["programs"\]\["([^"]+)"\]/g)].map(x=>x[1]))].sort();
  for(const k of literalRoles)need(Object.hasOwn(W.programs,k),"complete W literal program role "+k);
  const literalInputs=[...new Set([...current.matchAll(/\bW\["inputs"\]\["([^"]+)"\]/g)].map(x=>x[1]))].sort();
  for(const k of literalInputs)need(Object.hasOwn(W.inputs,k),"complete W literal input role "+k);
  need(same(W.profile_contract,D.complete_profile_contract)&&same(W.profile_contract.limits,installed.producer.all_original_limits)&&Object.keys(W.profile_contract.limits).length===14,"all original14 builder limits retained");
  need(W.source_semantics_commit===OLD.source_semantics_commit&&W.actual_oracle_build_commit===OLD.actual_oracle_build_commit&&W.qualification.source_version_equivalence_qualified===false,"separate source/reference-build boundary preserved");
  need(D.new_YAML_included===false&&D.root_owns_new_two_job_YAML===true,"root owns final two-job YAML");
  for(const v of Object.values(D.qualification))need(v===false,"no runtime or inherited qualification in static package");
  return {schema:"heptatorch.integrated-heaviside-profile.hosted-review.v1",status:"PASS_COMPLETE_HOSTED_HEAVISIDE_WORKFLOW_INTERFACE_ONLY",derivation:DERIVATION,complete_checks:checks,check_count:checks.length,whole_inputs:whole,whole_input_count:whole.length,whole_input_bytes:whole.reduce((n,p)=>n+p.bytes,0),complete_program_routes:routes,complete_input_fields:D.workflow_input.changed_complete_fields.map(e=>e.key),complete_W_literal_consumers:consumed,complete_W_literal_program_roles:literalRoles,complete_W_literal_input_roles:literalInputs,current_workflow:W.programs.workflow,current_preflight:W.programs.preflight,current_input:D.workflow_input.after,complete_current_runtime:W.files,current_census:D.census,original_populations:D.workloads,complete_context_contract:D.contexts,complete_budget_contract:D.budgets,complete_emission_contract:D.emission,actual_CPython:false,actual_HIA:false,actual_Torch:false,native_numeric_qualification:false,full_PyTorch_qualification:false,bounds:"Whole source/interface replay only. No numerical execution, protocol or memory tests, refs, Actions, log or artifact reads; YAML is a separate root deliverable."};
})
