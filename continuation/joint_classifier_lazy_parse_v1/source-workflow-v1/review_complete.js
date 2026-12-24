async function reviewClassifierCaller(I, readWhole, identity) {
  const seen=new Map(), checks=[];
  function normal(v){if(Array.isArray(v))return v.map(normal);if(v&&typeof v==="object")return Object.fromEntries(Object.keys(v).sort().map(k=>[k,normal(v[k])]));return v;}
  const same=(a,b)=>JSON.stringify(normal(a))===JSON.stringify(normal(b));
  const three=p=>({blob_sha:p.blob_sha,bytes:p.bytes,sha256:p.sha256});
  function check(name,value){if(!value)throw new Error(name);checks.push({name,passed:true});}
  async function read(p){check("exact pin shape "+p.path,same(Object.keys(p).sort(),["blob_sha","bytes","path","sha256"])&&Number.isSafeInteger(p.bytes)&&p.bytes>0);
    const cacheKey=p.path+"@"+p.blob_sha,old=seen.get(cacheKey);if(old){check("same repeated pin "+p.path,same(old.pin,p));return old.raw;}
    const raw=await readWhole(p);check("whole three identities "+p.path,typeof raw==="string"&&same(identity(raw),three(p)));seen.set(cacheKey,{pin:p,raw});return raw;}
  function fn(raw,name){const a=raw.indexOf("def "+name+"(");check("unique whole function "+name,a>=0&&raw.indexOf("\ndef "+name+"(",a+1)<0);const b=raw.indexOf("\ndef ",a+1);return raw.slice(a,b<0?raw.length:b+1);}
  const W=JSON.parse(await read(I.workflow_input)),D=JSON.parse(await read(I.construction));
  const workflow=await read(I.workflow),generator=await read(I.generator);
  check("fixed input and complete construction schemas",W.schema==="heptatorch.joint-classifier.lazy-parse-workflow-input.v1"&&D.schema==="heptatorch.joint-classifier.lazy-parse-complete-caller-construction.v1");
  for(const p of W.files)await read(p);
  const declared=Object.fromEntries(W.files.map(p=>[p.path,p])),files=Object.fromEntries(W.files.map(p=>[p.path,seen.get(p.path+"@"+p.blob_sha).raw]));
  check("complete22 sorted paths11 Python592255bytes",W.file_count===22&&W.python_count===11&&W.full_file_bytes===592255&&W.files.length===22&&Object.keys(declared).length===22&&W.files.filter(p=>p.path.endsWith(".py")).length===11&&W.files.reduce((n,p)=>n+p.bytes,0)===592255&&same(W.files.map(p=>p.path),W.files.map(p=>p.path).sort()));
  check("whole construction closure",D.closure.file_count===22&&D.closure.python_count===11&&D.closure.full_file_bytes===592255&&same(D.closure.complete_fixed_files,W.files));
  check("seven complete executable roles",same(Object.keys(W.programs).sort(),["compare","emit","original_emitter","outer","phase_reader","runner","utility"]));
  for(const p of [...Object.values(W.programs),W.core_ready,W.comparison_input,...W.core_payloads])check("declared complete role "+p.path,same(declared[p.path],p));
  const C=JSON.parse(files[W.core_ready.path]),CI=JSON.parse(files[W.comparison_input.path]);
  check("complete original core READY",C.schema==="heptatorch.joint-classifier.lazy-parse.ready.v1"&&C.status==="CANDIDATE_LIBRARY_AND_EXECUTABLE_EQUIVALENCE_ENTRY_READY_NOT_RUN"&&same(C.files,W.core_payloads)&&C.payload_count===8);
  check("unchanged executable and input",same(C.comparison_program,W.programs.compare)&&same(C.comparison_input,W.comparison_input)&&same(C.whole_runtime_inputs,CI.files));
  for(const p of CI.files)check("whole fixed compare input role "+p.path,same(declared[p.path],p));
  check("same original400 and synthetic14",same(CI.expected_domain,{original:138,current:254,original_mutant_refusals:8,complete_original_controls:400,synthetic_positive:4,synthetic_refusals:10,synthetic_total:14})&&W.complete_original_controls===400&&W.synthetic_parser_boundaries===14);
  check("unchanged runtime census11and6",CI.file_count===11&&CI.python_count===6&&CI.full_file_bytes===462885&&CI.files.length===11);
  check("explicit original supervision budgets",same(W.deadlines_seconds,{run:2040,read:600})&&W.execution.original_production_600_second_gate_modified===false&&W.execution.original_instruction_limit===20000000&&W.execution.job_timeout_minutes===50);
  check("all qualifications remain false",same(W.actual_scope,{actual_HIA:false,actual_Torch:false,actual_Owner_observed:false,native_qualification:false,full_PyTorch_qualification:false,measured_performance_improvement:false}));
  const build=Function(generator+";return buildClassifierWorkflow")();
  check("entire generated workflow template",build(W)===W.workflow_template&&W.workflow_template.split("@WORKFLOW_INPUT_SHA256@").length-1===3);
  check("whole workflow three SHA substitutions",W.workflow_template.split("@WORKFLOW_INPUT_SHA256@").join(I.workflow_input.sha256)===workflow&&W.workflow_path===I.workflow.path);
  const m=workflow.match(/          sparse-checkout: \|\n([\s\S]*?)(?=      - name:)/);
  check("one whole sparse checkout",m!==null);
  const paths=m[1].trim().split("\n").map(s=>s.trim().slice(1)),expected=[...W.files.map(p=>p.path),I.workflow_input.path,I.workflow.path].sort();
  check("exact24 sparse paths",paths.length===24&&new Set(paths).size===24&&same(paths,expected));
  check("ARM onejob and five steps",workflow.includes("    runs-on: ubuntu-24.04-arm\n    timeout-minutes: 50\n")&&(workflow.match(/      - name:/g)||[]).length===5&&workflow.includes("  classifier-lazy-source:")&&!workflow.includes("schedule:"));
  check("isolated actual Python argv",workflow.includes("/usr/bin/python3.12 -I -S -B")&&workflow.includes("--input-sha256 "+I.workflow_input.sha256+" --scope"));
  check("fresh actual scope and saved exit",workflow.includes('test ! -e "$classifier_scope"')&&workflow.includes('test ! -L "$classifier_scope"')&&workflow.includes('mkdir -m 700 "$classifier_scope"')&&workflow.includes('exit "$parent_code"'));
  check("complete failure preservation",workflow.includes('>"$CLASSIFIER_LAZY_SCOPE/parent.stdout" 2>"$CLASSIFIER_LAZY_SCOPE/parent.stderr"')&&workflow.includes("include-hidden-files: true")&&workflow.includes("compression-level: 0")&&workflow.includes("always() && steps.scope.outcome == 'success'"));
  const runner=files[W.programs.runner.path],emit=files[W.programs.emit.path],B=files[W.programs.compare.path],S=files[W.programs.outer.path],R=files[W.programs.phase_reader.path],A=files[W.programs.utility.path],E=files[W.programs.original_emitter.path];
  check("full fixed supervisor reader emitter utility identities",W.programs.outer.blob_sha==="da3b245821c69fa73801fcfda751a55c6dadba61"&&W.programs.phase_reader.blob_sha==="24adb1695d6ca572f656b653a8ade5be802614e8"&&W.programs.original_emitter.blob_sha==="d45fe0ba7ca6e6c13ba38c7c9c1bd94924c44433"&&W.programs.utility.blob_sha==="0091a90b0ff5c4d8b38ed9b50b091fdf45e1d4c1");
  check("fixed original compare program",W.programs.compare.blob_sha==="0f5d68982d108b20a421ce5acf1c7ec1a96819ac"&&W.comparison_input.blob_sha==="56ce06ea68faf6d2734080d0b9297280ffabb922");
  check("parent self-input-context-HEAD-template checks",runner.includes('Path(__file__).absolute() == root / W["programs"]["runner"]["path"]')&&runner.includes('root == Path(public["GITHUB_WORKSPACE"])')&&runner.includes('public["GITHUB_JOB"] == "classifier-lazy-source"')&&runner.includes('os.environ["GITHUB_WORKFLOW_SHA"] == public["GITHUB_SHA"]')&&runner.includes('custody.read(root / ".git/HEAD"'));
  check("all final construction executable pins",same(D.parent.after,W.programs.runner)&&same(D.emitter.after,W.programs.emit)&&same(D.workflow.workflow_input,I.workflow_input)&&same(D.workflow.after,I.workflow)&&same(D.workflow.generator,I.generator));
  const correction=D.parent.prepublication_preflight_scope_correction,prior=await read(correction.before);
  check("scope correction final target",same(correction.after,W.programs.runner)&&correction.edits.length===1);
  const edit=correction.edits[0];
  check("whole preflight scope correction",prior.split(edit.before).length-1===1&&runner.split(edit.after).length-1===1&&prior.replace(edit.before,edit.after)===runner&&runner.replace(edit.after,edit.before)===prior);
  const scopeStart=runner.indexOf("require({p.name for p in scope.iterdir()} ==");
  const scopeStop=runner.indexOf('"only the five files created',scopeStart);
  const admitted=[...runner.slice(scopeStart,scopeStop).matchAll(/"([^"]+)"/g)].map(m=>m[1]).sort();
  check("actual five prelaunch files agree across shell and bootstrap",same(admitted,["parent.stderr","parent.stdout","workflow-pins.exit","workflow-pins.stderr","workflow-pins.stdout"])&&["workflow-pins.stdout","workflow-pins.stderr","workflow-pins.exit"].every(n=>workflow.includes("$CLASSIFIER_LAZY_SCOPE/"+n)));
  check("preceding pin check is fully read and successful",runner.includes('custody.read(scope / "workflow-pins.exit", limit=1 << 20) == b"0\\n"')&&runner.includes('custody.read(scope / "workflow-pins.stderr", limit=1 << 20) == b""')&&runner.includes('custody.read(scope / "workflow-pins.stdout", limit=1 << 20)'));
  check("all bound Python compiled before execute",runner.indexOf("compile(body, str(root / pin")<runner.indexOf("def run_phase(")&&runner.includes("custody.stable()"));
  check("original supervisor interface signature",S.includes("def supervise_parent(command, directory, timeout_seconds, *, cwd):")&&S.includes("PRODUCTION_TIMEOUT_SECONDS = (600, 2040)")&&S.includes("source_parent_environment()")&&S.includes("pidfd_send_signal")&&S.includes("running_descendants_after_cleanup"));
  check("same two original phase calls",runner.includes('for mode in ("run", "read"):')&&runner.includes('returned = S.supervise_parent(argv, directory, seconds, cwd=str(root))')&&runner.includes('frozen = A.decode(A.encode(returned))')&&runner.includes('return R.stopped(A, custody, S, directory, argv, seconds, frozen, {0})'));
  check("actual fixed CLI mode-before-options",runner.includes('str(root / W["programs"]["compare"]["path"]), mode,')&&B.includes('parser.add_argument("mode", choices=("run", "read"))')&&B.includes('for name in ("repository", "input", "input-sha256", "output"):'));
  check("both full intents saved before supervision",runner.indexOf('A.put(scope / (mode + "-intent.json"), A.encode(intent))')<runner.indexOf("phase = run_phase("));
  check("same complete stopped API",R.includes("def stopped(A, custody, S, directory, argv, seconds, returned, allowed, empty_stderr=True):")&&R.includes('value["stdout_EOF"] is True and value["stderr_EOF"] is True')&&R.includes('value["forced_cleanup"] is False')&&R.includes('value["cleanup_errors"] == []')&&R.includes('value["running_descendants_after_cleanup"] == []'));
  const readFn=fn(runner,"read_complete_result");
  check("original six-value bootstrap and six-argument read",readFn.includes("localA, local, actual_root, actual_input, files, compiled = B.bootstrap(")&&B.includes("return A, custody, root, I, files, compiled")&&readFn.includes('B.read_complete(localA, local, root, I, files, scope / "comparison")')&&B.includes("def read_complete(A, custody, root, I, files, output):"));
  check("no second classifier execution from parent",!runner.includes("B.compare(")&&!runner.includes(".classifier_case(")&&readFn.includes('frozen["actual_interpreter_rerun"] is False'));
  check("entire reader facts nine fields matched",readFn.includes('custody.read(Path(path), fact["identity"], 32 << 20)')&&readFn.includes('A.same(custody.files[path], fact)')&&readFn.includes("local.stable()")&&readFn.includes("custody.stable()"));
  check("both full stdout objects checked",runner.includes('status = B.STATUS if mode == "run" else readback["status"]')&&runner.includes('A.same(stdout, dict(status=status, report=original["fact"],')&&runner.includes('A.same(stopped, report["complete_phases"][mode])'));
  check("complete five-output original reader",same(C.complete_output_files,["REPORT.json","candidate-results.json","original-results.json","parser-observations.json","synthetic-boundaries.json"])&&B.includes('A.inventory(output) == sorted(names)')&&B.includes('len(old) == len(new) == len(observations) == 400')&&B.includes('len(boundaries) == 14'));
  check("original refusal positions and mutable JSON retained",B.includes('set(position) == {"steps", "label", "line", "visited", "calls", "dropped"}')&&B.includes('counts[\'{"value":{"nested":[1,2]}}\'] == 3')&&B.includes("complete_input_custody")&&B.includes("20000000"));
  check("retention after failure remains FAIL",runner.includes('status="FAIL_COMPLETE_CLASSIFIER_COMPARISON_WORKFLOW_PRESERVED"')&&runner.includes('report["status"] = "FAIL_COMPLETE_CLASSIFIER_COMPARISON_RETENTION"')&&runner.includes('for name in ("comparison", "run-process", "read-process"):')&&runner.includes("R.complete_tree(A, custody, directory)"));
  check("only fixed complete writer unchanged",A.includes("def read(self, path, expected=None, limit=32 << 20):")&&runner.includes('A.put(scope / "workflow-report.json", A.encode(report))')&&!runner.includes("A.put ="));
  const base=await read(D.parent.common_helper_basis);
  for(const h of D.parent.complete_unchanged_common_helpers){const original=fn(base,h.name),current=fn(runner,h.name);check("whole common helper "+h.name,original===current&&current===h.complete_body&&same(identity(current),h.complete_before_and_after_identity));}
  let old=await read(D.emitter.before),updated=old;
  for(const [i,e] of D.emitter.edits.entries()){check("emitter forward occurrence "+i,updated.split(e.before).length-1===e.count);updated=updated.split(e.before).join(e.after);}
  check("complete emitter forward",updated===emit);
  for(const [i,e] of [...D.emitter.edits].reverse().entries()){check("emitter inverse occurrence "+i,updated.split(e.after).length-1===e.count);updated=updated.split(e.after).join(e.before);}
  check("complete emitter inverse",updated===old);
  check("original emitter controls called with root scope",emit.includes("E.controls(scope)")&&!emit.includes('E.controls(scope /')&&E.includes('out=directory/"emitter-source-controls"')&&E.includes("passed_controls=2"));
  const roles=W.console.roles;
  check("exact26 unique console roles",roles.length===26&&new Set(roles.map(r=>r[0])).size===26&&new Set(roles.map(r=>r[1])).size===26&&emit.includes("len(roles) == 26"));
  for(const name of ["REPORT.json","candidate-results.json","original-results.json","parser-observations.json","synthetic-boundaries.json"])check("complete comparison output role "+name,roles.some(r=>r[1]==="comparison/"+name));
  for(const mode of ["run","read"])for(const name of ["runner.json","runner.stdout","runner.stderr"])check("complete stopped phase role "+mode+"/"+name,roles.some(r=>r[1]===mode+"-process/"+name));
  check("single unchanged2MiB budget and whole artifact",W.console.one_shared_budget_bytes===2097152&&W.console.original_controls===2&&W.console.partial_payloads===false&&emit.includes('E.LIMIT == 2 * 1024 * 1024')&&emit.includes('receipt["partial_JSON_payload_emitted"] is False'));
  check("complete transcript saved before stdout",emit.indexOf('console = E.save(scope / "complete-framed-console.txt", complete)')<emit.indexOf("sys.stdout.buffer.write(complete)")&&emit.includes('E.read_complete(scope / "complete-framed-console.txt")[0] == complete'));
  check("no native or speed promotion",runner.includes("measured_performance_improvement=False")&&runner.includes("original_production_600_second_gate_modified=False")&&W.execution.complete_original_and_candidate_execution_once===true&&W.execution.separate_original_read_CLI===true);
  return {schema:"heptatorch.joint-classifier.lazy-parse-caller-hosted-review.v1",status:"PASS_COMPLETE_CONSTRUCTION_AND_SOURCE_INTERFACE_ONLY",
    checks_passed:checks.length,complete_files_read:seen.size,complete_bytes_read:[...seen.values()].reduce((n,row)=>n+row.pin.bytes,0),
    complete_input_files:[...seen.values()].map(row=>row.pin).sort((a,b)=>a.path<b.path?-1:a.path>b.path?1:0),checks,
    fixed_runtime_count:22,fixed_Python_count:11,fixed_sparse_path_count:24,console_roles:26,console_total_limit_bytes:2097152,
    actual_CPython_executed:false,actual_HIA:false,actual_Torch:false,actual_Owner_observed:false,native_qualification:false,measured_performance_improvement:false,
    no_refs_updated:true,no_logs_artifacts_or_CI_requested:true};
}
