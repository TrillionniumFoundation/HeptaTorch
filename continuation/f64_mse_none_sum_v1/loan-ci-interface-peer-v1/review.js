return async function review(input, readWhole, U, G) {
  const checks=[], sources={}, pins={};
  function need(ok,label){if(!ok)throw new Error(label);checks.push(label);}
  function eq(a,b){const canonical=x=>Array.isArray(x)?x.map(canonical):x&&typeof x==="object"?Object.fromEntries(Object.keys(x).sort().map(k=>[k,canonical(x[k])])):x;return JSON.stringify(canonical(a))===JSON.stringify(canonical(b));}
  function has(role,needle,label){need(sources[role].includes(needle),label);}
  function pair(pin){return {bytes:pin.bytes,sha256:pin.sha256};}
  for(const row of input.sources){
    need(!Object.hasOwn(sources,row.role),"unique input role "+row.role);
    const raw=await readWhole(row.pin);
    need(typeof raw==="string" && eq(U.identity(raw),pair(row.pin)) && G(raw,U)===row.pin.blob_sha,
         "whole source identity "+row.role);
    sources[row.role]=raw;pins[row.role]=row.pin;
  }
  const W=sources.loan_native_workflow,A=sources.loan_activation_source,T=sources.loan_toolchain;
  const cfg=JSON.parse(sources.loan_toolchain_contract),N=JSON.parse(sources.loan_native_contract);
  const M=JSON.parse(sources.loan_consumer_map),R=JSON.parse(sources.loan_production_roster);
  const steps=[...W.matchAll(/^      - name: ([^\n]+)\n/gm)].map((m,i,all)=>({
    ordinal:i+1,name:m[1],body:W.slice(m.index,all[i+1]?.index??W.length)}));
  need(steps.length===14,"fourteen exact workflow steps");
  const names=steps.map(x=>x.name);
  const expectedNames=[
    "Check out this exact commit and all fixed SOURCE ancestry",
    "Check out the original fixed HIA toolchain sources",
    "Compile exact sources and execute finite SOURCE activation controls",
    "Execute complete own3997 SOURCE and activate only its three contract fields",
    "Prepare the same source and require original source admission before any compiler",
    "Prepare and verify the original complete private reference environment",
    "Prepare exact original wheel entities and same-execution installation report roles",
    "Build and verify fresh bootstrap tools under the original supervisor",
    "Build and verify fresh session tools under the original supervisor",
    "Build and verify fresh runtime tools under the original supervisor",
    "Compile the exact repaired unit49 before the complete cold-image gate",
    "Execute both cold images and every original low-level native and reference predicate",
    "Emit complete bounded failed compiler and native process text",
    "Preserve all SOURCE activation toolchain and native outputs including failures"];
  need(eq(names,expectedNames),"exact SOURCE then three tools then unit49 then full gate order");
  const runs=steps.filter(s=>s.body.includes("        run: |\n")).map(s=>{
    const at=s.body.indexOf("        run: |\n")+"        run: |\n".length;
    const lines=s.body.slice(at).split("\n"), body=[];
    for(const line of lines){if(line && !line.startsWith("          "))break;body.push(line.startsWith("          ")?line.slice(10):"");}
    const raw=body.join("\n").replace(/\n*$/,"\n");
    return {ordinal:s.ordinal,characters:raw.length,bytes:U.identity(raw).bytes};
  });
  need(runs.length===11 && runs.every(x=>x.characters<=21000),"eleven decoded run scalars stay within 21000 characters");
  has("loan_native_workflow","timeout-minutes: 360","job keeps original 360 minute deadline");
  has("loan_native_workflow","cancel-in-progress: false","no automatic cancellation");
  has("loan_native_workflow","if: github.repository == 'TrillionniumFoundation/HeptaTorch' && github.ref == 'refs/heads/hia/continuation-20261215'","exact repository and continuation branch");
  need(!W.includes("if: false")&&!W.includes("continue-on-error"),"no disabled gate or continue-on-error bypass");
  has("loan_native_workflow","contents: read","read-only job permissions");
  has("loan_native_workflow","ref: \u0024{{ github.sha }}","exact current checkout head");
  has("loan_native_workflow","sparse-checkout-cone-mode: false","explicit noncone sparse checkout");
  for(const path of ["/tools/","/tests/","/compatibility/","/validation/","/reports/","/continuation/"])
    need(steps[0].body.includes("            "+path+"\n"),"required complete sparse root "+path);
  need(steps[1].body.includes("ref: "+cfg.upstream_commit+"\n")&&steps[1].body.includes("path: upstream"),"fixed upstream checkout and explicit location");
  need(cfg.active_repository==="GITHUB_WORKSPACE" && W.includes('--repository "\u0024GITHUB_WORKSPACE"'),"single-unit actual repository matches current checkout");
  const producerPairs=[["activation_controller","loan_activation_source"],["controller","loan_toolchain"],["activation_controls","loan_activation_controls"],["native_template","loan_native_contract"],["consumer_map","loan_consumer_map"],["unit49_diagnostic","compile_unit49_R2"]];
  for(const [field,role]of producerPairs)need(eq(cfg[field],pins[role]),"config binds exact source "+field);
  for(const [role,path]of [["loan_native_workflow",".github/workflows/hia-unified3997-f64-mse-reductions-loan-native.yml"],["loan_activation_source",cfg.activation_controller.path],["loan_toolchain",cfg.controller.path],["loan_toolchain_contract",pins.loan_toolchain_contract.path]]){
    const row=R.rows.find(x=>x.path===path);need(!!row&&eq(row.after,pins[role]),"complete production roster role "+role);
  }
  need(eq(cfg.native_tools,N.tools)&&eq(cfg.candidate_source,N.candidate_source),"exact image and fixed native tools");
  need(cfg.candidate_source.bytes===13248048&&cfg.candidate_source.sha256==="5e08f99b2ff3d9f6d178d4aee277f7730eb490fc3a29e00c6c6ef16783d53fa2","new loan source identity");
  need(N.native_execution_enabled===false&&N.actual_source_qualification===null&&N.actual_native_image===null&&N.native_qualification===null,"immutable native template remains unqualified");
  const compileRows=[...["source_checker","lineage","lineage_controls","typed_calls","consumer_checker"].map(k=>M[k]),...Object.entries(M.native_files).filter(([k])=>k.endsWith(".py")).map(([,v])=>v),...["controller","activation_controller","activation_controls"].map(k=>cfg[k]),...Object.entries(cfg.runtime_builder_sources).filter(([k])=>k.endsWith(".py")).map(([,v])=>v),cfg.unit49_diagnostic];
  need(compileRows.length===23&&new Set(compileRows.map(x=>x.path)).size===23,"actual compile population is 23 unique complete source files");
  need(compileRows.some(x=>eq(x,cfg.unit49_diagnostic)),"full 8d8e script belongs to compile population");
  has("loan_native_workflow","compile(raw,str(path),\"exec\",dont_inherit=True,optimize=0)","all listed actual source bytes compiled without import");
  has("loan_native_workflow","hashlib.sha1(b\"blob \"+str(len(raw)).encode(\"ascii\")+b\"\\0\"+raw).hexdigest() == pin[\"blob_sha\"]","compile loop verifies Git as well as byte length and SHA256");
  for(const value of [cfg.activation_controller.sha256,cfg.controller.sha256,cfg.activation_controls.sha256,cfg.native_template.sha256,cfg.unit49_diagnostic.sha256,pins.loan_toolchain_contract.sha256])
    need(W.includes(value),"workflow binds complete fixed SHA "+value);
  for(const flag of ["--phase","--contract-sha256","--toolchain-contract-sha256","--commit","--scope"])
    need(A.includes('p.add_argument("'+flag+'"'),"actual activation CLI flag "+flag);
  has("loan_activation_source",'choices=("activate", "prepared")',"two real activation phases");
  for(const fact of ['os.environ.get("GITHUB_SHA") == commit','os.environ.get("GITHUB_REPOSITORY") == config["repository"]','os.environ.get("GITHUB_WORKFLOW") == config["workflow_name"]','os.environ.get("GITHUB_JOB") == "native"','os.environ.get("GITHUB_REF") in config["allowed_refs"]','head == (commit + "\\n").encode("ascii")','Path(os.environ["GITHUB_WORKSPACE"]).resolve(strict=True) == C.ROOT'])
    need(A.includes(fact),"same-run current context predicate "+fact);
  has("loan_activation_source",'returned is None and C.encode(value) == raw',"None-return SOURCE protocol with whole canonical report");
  has("loan_activation_source",'checker.validate_complete_source_report(value, source, binder)',"complete SOURCE semantic admission remains called");
  has("loan_activation_source",'set(changed) == set(ACTIVE_FIELDS) and len(changed) == 3',"only three native activation fields");
  has("loan_activation_source",'C.encode(restored) == template_raw',"whole native template inverse");
  has("loan_activation_source",'build.source_admission(spec, scope / "prepared-source", inputs)',"original source admission before compiler");
  has("loan_activation_source",'type(returned) is dict and returned == qualification',"actual source admission return is one qualification dict");
  has("loan_activation_source",'original_source(config, template, scope, output, inputs, report)',"full source executed before activation");
  need(A.indexOf("report_pin = original_source(")<A.indexOf("os.replace(staged, template_path)"),"source fully admitted before active replacement");
  for(const flag of ["--phase","--contract-sha256","--toolchain-contract-sha256","--upstream","--root"])
    need(T.includes('parser.add_argument("'+flag+'"'),"actual toolchain CLI flag "+flag);
  need(eq(cfg.fresh_phases,["bootstrap","session","runtime"]),"fixed three-phase sequence");
  for(let i=0;i<3;i++)need(steps[7+i].body.includes("--phase "+cfg.fresh_phases[i])&&steps[7+i].body.includes('--upstream "\u0024GITHUB_WORKSPACE/upstream" --root "\u0024MSE3997_SCOPE/toolchain"'),"toolchain phase maps exact paths "+cfg.fresh_phases[i]);
  has("loan_toolchain",'native["native_execution_enabled"] is True',"tools reject disabled template");
  has("loan_toolchain",'terminal["native_source_qualification"]==native["actual_source_qualification"]',"tools bind every prior phase to identical SOURCE qualification");
  has("loan_toolchain",'receipt=S.execute(argv,process_dir,1800,cwd=C.ROOT)',"original outer toolchain supervisor 1800 seconds");
  has("loan_toolchain",'"--phase-timeout","600"',"original bootstrap phase timeout 600");
  has("loan_toolchain",'row["deadline_seconds"]==120',"original runtime tool processes 120 seconds");
  need(cfg.outer_supervisor_seconds===1800&&cfg.original_bootstrap_phase_seconds===600&&cfg.original_tool_process_seconds===120,"declared and actual tool limits equal");
  need(cfg.upstream_support_sources===413&&cfg.fresh_runtime_input_copies===427&&cfg.runtime_stack_inputs.length===12,"complete original runtime input census");
  has("loan_toolchain",'len(copies)==427 and len({row["destination"] for row in copies})==427',"427 actual whole input copies enforced");
  for(const [name,pin]of Object.entries(cfg.runtime_builder_sources)) {
    const role=name.endsWith("/build.py")?"loan_runtime_build_py":name.endsWith("/source.py")?"loan_runtime_source_py":"loan_runtime_native-lock_json";
    need(eq(pin,pins[role]),"runtime builder alias exact whole identity "+name);
  }
  has("loan_toolchain",'builder=HERE/"basis/runtime_linker_image16_v1/build.py"',"runtime alias actual invocation");
  has("loan_runtime_build_py","helper_raw = bind(HERE / 'source.py', PINS['derivation'])","alias helper resolved beside exact builder");
  for(const flag of ["--inputs","--output","--lock"])has("loan_runtime_build_py","'"+flag+"'","runtime alias supports CLI "+flag);
  for(const flag of ["--upstream","--output","--phase-timeout"])has("loan_bootstrap",'"'+flag+'"',"bootstrap supports CLI "+flag);
  has("loan_session_builder",'("upstream", "stack-build", "output")',"session supports all path CLI flags");
  has("loan_session_builder",'"--lock"',"session supports immutable lock CLI");
  const locked=JSON.parse(sources["loan_runtime_native-lock_json"]);
  need(eq(locked.native,cfg.native_tools.runtime_linker),"runtime alias original output native lock");
  need(locked.source_helper_sha256===pins.loan_runtime_source_py.sha256,"runtime helper and lock complete source join");
  for(const flag of ["repository","compiler","output"])has("compile_unit49_R2",'"'+flag+'"',"unit49 parser accepts "+flag);
  has("compile_unit49_R2",'default="supervise"',"unit49 parent phase default");
  has("compile_unit49_R2",'S.execute(argv, process_root, 150, cwd=ROOT, mirror_stderr=True)',"unit49 original supervisor parent150");
  has("compile_unit49_R2",'timeout=120',"unit49 compiler child120");
  has("compile_unit49_R2",'emit_complete_text(name, body)',"full compiler text emitted before adjudication");
  need(steps[10].body.includes('--compiler "\u0024MSE3997_SCOPE/toolchain/bootstrap/hepta-stack-budget/native/stack-module-compiler"')&&steps[10].body.includes('--output "\u0024MSE3997_SCOPE/unit49-compile"'),"unit49 uses fresh original fixed compiler and distinct fresh output");
  for(const needle of ['"source", "compiler", "session-linker", "runtime-linker"','"runtime-tool-report", "reference-python", "output"','p.add_argument("--contract-sha256", required=True)'])
    has("loan_native_gate",needle,"full native gate actual CLI "+needle);
  has("loan_native_workflow",'--runtime-tool-report "\u0024MSE3997_SCOPE/toolchain/runtime/build.json"',"gate whole fresh runtime report");
  has("loan_native_workflow",'--reference-python "\u0024RUNNER_TEMP/hia-dtype-properties-runtime/private-reference/bin/python3.12"',"gate exact private interpreter");
  has("loan_native_gate",'actual_two_cold_processes=130, actual_probe_preparation_processes=2',"original130+2 cold population still required");
  has("loan_native_gate",'actual_application_sessions=110, actual_owned_entry_seed_sessions=2',"both55 and owned seed population");
  has("loan_native_gate",'actual_owned_entry_processes=17, actual_reference_processes=1',"original17 and82-reference pipeline retained");
  need(steps[12].body.includes("if: failure()")&&steps[13].body.includes("if: always()"),"failure diagnostics then unconditional complete archive");
  for(const path of ["build/unified3997-loan-native/","build/unified3997-loan-native-prerequisites/","hia-dtype-properties-runtime/","build/pytorch-reference-wheel.whl","build/pytorch-reference-installed/","build/pytorch-install.json","build/pytorch-reference-support-install.json"])
    need(steps[13].body.includes(path),"whole artifact includes exact role "+path);
  return {schema:"heptatorch.unified3997.loan-ci-interface-peer.v1",
    status:"PASS_FINITE_SOURCE_CLI_AND_SAME_RUN_CONTEXT_NO_NEW_CONFIRMED_BLOCKER",
    checks:checks.length,complete_checks:checks,complete_inputs:input.sources,
    workflow_steps:steps.map(({ordinal,name})=>({ordinal,name})),run_scalars:runs,compile_source_population:compileRows,
    scope:{SOURCE_only:true,CPython_executed:false,bash_executed:false,compiler_executed:false,native_executed:false,
      old_native_or_graph_replayed:false,actual_image_qualified:false,production_edited:false,refs_written:false},
    limits:{job_minutes:360,toolchain_outer_seconds:1800,bootstrap_phase_seconds:600,runtime_child_seconds:120,unit49_parent_seconds:150,unit49_child_seconds:120},
    findings:[],clarifications:["The already published 8d8e script has separate actual CPython compilation evidence; this peer does not execute it.","A passing isolated unit49 compile cannot replace or qualify the following complete cold-image/native gate.","The new workflow, activation and toolchain context were pending in peer703703 and are reviewed here as a separate fixed successor input."]};
};