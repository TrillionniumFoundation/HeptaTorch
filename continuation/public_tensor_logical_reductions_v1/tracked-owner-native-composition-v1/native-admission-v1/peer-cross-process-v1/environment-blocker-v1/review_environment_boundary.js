"use strict";
/* Source-based causality replay only. Does not run CPython, Bash, CI or native code.
   Whole immutable IO.read is required for every listed body. */
async function reviewZEnvironmentBoundary(H,IO,inputPin){
 const I=JSON.parse(await IO.read(inputPin)),raw={},pins={};
 if(I.schema!=="heptatorch.current-z.environment-boundary-peer-inputs.v1")throw Error("fixed source input");
 for(const row of I.files){pins[row.role]=row.pin;raw[row.role]=await IO.read(row.pin);}
 function regions(s){const m=[...s.matchAll(/^(?:def|class) ([A-Za-z_][A-Za-z0-9_]*)[(:]/gm)],o={};for(let i=0;i<m.length;i++){if(o[m[i][1]]!==undefined)throw Error("duplicate definition");o[m[i][1]]=s.slice(m[i].index,i+1<m.length?m[i+1].index:s.length);}return o;}
 const R=Object.fromEntries(Object.entries(raw).filter(([k])=>k!=="common_fixture").map(([k,v])=>[k,regions(v)]));
 const checks=[],ck=(name,pass)=>{checks.push({name,pass:!!pass});if(!pass)throw Error(name)};
 const has=(r,n,s)=>{const v=R[r][n];if(typeof v!=="string")throw Error("missing function "+r+"/"+n);return v.includes(s)};
 ck("original supervisor gives Popen a replacement three-key environment",has("supervisor","execute","env={'PATH': os.defpath, 'LANG': 'C.UTF-8', 'LC_ALL': 'C.UTF-8'}"));
 ck("original supervisor is actual subprocess.Popen call",has("supervisor","execute","child = subprocess.Popen(command,"));
 ck("finite collector calls original supervisor",has("finite_driver","collect","receipt = supervisor.execute(argv,directory,600,cwd=root)"));
 ck("finite main binds current context before child",R.finite_driver.main.indexOf("bind_current_activation(args)")<R.finite_driver.main.indexOf("return child(args)"));
 ck("bind_current_activation calls whole actual current guard",has("finite_driver","bind_current_activation","require_current_native_context("));
 ck("guard invokes environment_context before source and build",R.activation.require_current_native_context.indexOf("ctx = environment_context(reference_only)")<R.activation.require_current_native_context.indexOf("canonical_source(config, ctx, inputs)"));
 ck("activation requires fixed job values from os.environ",has("activation","environment_context","all(os.environ.get(key) == value for key, value in expected.items())"));
 ck("activation exact job failure message",has("activation","environment_context","exact common native job environment"));
 ck("common gate uses original supervised build child",has("common_gate","main","receipt=supervisor.execute(argv,process_dir,budget,cwd=root)"));
 ck("common gate child is fixture programs build phase",has("common_gate","main",'child_pin=fixture["programs"][args.phase]'));
 ck("common gate phase only build",has("common_gate","main",'choices=("build",)'));
 const F=JSON.parse(raw.common_fixture),same=(a,b)=>["path","blob_sha","bytes","sha256"].every(k=>a[k]===b[k]);
 ck("whole common fixture pins exact build",same(F.programs.build,pins.common_build));
 ck("whole common fixture pins exact gate",same(F.programs.gate,pins.common_gate));
 ck("whole common fixture pins exact current source guard",same(F.dependencies.current_build_source_gate,pins.common_guard));
 ck("build entry requires authorization before output mkdir",R.common_build.main.indexOf("bind_current_build_authorization(I, fixture_raw, inputs)")<R.common_build.main.indexOf("output.mkdir("));
 ck("build entry authorization occurs before main try",R.common_build.main.indexOf("bind_current_build_authorization(I, fixture_raw, inputs)")<R.common_build.main.indexOf("    try:"));
 ck("library binder calls actual unchanged source guard",has("common_build","bind_current_build_authorization","current = activation.require_current_source(ROOT, I, fixture_raw)"));
 ck("current common guard reads GITHUB_WORKSPACE immediately",has("common_guard","require_current_source",'immutable = Path(os.environ["GITHUB_WORKSPACE"]) / ".frontend"'));
 ck("common source context checks real job map",has("common_guard","context","ctx = pure_context(dict(os.environ), config)"));
 ck("common source context requires HIA_COMMON_SOURCE_DIR",has("common_guard","context",'os.environ.get("HIA_COMMON_SOURCE_DIR") == str(source)'));
 ck("actual baseline context also checks os.environ",has("baseline_activation","current_context",'os.environ.get("GITHUB_ACTIONS") == "true"'));
 ck("qualifier directly reads canonical GITHUB_WORKSPACE",has("qualifier","_complete_logical_tracked_native_admit",'canonical_root = canonical(Path(os.environ["GITHUB_WORKSPACE"]) / ".canonical-source", True)'));
 ck("qualifier directly reads native GITHUB_WORKSPACE",has("qualifier","_complete_logical_tracked_native_admit",'canonical(Path(os.environ["GITHUB_WORKSPACE"]) / ".native-active", True)'));
 ck("qualifier repeats actual common library authorization",has("qualifier","_complete_logical_tracked_native_admit","builder.bind_current_build_authorization(build_I, build_fixture_raw, inputs)"));
 ck("parent boundary calls its actual adapter environment",has("finite_parent","boundary_environment","adapter.environment(torch=reference)"));
 ck("private helper imports actual common alias",raw.private_boundary.includes("import common as C"));
 ck("adapter maps environment to original F.environment",raw.boundary_common.includes("canonical,environment,check_process=F.canonical,F.environment,F.check_process"));
 ck("adapter pins original process source path",raw.boundary_common.includes('PROCESS_PATH="tests/main3908_cumsum_autograd_f32_v1/forward224/common.py"'));
 ck("original environment checks isolated CPython flags",has("process_common","environment","sys.flags.isolated")&&has("process_common","environment","sys.flags.dont_write_bytecode"));
 ck("original environment distinguishes Torch no_site flag",has("process_common","environment","bool(sys.flags.no_site) is (not torch)"));
 ck("original environment does not read environment dict",!R.process_common.environment.includes("os.environ"));
 ck("private begin requires exact initial BASE_ENVIRONMENT",has("private_boundary","begin",'initial["environment"]==custody.BASE_ENVIRONMENT'));
 ck("actual private custody captures whole os.environ",has("pinned_custody","actual_process","environment=dict(os.environ) if include_environment else None"));
 ck("original fixed private environment is exact three keys",raw.pinned_custody.includes("BASE_ENVIRONMENT={'PATH':'/bin:/usr/bin','LANG':'C.UTF-8','LC_ALL':'C.UTF-8'}"));
 ck("private begin permits only explicit original updates",has("private_boundary","begin",'actual==dict(initial,environment=dict(initial["environment"],**updates))'));
 ck("private finish rechecks complete actual process",has("private_boundary","finish",'actual==state["binding"]["actual_process"]'));
 ck("private saved read rechecks exact original environment",has("private_boundary","read",'initial["environment"]==custody.BASE_ENVIRONMENT'));
 ck("private saved read rechecks only original updates",has("private_boundary","read",'actual==dict(initial,environment=dict(initial["environment"],**updates))'));
 ck("original pre-spawn intent retains three-key environment",has("process_common","check_process",'{"PATH":"/bin:/usr/bin","LANG":"C.UTF-8","LC_ALL":"C.UTF-8"}'));
 ck("dtype context binds dynamic frontend ROOT",has("dtype_common","context",'installed["frontend_root"] == str(ROOT)'));
 ck("dtype context derives ROOT from __file__",raw.dtype_common.includes("ROOT = HERE.parents[1]")&&raw.dtype_common.includes("HERE = Path(__file__).resolve().parent"));
 ck("dtype context has no direct os.environ dependency",!raw.dtype_common.includes("os.environ"));
 ck("native custody has no environment function",R.native_custody.environment===undefined);
 ck("native custody contract checks original flags",has("native_custody","contract","sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode"));
 const selected=[R.activation.environment_context,R.common_guard.pure_context,R.common_guard.context,R.common_guard.require_current_source,R.baseline_activation.current_context,R.qualifier._complete_logical_tracked_native_admit];
 const fields=[...new Set([...selected.join("\n").matchAll(/"(GITHUB_[A-Z_]+|HIA_[A-Z_]+|RUNNER_TEMP|UNION_SCOPE|MSE4005_SCOPE)"/g)].map(m=>m[1]))].sort();
 const expected=["GITHUB_ACTIONS","GITHUB_REPOSITORY","GITHUB_REF","GITHUB_WORKFLOW","GITHUB_JOB","GITHUB_SHA","GITHUB_RUN_ID","GITHUB_RUN_ATTEMPT","GITHUB_WORKSPACE","RUNNER_TEMP","HIA_CANONICAL_NATIVE_SOURCE_DIR","UNION_SCOPE","MSE4005_SCOPE","HIA_COMMON_SOURCE_DIR"].sort();
 ck("all whole inspected context functions require the exact fourteen-field union",JSON.stringify(fields)===JSON.stringify(expected));
 const spawned=["PATH","LANG","LC_ALL"];
 ck("all fourteen current job fields are absent from original explicit spawn environment",fields.every(k=>!spawned.includes(k)));
 const evidence=[];
 for(const [role,names]of Object.entries({supervisor:["execute"],finite_driver:["main","bind_current_activation","collect","child"],activation:["environment_context","require_current_native_context"],common_gate:["main"],common_build:["main","bind_current_build_authorization"],common_guard:["require_current_source","context","pure_context","require_active_baseline"],baseline_activation:["current_context"],qualifier:["_complete_logical_tracked_native_admit"],finite_parent:["boundary_environment"],boundary_common:["module"],process_common:["environment","check_process"],private_boundary:["begin","finish","read"],pinned_custody:["actual_process"],dtype_common:["context"]})){
  for(const name of names)evidence.push({source:pins[role],function:name,complete_region_identity:H.identity(R[role][name]),complete_region:R[role][name]});
 }
 return {schema:"heptatorch.current-z.environment-boundary-peer-finding.v1",status:"BLOCKED_BEFORE_ACTUAL_NATIVE_EXECUTION",substantive_predicates:checks.length,all_static_predicates_passed:checks.every(r=>r.pass),checks,whole_program_input_files:I.files.length,whole_program_input_bytes:I.files.reduce((s,r)=>s+r.pin.bytes,0),required_job_field_union:fields,original_supervisor_environment_fields:spawned,missing_current_job_fields:fields,causes:[{id:"finite-child-loses-job-context",entry:"driver.main -> bind_current_activation -> require_current_native_context -> environment_context",deterministic_first_rejection:"ValueError: exact common native job environment",before:"child(args) creates its normal output or report"},{id:"common-build-child-loses-job-context",entry:"common gate.main -> original supervisor.execute -> build.main -> bind_current_build_authorization -> require_current_source",deterministic_first_rejection:"KeyError: GITHUB_WORKSPACE",before:"build output creation and its main try block"}],additional_constraints:{native_environment_alias_checks_flags_only:true,private_Torch_initial_environment_exact_three_keys:true,private_Torch_after_environment_only_original_five_explicit_updates:true,private_begin_finish_read_must_remain_strict:true,common_source_requires_HIA_COMMON_SOURCE_DIR:true,qualifier_also_directly_reads_GITHUB_WORKSPACE:true,dtype_installation_must_match_dynamic_canonical_ROOT:true,unchanged_supervisor_must_be_preserved:true},complete_function_regions:evidence,actual_hosted_JS_replay:true,actual_CPython:false,actual_Bash:false,actual_SOURCE:false,actual_native:false,actual_Torch:false,actual_CI_failure_claimed:false,full_PyTorch_qualification:false,supersedes_only:I.supersedes_only,unchanged_1472_static_declaration_result:true};
}
