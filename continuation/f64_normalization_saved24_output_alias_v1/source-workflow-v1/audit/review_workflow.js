function reviewSaved24Workflow(H, inputPin, inputRaw, files, closure) {
  const checks=[];
  const need=(ok,label)=>{if(!ok)throw new Error(label);checks.push(label);};
  const same=(a,b)=>JSON.stringify(a)===JSON.stringify(b);
  const ids=(pin,raw,label)=>{const got=H.identity(raw);need(got.blob_sha===pin.blob_sha&&got.bytes===pin.bytes&&got.sha256===pin.sha256,label);};
  ids(inputPin,inputRaw,"whole caller-bound replay input");
  const X=JSON.parse(inputRaw);
  const body=p=>{need(typeof files[p.path]==="string","whole body available "+p.path);ids(p,files[p.path],"three identities "+p.path);return files[p.path];};
  const Wraw=body(X.workflow_input),W=JSON.parse(Wraw);
  need(W.schema==="heptatorch.saved24-alias.actual-workflow-input.v1","workflow input schema");
  const operational=new Map();
  for(const p of W.files){need(!operational.has(p.path),"unique current dependency "+p.path);operational.set(p.path,p);body(p);}
  need(W.files.length===W.file_count&&W.file_count===26,"all26 current pinned dependencies");
  need(W.files.filter(p=>p.path.endsWith(".py")).length===W.python_count&&W.python_count===15,"all15 Python bodies declared for actual compile");
  const R=JSON.parse(files[W.recovery_input.path]),I=JSON.parse(files[W.repair_input.path]);
  need(same(R.files,W.recovery_program_files)&&same(R.programs,W.recovery_programs),"entire published recovery program interface");
  need(same(I.programs,W.repair_programs)&&same(I.fixed_dependencies,W.repair_fixed_dependencies),"entire published repair program and fixed dependency interface");
  need(same(R.retained_files,W.retained_files)&&R.retained_commit===W.retained_commit&&R.retained_tree===W.retained_tree,"all68 original carrier inputs and commit");
  need(W.retained_files.length===68&&Object.keys(R.source70).length===70&&Object.keys(R.hardsigmoid_client14).length===14&&Object.keys(R.toolchain).length===2,"whole original70 client14 toolchain2 population");
  need(W.repair_programs.apply.blob_sha==="8870a1d32eac8c9600d8399e949a8cbce7aa2c34"&&W.repair_programs.regression.blob_sha==="e631b5f12f084c82de12d08ad4b9fea23b716efe","published Saved24 apply and original regression unchanged");
  const runner=files[W.programs.runner.path],emit=files[W.programs.emit.path],outer=files[W.programs.outer.path],Q=files[W.repair_programs.regression.path],A=files[W.repair_programs.apply.path];
  need(W.programs.outer.blob_sha==="da3b245821c69fa73801fcfda751a55c6dadba61"&&outer===body(X.original_outer),"outer supervisor copied in its entirety");
  need(W.programs.original_emitter.blob_sha==="d45fe0ba7ca6e6c13ba38c7c9c1bd94924c44433","original complete bounded emitter unchanged");
  const terms=[
    ["fixed current root","root == workspace / \".saved24-current\""],
    ["fixed retained root","retained == workspace / \".saved24-retained\""],
    ["actual job","context[\"GITHUB_JOB\"] == \"saved24-native\""],
    ["actual branch","context[\"GITHUB_REF\"] == \"refs/heads/hia/continuation-20261215\""],
    ["same current checkout","(context[\"GITHUB_SHA\"] + \"\\n\").encode()"],
    ["fixed retained checkout","(W[\"retained_commit\"] + \"\\n\").encode()"],
    ["all dependencies whole read","raw = custody.read(path, pin)"],
    ["actual compile every bound Python","compile(raw, str(path), \"exec\", dont_inherit=True, optimize=0)"],
    ["source recovery timeout900","scope / \"recovery-process\", 900, root, {0}"],
    ["source apply timeout600","scope / \"apply-process\", 600, root, {0}"],
    ["native outer timeout2040","scope / \"native-process\", 2040, root, {0, 1}"],
    ["original recovery execute","S.execute(argv, directory, seconds, cwd=str(root),"],
    ["original outer collector API","S.supervise_parent(argv, directory, seconds, cwd=str(root))"],
    ["original70 destination","str(scope / \"recovered\" / \"source70\")"],
    ["original14 destination","str(scope / \"recovered\" / \"hardsigmoid-client14\")"],
    ["whole source recomputation","Q.source_state(A, custody, root, I, repair)"],
    ["whole cold recomputation","Q.verify_cold(A, custody, C, candidate, native / label / \"native\", expected_source)"],
    ["whole original plan","Q.controls(A, custody, root, I, native)"],
    ["whole original output tree","Q.all_output_files(A, custody, native / \"actual\")"],
    ["separate cold dirs","enumerate((\"cold-a\", \"cold-b\"))"],
    ["all56 product equality","custody.read(Path(left[\"path\"]), left) == custody.read(Path(right[\"path\"]), right)"],
    ["exact inner builder deadline","inner = stopped(A, custody, S, d, expected_argv, 330, stored, {0})"],
    ["exact inner worker comparator argv","commands[role], seconds, saved, exits"],
    ["original worker stderr acceptance","empty_stderr=(role == \"comparison\")"],
    ["actual original24 order","[row[\"id\"] for row in ar[\"cases\"]] == I[\"original_case_ids\"]"],
    ["whole comparison policy","A.same(cr[\"policy\"], expected_plan[\"comparison_policy\"])"],
    ["original strict count","passed is (cr[\"passed\"] == 24)"],
    ["Owner descriptor only","row[\"ownership\"][\"only_descriptor_pages_remain\"] is True"],
    ["fresh full replay","row[\"replay\"][\"all_wire_bytes_equal\"] is True"],
    ["whole nine-field source custody","A.same(custody.files[fact[\"path\"]][\"stat\"], fact[\"physical\"])"],
    ["whole nine-field regression custody","A.same(custody.files[name], fact)"],
    ["no early native pass","report[\"phases\"][\"native\"] = run_phase"],
    ["complete stop reader before final gate","complete = readback(A, custody, S, root, scope, W, I, report[\"phases\"])"],
    ["failed comparison retained","FAIL_ACTUAL_SAVED24_COMPARISON_PRESERVED"],
    ["unexpected failure retained","FAIL_ACTUAL_SAVED24_PRESERVED"],
    ["all receipt streams","value[\"stdout_EOF\"] is True and value[\"stderr_EOF\"] is True"],
    ["exact PID starttime","now[\"start_ticks\"] != row[\"start_ticks\"] or now[\"state\"] in (\"Z\", \"X\")"],
    ["no running descendants","value[\"running_descendants_after_cleanup\"] == []"],
    ["no forced cleanup","value[\"forced_cleanup\"] is False"],
    ["full PyTorch remains false","full_pytorch_rewrite_complete=False"]
  ];
  for(const [name,text] of terms)need(runner.includes(text),"actual consumer contract "+name);
  for(const s of ["return C, candidate, client, expected, dict(","def controls(A, custody, repository, I, output):","def verify_cold(A, custody, C, candidate, directory, source_report):","def all_output_files(A, custody, root):","native_imported_oracle_modules"]){need(Q.includes(s),"whole original regression producer API "+s);}
  for(const s of ["schema=SOURCE_SCHEMA, status=SOURCE_STATUS, authority=AUTHORITY,","parent_source=str(parent_source), parent_client14=str(parent_client),","after_source70={name: identity(raw) for name, raw in actual.items()},","all_original_Source70_and_client14_read=True"]){need(A.includes(s),"whole actual source producer shape "+s);}
  need(I.original_case_ids.length===24&&new Set(I.original_case_ids).size===24,"all24 original fixed case ids");
  need(I.execution_budget.independent_cold_builds===2&&I.execution_budget.each_unchanged_builder_seconds===330&&I.execution_budget.native_tool_child_seconds===120&&I.execution_budget.original_worker_seconds===600&&I.execution_budget.original_comparator_seconds===60,"all original nested execution budgets unchanged");
  for(const s of ["E.controls(scope)","len(roles) == 43","E.emit_complete_or_index(scope, tuple(roles), captured)","E.save(scope / \"complete-framed-console.txt\", complete)","sys.stdout.buffer.write(complete) == len(complete)","len(complete) == receipt[\"actual_console_bytes\"] <= E.LIMIT","E.LIMIT == 2 * 1024 * 1024"]){need(emit.includes(s),"single bounded original emitter "+s);}
  need(emit.indexOf("E.save(scope / \"complete-framed-console.txt\"")<emit.indexOf("sys.stdout.buffer.write(complete)"),"whole console saved before any payload emission");
  const wf=body(X.workflow);
  const first=wf.indexOf("          sparse-checkout: |\n"),second=wf.indexOf("          sparse-checkout: |\n",first+1);
  const current=wf.slice(first+"          sparse-checkout: |\n".length,wf.indexOf("      - name:",first)).split("\n").filter(s=>s.startsWith("            ")).map(s=>s.trim());
  const retained=wf.slice(second+"          sparse-checkout: |\n".length,wf.indexOf("      - name:",second)).split("\n").filter(s=>s.startsWith("            ")).map(s=>s.trim());
  const expectedCurrent=[...W.files.map(p=>p.path),X.workflow_input.path,X.workflow.path];
  need(same(current,expectedCurrent)&&current.length===28,"all28 exact current sparse checkout paths in order");
  need(same(retained,W.retained_files.map(p=>p.path)),"all68 exact fixed retained sparse checkout paths in order");
  const push=wf.slice(wf.indexOf("    paths:\n")+11,wf.indexOf("  workflow_dispatch:")).trim().split("\n").map(s=>s.trim().replace(/^- '/,"").replace(/'$/,""));
  need(same(push,expectedCurrent),"exact28 push paths");
  need((wf.match(/^      - name:/gm)||[]).length===6,"six actual workflow steps");
  need(wf.includes("runs-on: ubuntu-24.04")&&wf.includes("timeout-minutes: 80")&&wf.includes("timeout-minutes: 65"),"x86 runner and outer job step deadlines");
  need(!wf.includes("runner.temp")&&!/^    env:/m.test(wf),"runner path only at actual step shell");
  need((wf.match(new RegExp(X.workflow_input.sha256,"g"))||[]).length===2,"both CLI calls bind complete workflow input");
  need(wf.includes("ref: "+W.retained_commit)&&wf.includes("ref: "+"$"+"{{ github.sha }}"),"fixed retained and same current SHA checkout");
  need(wf.includes("python3.12 -I -S -B "+W.programs.runner.path)&&wf.includes("python3.12 -I -S -B "+W.programs.emit.path),"actual precise isolated CLI calls");
  need(wf.includes('>"$SAVED24_SCOPE/workflow.stdout" 2>"$SAVED24_SCOPE/workflow.stderr"')&&wf.includes('>"$SAVED24_SCOPE/workflow.exit"'),"all shell streams and original exit retained");
  need(wf.includes("contents: read")&&!wf.includes("contents: write"),"read-only workflow permissions");
  need((wf.match(/always\(\)/g)||[]).length===2&&wf.includes("include-hidden-files: true")&&wf.includes("compression-level: 0")&&wf.includes("if-no-files-found: error"),"always full scope and bounded emitter retention");
  need(wf.includes("actions/checkout@d23441a48e516b6c34aea4fa41551a30e30af803")&&wf.includes("actions/upload-artifact@ea165f8d65b6e75b540449e92b4886f43607fa02"),"fixed original checkout and upload actions");
  ids(X.path_closure,files[X.path_closure.path],"whole actual96path closure");
  need(same(JSON.parse(files[X.path_closure.path]),closure),"exact supplied closure");
  need(closure.current_commit===W.basis_commit&&closure.current_tree===W.basis_tree&&closure.retained_commit===W.retained_commit&&closure.retained_tree===W.retained_tree,"both fixed tree bases");
  need(closure.current_paths===28&&closure.current_same===23&&closure.current_new===5&&closure.retained_paths===68&&closure.entries.length===96,"actual96 path closure population");
  const closureByKey=new Map(closure.entries.map(r=>[r.root+":"+r.expected.path,r]));
  for(const [root,pins] of [["current",[...W.files,X.workflow_input,X.workflow]],["retained",W.retained_files]])for(const p of pins){
    const row=closureByKey.get(root+":"+p.path);need(!!row&&same(row.expected,p),"closure exact expected "+root+":"+p.path);
    need(row.result==="same"?row.entry?.type==="blob"&&row.entry.sha===p.blob_sha:root==="current"&&row.result==="absent"&&row.entry===null,"actual closure evidence "+root+":"+p.path);
  }
  return {schema:"heptatorch.saved24-alias.workflow-hosted-review.v1",status:"PASS_HOSTED_COMPLETE_INTERFACES_PENDING_ACTUAL_CPYTHON_AND_NATIVE",
    checks:checks.length,labels:checks,workflow_input:X.workflow_input,workflow:X.workflow,
    complete_current_pins:W.files,complete_retained_pins:W.retained_files,
    current_paths:28,retained_paths:68,actual_CPython_executed:false,actual_HIA_compilation:false,
    original_Saved24_executed:false,native_qualification:false,full_pytorch_rewrite_complete:false,
    scope:"Whole-source producer/consumer and immutable path closure only; actual source recovery, two cold builds and unchanged original24 are required in the new workflow."};
}