async function reviewJointSource(spec, H, IO) {
  function canonical(value) {
    if (Array.isArray(value)) return value.map(canonical);
    if (value && typeof value === "object") return Object.fromEntries(Object.keys(value).sort().map(k => [k, canonical(value[k])]));
    return value;
  }
  const encode = value => JSON.stringify(canonical(value), null, 2) + "\n";
  const equal = (a,b) => encode(a) === encode(b);
  const checks = [], reads = new Map();
  function check(name, value, detail) {
    if (value !== true) throw Error(name);
    checks.push({name, pass:true, ...(detail === undefined ? {} : {detail})});
  }
  const three = p => ({blob_sha:p.blob_sha, bytes:p.bytes, sha256:p.sha256});
  async function read(pin) {
    const key = pin.path + "@" + pin.blob_sha;
    if (!reads.has(key)) {
      const raw = await IO.read(pin);
      check("whole:" + key, equal(H.identity(raw), three(pin)));
      reads.set(key, {pin, raw});
    }
    return reads.get(key).raw;
  }
  function fn(raw, name) {
    const start = raw.indexOf("def " + name + "(");
    check("function-present:" + name, start >= 0);
    const next = raw.indexOf("\ndef ", start+1);
    const end = next < 0 ? raw.indexOf('\nif __name__', start) : next;
    return raw.slice(start, end < 0 ? raw.length : end);
  }
  function replay(before, after, edits, label) {
    let actual = before;
    for (let i=0;i<edits.length;i++) {
      const e=edits[i];
      check(label+":forward-single:"+i, e.count===1 && actual.split(e.before).length===2);
      actual=actual.replace(e.before,e.after);
    }
    check(label+":whole-forward", actual===after);
    for (let i=edits.length-1;i>=0;i--) {
      const e=edits[i];
      check(label+":inverse-single:"+i,actual.split(e.after).length===2);
      actual=actual.replace(e.after,e.before);
    }
    check(label+":whole-inverse",actual===before);
  }
  const values={}, rawValues={};
  for (const [name,pin] of Object.entries(spec.pins).sort(([a],[b]) => a.localeCompare(b))) {
    const raw=await read(pin);
    rawValues[name]=raw;
    values[name]=pin.path.endsWith(".json") ? JSON.parse(raw) : raw;
  }
  const I=values.input,W=values.workflow_input,D=values.construction,C=values.original_contract;
  check("four-package-input",I.schema==="heptatorch.current-core.joint-repairs.input.v1"
    && equal(I.package_order,["i64","bool_clone","geometry","readonly_owner"]));
  check("original-all14-limits",Object.keys(C.limits).length===14 && C.limits.instructions===8192
    && C.limits.functions===256 && C.limits.stack_bytes===8388608);
  check("source-only-W",W.source_execution_only===true
    && W.execution.job==="joint-source" && W.execution.architecture==="aarch64"
    && equal(W.deadlines_seconds,{recovery:2040,apply:600}));
  const fileMap=new Map();
  for(const p of W.files) {
    check("unique-runtime-path:"+p.path,!fileMap.has(p.path)
      && equal(Object.keys(p).sort(),["blob_sha","bytes","path","sha256"])
      && Number.isSafeInteger(p.bytes) && p.bytes>=0);
    fileMap.set(p.path,p);await read(p);
  }
  check("complete-runtime-counts",W.files.length===W.file_count
    && W.files.filter(p=>p.path.endsWith(".py")).length===W.python_count
    && W.files.reduce((n,p)=>n+p.bytes,0)===W.full_file_bytes,
    {files:W.file_count,Python:W.python_count,bytes:W.full_file_bytes});
  check("runtime-order",equal(W.files.map(p=>p.path),W.files.map(p=>p.path).sort()));
  check("core-input-and-program",equal(W.core_input,spec.pins.input)
    && equal(W.core_program,spec.pins.apply) && equal(I.programs.apply,spec.pins.apply));
  for(const p of I.fixed_dependencies)check("core-dependency:"+p.path,equal(fileMap.get(p.path),p));
  check("core-dependency-order",equal(I.fixed_dependencies.map(p=>p.path),I.fixed_dependencies.map(p=>p.path).sort()));
  for(const packageName of I.package_order) {
    const config=I.packages[packageName], value=JSON.parse(await read(config.input));
    check("package-common-original:"+packageName,equal(config.apply,value.programs.apply)
      && equal(value.original_contract,I.original_contract)
      && equal(value.original_source_proof,I.original_source_proof)
      && equal(value.original_counts,I.original_counts));
    for(const p of value.fixed_dependencies)check("whole-package-dependency:"+packageName+":"+p.path,equal(fileMap.get(p.path),p));
  }
  replay(await read(D.core.before),await read(D.core.after),D.core.edits,"core");
  for(const row of D.core.original_functions_and_custody) {
    if(row.name==="Custody") {
      const select=raw=>raw.slice(raw.indexOf("class Custody:"),raw.indexOf("\ndef inventory("));
      check("unchanged-Custody",select(values.original_apply)===select(values.apply));
    } else check("unchanged-original-function:"+row.name,fn(values.original_apply,row.name)===fn(values.apply,row.name));
  }
  replay(await read(D.runner.before),await read(D.runner.after),D.runner.edits,"runner");
  for(const row of D.runner.unchanged_helpers)
    check("unchanged-runner-helper:"+row.name,fn(values.original_runner,row.name)===fn(values.runner,row.name));
  replay(await read(D.emitter.before),await read(D.emitter.after),D.emitter.edits,"emitter");
  check("all-five-final-control-calls",[
    "control.verify_shift_functions(original_parsed[\"definitions\"], parsed[\"definitions\"])",
    "module.source_controls(builder, parsed, FI, repository, custody)",
    "clone.verify_clone_functions(original_parsed[\"definitions\"], parsed[\"definitions\"])",
    "geometry.r45_source_controls(complete_functions, G, guard_raw)",
    "owner.run(context, OI, repository, custody, original, actual, builder)"
  ].every(text=>values.apply.includes(text)));
  check("source-cannot-call-cold-or-native",!values.runner.includes("Q.run(")
    && !values.runner.includes('W["native"]') && !values.runner.includes('W["reference"]')
    && values.runner.includes('set(report["phase_intents"]) == {"recovery", "apply"}'));
  const R=values.root_whole_source;
  check("root-whole-aggregate-binding",equal(R.joint_runtime,I.expected_composed_runtime)
    && equal(R.aggregate_counts,I.composed_runtime_counts)
    && R.external_call_sites===I.composed_external_call_sites
    && R.all_4211_core_definitions_match_whole_units===true
    && R.all_imports_resolve_exact_provider_signature===true
    && R.qualification==="SOURCE_ENVELOPE_ONLY_NATIVE_PENDING");
  check("whole-seven-routes",equal(R.seven_full_function_routes.map(r=>r.name),I.changed_functions)
    && R.whole_aggregate_exact_inverse===true && R.three_whole_units_exact_inverse===true);
  const beforeUnits={};
  for(const pin of spec.original_units)beforeUnits[pin.path.split("/").at(-1).replace(".hepta","")]=await read(pin);
  for(const [unit,identity] of Object.entries(I.expected_composed_runtime_units)) {
    const source=I.complete_expected_unit_sources.find(p=>p.path.endsWith("/"+unit+".hepta"));
    const after=await read(source);let forward=beforeUnits[unit];
    const routes=R.seven_full_function_routes.filter(r=>r.unit===unit);
    const endpoints=[];
    for(const r of routes) {
      const a=await read(r.before),b=await read(r.after);endpoints.push([a,b]);
      check("unit-unique-forward:"+r.name,forward.split(a).length===2);forward=forward.replace(a,b);
    }
    check("unit-whole-forward:"+unit,forward===after && equal(H.identity(after),identity));
    for(const[a,b]of endpoints.reverse()){
      check("unit-unique-inverse:"+unit,forward.split(b).length===2);forward=forward.replace(b,a);
    }
    check("unit-whole-inverse:"+unit,forward===beforeUnits[unit]);
  }
  const original=JSON.parse(D.manifest.complete_before),manifest=JSON.parse(D.manifest.complete_after);
  check("canonical-original-manifest",encode(original)===rawValues.original_manifest);
  check("canonical-joint-manifest",encode(manifest)===rawValues.manifest
    && equal(H.identity(rawValues.manifest),I.expected_composed_manifest));
  const expected=JSON.parse(JSON.stringify(original));
  expected.name+="-current-core-joint-repairs-v1";
  expected.runtime={path:"runtime.hepta",sha256:I.expected_composed_runtime.sha256,...I.composed_runtime_counts};
  const removed={};
  for(const e of expected.units)if(I.changed_owner_units.includes(e.name)){
    if(Object.hasOwn(e,"expected_object_sha256")){removed[e.name]=e.expected_object_sha256;delete e.expected_object_sha256;}
    e.sha256=e.name==="owners"?I.expected_support_files["tools/current_runtime/source/units/owners.hepta"].sha256
      :I.expected_composed_runtime_units[e.name].sha256;
  }
  check("whole-common-manifest-derivation",encode(expected)===rawValues.manifest
    && equal(removed,D.manifest.removed_original_object_expectation));
  const inverse=JSON.parse(JSON.stringify(manifest));inverse.name=original.name;inverse.runtime=original.runtime;
  inverse.units=inverse.units.map((u,i)=>I.changed_owner_units.includes(u.name)?original.units[i]:u);
  check("whole-common-manifest-inverse",encode(inverse)===rawValues.original_manifest);
  check("only-original-owners-expectation-removed",equal(Object.keys(removed),["owners"])
    && equal(manifest.units.filter(u=>Object.hasOwn(u,"expected_object_sha256")).map(u=>u.name),["rng03"]));
  const unchanged=manifest.units.filter(u=>!I.changed_owner_units.includes(u.name)).map(u=>u.name).sort();
  const future=Object.fromEntries(unchanged.map(name=>[name+".o",C.products[name+".o"]]));
  check("48-future-object-expectations",unchanged.length===48 && equal(future,I.future_unchanged_object_expectations));
  check("seven-source-paths",I.changed_source_files.length===7
    && I.changed_source_files.includes("tools/current_runtime/build.py")
    && I.changed_source_files.filter(p=>p.includes("/units/")).length===4);
  const scopes=[];
  for(const m of values.workflow.matchAll(/          sparse-checkout: \|\n((?:            \/[^\n]+\n)+)/g))
    scopes.push(m[1].trimEnd().split("\n").map(line=>line.trim().slice(1)));
  check("two-exact-sparse-checkouts",scopes.length===2
    && equal(scopes[0],[...W.files.map(p=>p.path),spec.pins.workflow_input.path,spec.pins.workflow.path].sort())
    && equal(scopes[1],W.retained_files.map(p=>p.path).sort()));
  check("single-arm-job",values.workflow.includes("  joint-source:\n")
    && (values.workflow.match(/    runs-on:/g)||[]).length===1
    && values.workflow.includes("runs-on: ubuntu-24.04-arm")
    && !values.workflow.includes("runner.temp") && values.workflow.includes("contents: read"));
  check("exact-two-W-input-SHAs",values.workflow.split(spec.pins.workflow_input.sha256).length===3);
  check("unchanged-console-budget",W.console.roles.length===19
    && W.console.one_shared_budget_bytes===2097152
    && values.emitter.includes("len(roles) == 19")
    && values.emitter.includes("E.LIMIT == 2 * 1024 * 1024"));
  check("failure-and-complete-archive",values.workflow.includes("always() && steps.scope.outcome == 'success'")
    && values.workflow.includes("include-hidden-files: true")
    && values.workflow.includes('>"$CURRENT_CORE_JOINT_SCOPE/workflow.stdout" 2>"$CURRENT_CORE_JOINT_SCOPE/workflow.stderr"')
    && values.runner.includes('complete_same_job_SOURCE=False,')
    && values.runner.includes('report["complete_same_job_SOURCE"] = False'));
  check("original-outer-and-stop-interfaces",equal(W.programs.outer,spec.original_outer)
    && equal(W.programs.phase_reader,spec.original_phase_reader)
    && values.runner.includes("S.supervise_parent(argv, directory, seconds, cwd=str(root))")
    && values.runner.includes("R.stopped(A, custody, S, Path(intent[\"directory\"])"));
  check("source-execution-pending",spec.actual_CPython_execution===false && spec.actual_HIA_execution===false);
  const pins=[...reads.values()].map(x=>x.pin).sort((a,b)=>a.path<b.path?-1:a.path>b.path?1:a.blob_sha.localeCompare(b.blob_sha));
  return {schema:"heptatorch.current-core.joint-repairs.hosted-review.v1",
    status:"PASS_COMPLETE_SOURCE_PACKAGE_CONSTRUCTION_ONLY",check_count:checks.length,
    complete_whole_read_count:pins.length,complete_whole_read_bytes:pins.reduce((n,p)=>n+p.bytes,0),
    pins,checks,source_counts:I.composed_runtime_counts,external_source_call_sites:I.composed_external_call_sites,
    runtime_files:W.file_count,runtime_Python:W.python_count,runtime_bytes:W.full_file_bytes,
    checkout_populations:scopes.map(x=>x.length),source_only:true,actual_CPython_execution:false,
    actual_HIA_compilation:false,actual_HIA_execution:false,actual_Torch_execution:false,
    physical_relocation_verification:false,qualification:false};
}

