async function reviewFinalZ(H,IO,G,R){
  const checks=[],bodies=new Map(),facts=[];
  const same=(a,b)=>JSON.stringify(a)===JSON.stringify(b);
  const clone=x=>JSON.parse(JSON.stringify(x));
  const serial=x=>JSON.stringify(x,null,2)+"\n";
  function need(ok,name,detail){if(!ok)throw Error("final Z review: "+name);checks.push({name,...(detail===undefined?{}:{detail})});}
  function pinValid(p){return p&&typeof p.path==="string"&&!p.path.startsWith("/")&&!p.path.split("/").some(x=>!x||x==="."||x==="..")&&/^[0-9a-f]{40}$/.test(p.blob_sha)&&Number.isSafeInteger(p.bytes)&&p.bytes>=0&&/^[0-9a-f]{64}$/.test(p.sha256);}
  function wanted(p){return {blob_sha:p.blob_sha,bytes:p.bytes,sha256:p.sha256};}
  async function read(p){need(pinValid(p),"complete safe pin "+(p?.path??"missing"));if(bodies.has(p.blob_sha))return bodies.get(p.blob_sha);const raw=await IO.read(p);need(same(H.identity(raw),wanted(p)),"whole body three identities "+p.path);bodies.set(p.blob_sha,raw);facts.push({path:p.path,...H.identity(raw)});return raw;}
  async function object(p){return JSON.parse(await read(p));}
  function regions(raw){const m=[...raw.matchAll(/^(?:def|class) ([A-Za-z_]\w*)\b/gm)];return Object.fromEntries(m.map((x,i)=>[x[1],raw.slice(x.index,m[i+1]?.index??raw.length)]));}
  function replay(raw,edits,inverse=false){let out=raw;for(const e of inverse?edits.slice().reverse():edits){const a=inverse?(e.after??e.new):(e.before??e.old),b=inverse?(e.before??e.old):(e.after??e.new),n=e.occurrences??e.count;need(typeof a==="string"&&a.length>0&&typeof b==="string"&&Number.isSafeInteger(n)&&n>0,"complete literal edit shape");need(out.split(a).length-1===n,"whole literal occurrence count");out=out.split(a).join(b);}return out;}
  function JSONReplay(raw,D,inverse=false){let doc=JSON.parse(raw);
    const get=p=>p.reduce((v,k)=>v[k],doc),set=(p,v)=>{if(p.length)get(p.slice(0,-1))[p.at(-1)]=v;else doc=v;};
    for(const e of inverse?D.operations.slice().reverse():D.operations){
      if(e.type==="replace"){need(same(get(e.path),inverse?e.new:e.old),"JSON exact replacement anchor");set(e.path,clone(inverse?e.old:e.new));}
      else if(e.type==="append"){const a=get(e.path);need(Array.isArray(a),"JSON exact array");
        if(inverse){need(a.length===e.before_length+e.suffix.length&&same(a.slice(e.before_length),e.suffix),"JSON complete inverse suffix");a.splice(e.before_length);}
        else{need(a.length===e.before_length,"JSON exact append length");a.push(...clone(e.suffix));}}
      else if(e.type==="order"){const a=get(e.path),keys=inverse?e.before_keys:e.after_keys;need(same(Object.keys(a),inverse?e.after_keys:e.before_keys),"JSON complete key order");set(e.path,Object.fromEntries(keys.map(k=>[k,a[k]])));}
      else{need(["add","remove"].includes(e.type),"closed JSON operation");const a=get(e.path.slice(0,-1)),key=e.path.at(-1),remove=(e.type==="remove")!==inverse,v=e.type==="remove"?e.old:e.new;if(remove){need(Object.hasOwn(a,key)&&same(a[key],v),"JSON whole deletion anchor");delete a[key];}else{need(!Object.hasOwn(a,key),"JSON fresh key");a[key]=clone(v);}}
    }
    if(inverse&&D.inverse_restores_original_object_key_orders){const orders=new Map(D.original_object_key_orders.map(x=>[JSON.stringify(x.path),x.keys]));function reorder(v,p=[]){if(Array.isArray(v))return v.map((x,i)=>reorder(x,p.concat(i)));if(v&&typeof v==="object"){const keys=orders.get(JSON.stringify(p));need(keys&&keys.length===Object.keys(v).length&&keys.every(k=>Object.hasOwn(v,k)),"JSON complete original inverse object schema");return Object.fromEntries(keys.map(k=>[k,reorder(v[k],p.concat(k))]));}return v;}doc=reorder(doc);}
    return serial(doc);
  }
  need(R.schema==="heptatorch.public-logical.final-current-hosted-review-input.v1","exact hosted review input schema");
  need(R.payloads.length===62&&new Set(R.payloads.map(x=>x.pin.path)).size===62,"all62 unique current pre-review payloads");
  for(const row of R.payloads)await read(row.pin);
  const C={};for(const[k,p]of Object.entries(R.core))C[k]=await read(p);
  const F=JSON.parse(C.fixture),N=JSON.parse(C.finite_source_input),W=JSON.parse(C.wrapper_input),E=JSON.parse(C.native_execution_input),X=JSON.parse(C.native_execution_contract),K=JSON.parse(C.component),S=JSON.parse(C.source_contract),D=JSON.parse(C.finite_driver_derivation),CL=JSON.parse(C.path_closure);
  const oldSource=await object(R.original_finite_source_input),oldDriver=await read(R.original_finite_driver);
  const Aready=await object(R.source_predecessor_READY),Yready=await object(R.wrapper_predecessor_READY);
  for(const [role,pin]of Object.entries(R.text_derivations)){
    const d=await object(pin),a=await read(d.before),z=await read(d.after);
    need(d.role===role&&same(d.after,R.core[role]),"correct complete source route "+role);
    need(replay(a,d.edits)===z&&replay(z,d.edits,true)===a,"full text forward and inverse "+role);
    const old=regions(a),now=regions(z);
    for(const row of d.unchanged_complete_regions){need(same(H.identity(row.complete_source),row.identity)&&a.includes(row.complete_source)&&z.includes(row.complete_source),"unchanged whole declaration "+role+"/"+row.name);}
  }
  for(const[role,pin]of Object.entries(R.JSON_derivations)){
    const d=await object(pin),a=await read(d.before),z=await read(d.after);
    need(d.role===role&&same(d.after,R.core[role]),"correct whole metadata route "+role);
    need(JSONReplay(a,d,false)===z&&JSONReplay(z,d,true)===a,"full metadata forward and inverse "+role);
  }
  const wfD=await object(R.workflow_derivation),wfOld=await read(wfD.before);
  need(replay(wfOld,wfD.edits)===C.workflow&&replay(C.workflow,wfD.edits,true)===wfOld,"complete five-to-seven-step workflow forward and inverse");
  for(const route of K.complete_code_routes){const a=await read(route.before),z=await read(route.after);need(replay(a,route.edits)===z&&replay(z,route.edits,true)===a,"complete original native code ancestry "+route.after.path);}
  need(K.complete_code_routes.length===4,"all four current native source ancestor routes");
  need(replay(oldDriver,D.edits)===C.finite_driver&&replay(C.finite_driver,D.edits,true)===oldDriver,"whole finite driver forward and inverse");
  for(const row of D.protected_complete_definitions.concat(D.protected_complete_regions)){
    const identity={blob_sha:row.blob_sha,bytes:row.bytes,sha256:row.sha256};
    need(same(H.identity(row.complete_body),identity)&&oldDriver.includes(row.complete_body)&&C.finite_driver.includes(row.complete_body),"complete original finite function/tail "+row.name);
  }
  need(D.protected_complete_definitions.length===18&&D.protected_complete_regions.length===2,"all18 finite functions and2 complete supervision/cleanup tails");
  need((oldDriver.match(/\b600\b/g)||[]).length===(C.finite_driver.match(/\b600\b/g)||[]).length&&D.original600_seconds_count_before===5&&D.original600_seconds_count_after===5,"all five original600-second constraints retained");
  const Af=await object(Aready.core.fixture),common=await object(F.common_build_fixture);
  need(F.files.length===967&&F.files.filter(p=>p.path.endsWith(".py")).length===362&&F.complete_fixed_file_count===967&&F.complete_fixed_Python_file_count===362,"all967 canonical inputs and362 whole Python bodies");
  need(same(F.files.slice(0,Af.files.length),Af.files)&&Af.files.length===862,"all862 original SOURCE input pins and order unchanged");
  const registry=new Map(F.files.map(p=>[p.path,p]));
  need(registry.size===967&&common.files.length===863,"unique canonical and current common registries");
  for(const p of common.files)need(same(registry.get(p.path),p),"all current common fixed inputs included "+p.path);
  need(same(F.current_native_activation,R.core.activation_guard)&&same(F.programs.runtime_candidate,R.core.runtime)&&same(F.programs.package_verifier,R.core.verifier)&&same(F.programs.qualifier,R.core.qualifier)&&same(F.programs.stage_package,R.core.stage),"exact final Runtime/verifier/qualifier/stager/guard pins");
  need(F.admitted_composition===null&&F.native_execution_enabled===false&&F.native_constructor_enabled===false,"SOURCE fixture grants no actual native permission");
  need(F.method_source_control_names.length===322&&F.composition_source_control_names.length===18&&F.report_json_boundary_control_names.length===7,"all original322 methods18 compositions7 JSON boundaries");
  need(S.fields.complete_file_count===967&&S.fields.complete_python_count===362&&S.fields.staging_complete_files===30&&S.fields.canonical_held_guard_control_count===34&&S.fields.current_native_context_rejection_count===12,"exact final source-contract population");
  need(S.complete_control_groups.canonical_held_guard_controls.length===34&&S.complete_control_groups.current_native_context_controls.length===12,"all34 default refusals plus12 new context shape controls");
  const oldRegions=regions(await read(Aready.core.source_controls)),newRegions=regions(C.source_controls);
  for(const name of ["need","identity","wanted","decode","encode","physical","whole","write","error_record","Inputs","SourceInterrupted","interrupt"])
    need(oldRegions[name]===newRegions[name],"whole unchanged original SOURCE custody "+name);
  const bins=F.files.filter(p=>p.path.startsWith(W.original_binary_prefix));
  need(bins.length===23&&bins.reduce((n,p)=>n+p.bytes,0)===131192&&same(bins.filter(p=>p.bytes===0),[W.original_empty_binary]),"all23 binary declarations and one exact zero-byte exception");
  const sourceReg=new Map(N.files.map(p=>[p.path,p]));
  need(N.files.length===996&&sourceReg.size===996&&N.files.filter(p=>p.path.endsWith(".py")).length===364&&N.control_names.length===81&&new Set(N.control_names).size===81,"finite SOURCE996/364 and81 unique controls");
  need(same(N.files.slice(0,oldSource.files.length),oldSource.files)&&oldSource.files.length===701&&same(N.control_names.slice(0,55),oldSource.control_names),"all701 original SOURCE inputs and55 control names retained in order");
  const oldFiniteSource=await read(R.original_finite_source),oldFR=regions(oldFiniteSource),newFR=regions(C.finite_source_controls);
  for(const name of ["need","identity","wanted","decode","whole","error_record","replay","definitions","source_module","reject"])
    need(oldFR[name]===newFR[name]||(name==="reject"&&newFR[name]===oldFR[name]+"\n"),"whole original finite SOURCE helper with explicit trailing separator "+name);
  need(C.finite_source_controls.includes('original.run(root, old_input, ORIGINAL_INPUT, output/"original-f58")')&&C.finite_source_controls.includes('old_report["passed_controls"] == len(old_report["controls"]) == 55'),"actual original55 SOURCE called and full report retained separately");
  need(C.finite_source_controls.includes('exec(compile(unit, driver.__file__, "exec", dont_inherit=True, optimize=0), namespace)')&&C.finite_source_controls.includes('parser.parse_args(argv[argv.index("child"):])'),"complete parser and actual three-child argv AST control paths");
  const keys=Object.keys(R.plans);need(same(keys,Object.keys(R.numeric))&&same(keys,Object.keys(N.numeric_fixtures))&&same(keys,Object.keys(E.numeric_fixtures))&&keys.length===8,"eight exact operation/family tables");
  let sums={calls:0,reference:0,cold:0,native:0,torch:0};
  for(const key of keys){
    const raw=await read(R.plans[key]),oldRaw=await read(oldSource.plans[key]),plan=JSON.parse(raw),n=await object(R.numeric[key]),route=await object(R.numeric_routes[key]);
    need(raw===oldRaw&&same(wanted(R.plans[key]),wanted(oldSource.plans[key])),"byte-identical original finite plan "+key);
    need(same(route.after,R.numeric[key])&&same(route.before,oldSource.numeric_fixtures[key]),"exact original numeric fixture route "+key);
    const beforeRaw=await read(route.before),before=JSON.parse(beforeRaw),next=clone(before);
    for(const e of route.changes){need(Object.hasOwn(next,e.field)===e.before_present&&(!e.before_present||same(next[e.field],e.before)),"numeric full field before "+key+"/"+e.field);if(e.after_present)next[e.field]=clone(e.after);else delete next[e.field];}
    need(before.files.length===route.retained_original_files&&before.files.length===692,"all original692 numeric rows "+key);
    next.files=next.files.concat(clone(route.appended_files));
    const ordered=Object.fromEntries(route.after_key_order.map(k=>[k,next[k]]));
    need(serial(ordered)===await read(route.after),"numeric whole forward "+key);
    const inverse=clone(ordered);
    need(same(inverse.files.slice(692),route.appended_files),"numeric exact inverse suffix "+key);inverse.files.splice(692);
    for(const e of route.changes.slice().reverse()){need(Object.hasOwn(inverse,e.field)===e.after_present&&(!e.after_present||same(inverse[e.field],e.after)),"numeric full inverse field "+key+"/"+e.field);if(e.before_present)inverse[e.field]=clone(e.before);else delete inverse[e.field];}
    need(serial(Object.fromEntries(route.before_key_order.map(k=>[k,inverse[k]])))===beforeRaw,"numeric whole inverse "+key);
    need(n.files.length===979&&new Set(n.files.map(p=>p.path)).size===979&&n.files.filter(p=>p.path.endsWith(".py")).length===364&&same(n.files.slice(0,692),before.files),"current979/364 numeric input closure "+key);
    for(const p of n.files)need(same(sourceReg.get(p.path),p),"current finite SOURCE contains numeric fixed pin "+key+"/"+p.path);
    need(same(n.composition,E.composition)&&same(n.public_source_fixture,R.core.fixture)&&same(n.programs.driver,R.core.finite_driver)&&same(n.plan,R.plans[key])&&n.child_timeout_seconds===600&&n.default_admitted_composition===null&&n.composition_is_expectation_pending_current_context===true,"current numeric composition is an expectation only "+key);
    for(const name of ["actual_CPython","actual_native","actual_Torch","actual_HIA_compiler","numerical_qualification_claimed","old_ATen_qualification_transferred","old_image_qualification_transferred","full_domain_qualification"])need(n[name]===false,"no preclaimed qualification "+key+"/"+name);
    sums.calls+=plan.paired_case_count;sums.reference+=plan.native_reference_comparisons;sums.cold+=plan.native_cold_consistency_checks;sums.native+=plan.native_children;sums.torch+=plan.reference_children;
    need(plan.whole_public_refusal_owner_equality_required===true&&plan.tracked_refusal_rows_may_not_be_omitted===true,"complete strict Owner/refusal scope "+key);
  }
  need(same(sums,{calls:840,reference:1680,cold:840,native:16,torch:8}),"entire original1680 reference840 cold population");
  need(E.original_limits.probe_relocations===31896&&E.original_limits.main_relocations===31889&&E.original_limits.strict_relocation_upper_bound===32768&&E.original_limits.maximum_stack_path_bytes===8384512&&E.original_limits.required_stack_upper_bound===8388608&&E.original_limits.reserved_stack_bytes===4096,"original relocation and stack limits");
  need(K.native_counts.probe_relocations===31896&&K.native_counts.objects_per_cold===64&&K.native_counts.cold_builds===2&&K.finite_counts.child_seconds===600,"complete native two-cold and finite scope retained");
  const dr=regions(C.finite_driver),gr=regions(C.activation_guard),st=regions(C.stage),qr=regions(C.qualifier);
  need(C.finite_driver.includes("ADMITTED_COMPOSITION = None")&&C.finite_driver.includes("CURRENT_CONTEXT = None")&&dr.main.indexOf('if args.mode == "source":')<dr.main.indexOf("bind_current_activation(args)"),"source mode stays separate and every numeric mode binds live context");
  need(dr.bind_current_activation.indexOf("activation.require_current_native_context")<dr.bind_current_activation.indexOf("ADMITTED_COMPOSITION = copy.deepcopy"),"complete actual gate before setting current process composition");
  need(gr.environment_context.includes("sys.flags.no_site == (0 if reference_only else 1)")&&dr.collect.includes('flags = ["-I","-B"] if backend == "torch" else ["-I","-S","-B"]'),"original reference -I-B and native -I-S-B flags");
  for(const field of ["native-repository","build","source","base-source","original-native"]){
    need(dr.main.includes('"'+field+'"')&&dr.collect.includes('"--'+field+'"')&&X.argument_mapping.some(r=>r.cli==="--"+field),"all parent/parser/child/callee native argument joins "+field);
  }
  need(dr.main.includes('dest="dtype_installation"')&&dr.main.includes('dest="dtype_qualification"')&&st.dtype_inputs.includes("args.dtype_installation")&&st.dtype_inputs.includes("args.dtype_qualification"),"original CLI installation and qualification bind actual dtype callee names");
  need(st.stage_candidate.includes('dtype_receipt["dtype_runtime_directories"]')&&st.stage_candidate.includes("args.dtype_a.absolute()")&&st.stage_candidate.includes("args.dtype_b.absolute()"),"both explicit dtype cold paths match actual installation receipt");
  for(const fn of ["stage_candidate","load_candidate","execute_public_package"])need(st[fn].includes("canonical_source_context=None")&&st[fn].includes("if canonical_source_context is None:")&&st[fn].includes("require_native_context(root, I, canonical_source_context)"),"default refusal and actual context in complete stage API "+fn);
  need(qr._complete_logical_tracked_native_admit.includes("builder.bind_current_build_authorization(build_I, build_fixture_raw, inputs)")&&qr._complete_logical_tracked_native_admit.includes("builder.admit_candidate"),"public complete same-job build authorization API before original admission");
  need(gr.actual_common_build.includes("builder.bind_current_build_authorization(I, fixture_raw, inputs)")&&gr.actual_common_build.includes("gate.bind_terminal")&&gr.actual_common_build.includes("gate.require_success")&&gr.actual_common_build.includes("gate.validate_build_directory"),"full independently reread common authorization, supervisor, child and cold outputs");
  need(gr.canonical_source.includes("S.validate_complete_report")&&gr.canonical_source.includes("G.validate_report")&&gr.canonical_source.includes("G.validate_protocol")&&gr.canonical_source.includes("G.validate_exit"),"complete final SOURCE consumer reports reread before each actual native context");
  need(gr.execution_input.includes('whole(roots["canonical"] / pin["path"], pin, 1048576)')&&gr.execution_input.includes("for root in roots.values():"),"whole native run declaration in three current checkouts");
  need(E.default_native_admission===null&&E.same_job_SOURCE_required===true&&E.numerical_qualification===false&&same(E.canonical_fixture,R.core.fixture)&&same(E.canonical_wrapper_input,R.core.wrapper_input)&&same(E.numeric_source_input,R.core.finite_source_input),"closed pending native execution input");
  need(X.integrated_actual_eight_family_workflow_still_required===true&&X.independent_SOURCE_workflow_is_not_native_permission===true&&same(X.execution_input,R.core.native_execution_input),"separate pending native integration contract without SOURCE qualification transfer");
  need(X.exact_stage_order.map(x=>x.order).join(",")==="1,2,3,4,5,6,7"&&X.exact_stage_order[2].common_admit_must_precede_baseline_activation===true&&X.exact_stage_order[3].allowed_changed_baseline_fields===3,"common admit then controls then original baseline activation/prepared SOURCE before current build");
  for(const row of X.finite_commands){
    const key=row.operation+"/"+row.family,argv=row.collect_argv;
    need(same(row.current_fixture,R.numeric[key])&&row.source_argv.includes(R.core.finite_source_input.sha256)&&argv.includes(R.numeric[key].sha256)&&argv.includes(R.core.native_execution_input.sha256),"whole exact finite command bindings "+key);
    need(row.source_timeout_seconds===600&&row.per_original_child_seconds===600&&row.source_kill_after_seconds===30&&!row.copied_or_cross_family_SOURCE_report_allowed,"own fresh SOURCE and original child budgets "+key);
  }
  const wp=new Map(W.files.map(p=>[p.path,p]));
  need(W.files.length===1001&&wp.size===1001&&W.files.filter(p=>p.path.endsWith(".py")).length===367&&same(W.files.slice(0,967),F.files),"whole1001/367 wrapper with original967 ordered prefix");
  for(const p of N.files)need(same(wp.get(p.path),p),"full current finite SOURCE closed in wrapper "+p.path);
  need(W.complete_stopped_console_roles.length===32&&new Set(W.complete_stopped_console_roles.map(x=>x.role)).size===32&&W.console_limit_bytes===2097152,"all32 roles one unchanged total console budget");
  const emit=regions(C.post_stop_emitter).main;
  need(emit.includes('module.LIMIT == 2 * 1024 * 1024')&&emit.includes("module.emit_complete_or_index(scope, roles, sys.stdout.buffer)")&&emit.includes('index["partial_JSON_payload_emitted"] is False'),"original complete framed emitter and no partial JSON");
  const sourceGate=regions(C.source_gate),finiteGate=regions(C.finite_source_gate);
  need(sourceGate.gate_controls.includes('len(rows) == 13')&&finiteGate.rejection_controls.includes('len(rows) == 8'),"13 original canonical plus8 independent finite postgate refusals");
  need(finiteGate.validate_reports.includes('len(expected) == 997')&&finiteGate.validate_reports.includes('report["complete_original55_report"] == dict(fact=original_fact(old_fact), value=old)')&&finiteGate.validate_reports.includes('old["complete_inputs_before"] == old["complete_original_inputs_after"] == old_expected'),"complete original55 report and both sets of physical input receipts");
  need(!finiteGate.run.includes('whole(scope/"finite-gate.stdout"')&&!finiteGate.run.includes('whole(scope/"finite-gate.stderr"'),"finite postgate does not read its own still-active streams");
  const sparseStart=C.workflow.indexOf("          sparse-checkout: |\n"),sparseEnd=C.workflow.indexOf("      - name: ",sparseStart);
  const checkout=[...C.workflow.slice(sparseStart,sparseEnd).matchAll(/^            \/(.+)$/gm)].map(x=>x[1]);
  const expectedCheckout=[...new Set([...W.files.map(p=>p.path),R.core.wrapper_input.path,R.core.workflow.path])].sort();
  need(same(checkout,expectedCheckout)&&checkout.length===1003&&C.workflow.includes("path: .canonical-source"),"complete1003-path actual source checkout and explicit cwd");
  need((C.workflow.match(/^      - name: /gm)||[]).length===7&&(C.workflow.match(/--kill-after=30s 600s/g)||[]).length===2&&(C.workflow.match(/--kill-after=30s 120s/g)||[]).length===2,"exact seven steps and both600/120-second processes with30-second grace");
  need((C.workflow.match(/actions\/upload-artifact@ea165f8d65b6e75b540449e92b4886f43607fa02/g)||[]).length===1&&C.workflow.includes("include-hidden-files: true")&&C.workflow.includes("compression-level: 0"),"one complete original raw artifact");
  need(C.workflow.includes("contents: read")&&!C.workflow.includes("contents: write")&&!C.workflow.includes("GITHUB_TOKEN")&&!C.workflow.includes("workflow_dispatch:"),"SOURCE-only read permission and no hidden trigger/token path");
  for(const p of [R.core.source_controls,R.core.fixture,R.core.verifier,R.core.execution_contract,R.core.source_gate,R.core.post_stop_emitter,R.core.wrapper_input,R.core.finite_source_controls,R.core.finite_source_input,R.core.finite_source_gate])need(C.workflow.includes(p.sha256+"  "+p.path),"whole shell pin check "+p.path);
  need(CL.records.length===1019&&CL.baseline.unchanged===958&&CL.baseline.new===61&&same(CL.actual_SOURCE_checkout.files,checkout),"entire actual checkout and baseline closure");
  await G.tree(R.baseline.tree);
  for(const row of CL.records){const actual=await G.readPath(R.baseline.tree,row.path);need((actual?.sha??null)===(row.before?.blob_sha??null)&&(!actual||actual.mode===row.before.mode),"exact current tree path "+row.path);if(row.before)need(row.before.blob_sha===row.expected.blob_sha,"fixed historical Git identity "+row.path);else need(R.payloads.some(p=>same(p.pin,row.expected)),"fresh candidate exact identity "+row.path);}
  need(CL.original_binary.unverified_or_rejected_prior_connector_records.length===3&&CL.original_binary.all23_required_again_in_actual_SOURCE===true,"original binary transport limits remain explicit; actual checkout whole read required");
  const declarations=[];let currentClass=null;
  for(const line of C.runtime.split("\n")){
    const c=line.match(/^class (\w+)\b/);if(c){currentClass=c[1];continue;}
    const top=line.match(/^def (\w+)\(/);if(top){currentClass=null;declarations.push(top[1]);continue;}
    if(/^\S/.test(line)&&!line.startsWith("#")&&!line.startsWith("@")&&!/^\s*$/.test(line))currentClass=null;
    const method=line.match(/^    def (\w+)\(/);if(method&&currentClass)declarations.push(currentClass+"."+method[1]);
  }
  need(declarations.length===216&&new Set(declarations).size===215&&declarations.filter(x=>x==="Tensor.grad").length===2,"hosted declaration census preserves216 occurrences215 names and both accessors");
  return {schema:"heptatorch.public-logical.final-current-hosted-review.v1",status:"PASS_COMPLETE_HOSTED_REPLAY_PENDING_ACTUAL_FINAL_SOURCE_AND_NATIVE",
    scope:{hosted_JS_only:true,actual_CPython:false,actual_native:false,actual_Torch:false,logs_artifacts_upstream_GETs:0,ref_writes:0,CI_actions:0},
    baseline:R.baseline,complete_checks:checks,passed_checks:checks.length,whole_text_bodies:facts,
    whole_text_body_count:facts.length,whole_text_body_bytes:facts.reduce((n,p)=>n+p.bytes,0),
    core_inputs:967,core_Python:362,finite_input:996,finite_Python:364,wrapper_inputs:1001,wrapper_Python:367,
    original_finite_counts:sums,actual_SOURCE_checkout_paths:1003,complete_source_scope_only:true,
    pending_actual_final_Z_SOURCE:true,pending_actual_common_build:true,pending_integrated_native_workflow:true,native_qualification_granted:false};
}
