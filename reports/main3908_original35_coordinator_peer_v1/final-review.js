function reviewOriginal35CompleteFinalPackage(input,U) {
  const checks=[], equal=(a,b)=>JSON.stringify(a)===JSON.stringify(b);
  function need(ok,label,detail=null){checks.push({ordinal:checks.length,label,passed:ok===true,detail});if(ok!==true){const error=Error("original35 final package peer: "+label);error.complete_checks=checks;throw error;}}
  const F={};
  for(const row of input.complete_sources){
    need(!Object.hasOwn(F,row.name),"unique complete input "+row.name);
    need(typeof row.raw==="string"&&equal(U.identity(row.raw),row.identity),"whole complete input identity "+row.name);
    F[row.name]=row.raw;
  }
  const has=(s,t,label)=>need(s.includes(t),label);
  const occurrences=(s,t)=>s.split(t).length-1;
  function edit(before,after,a,b,label){
    need(occurrences(before,a)===1&&occurrences(after,b)===1,label+" exact one occurrence");
    need(before.replace(a,b)===after,label+" complete forward bytes");
    need(after.replace(b,a)===before,label+" complete inverse bytes");
    return {before:a,after:b,original:U.identity(before),current:U.identity(after),whole_forward_and_inverse:true};
  }
  const producer=edit(F["resource-before.py"],F["resource-after.py"],
    "proof['complete_candidate_build_admission']==proofs[0]",
    "_candidate.canonical(proof['complete_candidate_build_admission'])==_candidate.canonical(proofs[0])",
    "Resource7 producer");
  const outer=edit(F["qualify77.py"],F["qualify78.py"],
    "report['complete_candidate_build_admission'] == current_proofs[0]",
    "_candidate.canonical(report['complete_candidate_build_admission']) == _candidate.canonical(current_proofs[0])",
    "Resource7 independent outer reader");
  const repair=JSON.parse(F["resource-edits.json"]);
  need(repair.complete_before===F["resource-before.py"]&&repair.complete_after===F["resource-after.py"],
    "complete Resource7 repair contains both exact source bodies");
  need(equal(repair.original,producer.original)&&equal(repair.current,producer.current)
    &&repair.complete_edits.length===1&&repair.complete_edits[0].before===producer.before
    &&repair.complete_edits[0].after===producer.after&&repair.complete_edits[0].count===1,
    "Resource7 ledger identifies exactly that complete-value edit");
  need(repair.native_executed===false&&repair.CPython_executed===false,"Resource7 derivation claims SOURCE only");
  has(F["context.py"],'return json.dumps(value, sort_keys=True, separators=(",", ":"), allow_nan=False)',
    "existing canonical serializer retains every value and array position without non-finite numbers");
  has(F["context.py"],"proof_sink(admitted.proof)","the live complete admission reaches the proof sink");
  has(F["public-provider.py"],"return tuple(getattr(info, key) for key in STAT_FIELDS)",
    "the actual original physical reader returns exact tuple fields");
  has(F["public-provider.py"],'"image_physical_facts"',"both original image physical facts remain in the returned proof");
  has(F["candidate.py"],'"complete_original_public_build_readback": public_proof',
    "complete public proof is embedded without projection");
  const old=JSON.parse(F["coordinator77-derivation.json"]),ledger=JSON.parse(F["coordinator78-edits.json"]);
  need(ledger.complete_edits.length===78&&equal(ledger.complete_edits.slice(0,77),old.complete_edits),
    "all earlier77 exact edits remain, followed by one complete-proof boundary edit");
  const original=old.complete_original_coordinator;
  function blocks(raw){const m=[...raw.matchAll(/^(?:def|class) ([A-Za-z_][A-Za-z_0-9]*)[(:]/gm)],r={};
    for(let i=0;i<m.length;i++)r[m[i][1]]={offset:m[i].index,raw:raw.slice(m[i].index,i+1<m.length?m[i+1].index:raw.length)};return r;}
  let value=original;
  for(const e of ledger.complete_edits){
    need(equal(U.identity(value),e.complete_input),"edit "+e.ordinal+" whole input");
    const b=e.scope===null?{offset:0,raw:value}:blocks(value)[e.scope];
    need(!!b,"edit "+e.ordinal+" complete original scope");
    const loc=[];let at=0;while((at=b.raw.indexOf(e.before,at))>=0){loc.push(b.offset+at);at+=e.before.length;}
    need(loc.length===e.count&&equal(loc,e.original_character_offsets),"edit "+e.ordinal+" exact complete coordinates");
    const prior=value,changed=value.slice(0,b.offset)+b.raw.split(e.before).join(e.after)+value.slice(b.offset+b.raw.length);
    need(equal(U.identity(changed),e.complete_output),"edit "+e.ordinal+" whole output");
    let restored=changed;for(let i=loc.length-1;i>=0;i--){const x=loc[i]+i*(e.after.length-e.before.length);
      need(restored.slice(x,x+e.after.length)===e.after,"edit "+e.ordinal+" exact inverse postimage "+i);
      restored=restored.slice(0,x)+e.before+restored.slice(x+e.after.length);}
    need(restored===prior,"edit "+e.ordinal+" complete coordinate inverse");
    const c=e.scope===null?{offset:0,raw:changed}:blocks(changed)[e.scope];
    need(occurrences(c.raw,e.after)===e.count&&changed.slice(0,c.offset)+c.raw.split(e.after).join(e.before)+changed.slice(c.offset+c.raw.length)===prior,
      "edit "+e.ordinal+" complete scoped inverse");
    value=changed;
  }
  need(value===F["qualify78.py"]&&equal(U.identity(value),ledger.current),"all78 edits reproduce the complete final coordinator");
  const beforeBlocks=blocks(original),afterBlocks=blocks(value);
  need(equal(Object.keys(beforeBlocks),Object.keys(afterBlocks)),"all complete original definitions retain their order");
  const unchanged=Object.keys(beforeBlocks).filter(n=>beforeBlocks[n].raw===afterBlocks[n].raw);
  need(unchanged.length===17&&equal(unchanged,ledger.complete_unchanged_definitions.map(x=>x.name)),
    "all17 complete original unchanged definitions remain identical");
  for(const r of ledger.complete_unchanged_definitions)need(equal(U.identity(beforeBlocks[r.name].raw),{bytes:r.bytes,sha256:r.sha256}),
    "whole unchanged definition "+r.name);
  const contract=JSON.parse(F["contract.json"]),roster=JSON.parse(F["production-roster.json"]);
  const pkg=contract.package_files,orig=contract.original_files,complete={...orig,...pkg};
  need(Object.keys(pkg).length===117&&Object.keys(orig).length===285&&Object.keys(complete).length===402,
    "exact117 current and285 original complete manifest files, without overlaps");
  const roles=contract.file_roles;
  need(roles.inherited_candidate87.length===87&&roles.published_generator19.length===19&&roles.new_coordinator.length===11,
    "original87/19 and new11 source roles");
  const listed=Object.values(roles).flat();
  need(listed.length===new Set(listed).size&&equal([...listed].sort(),Object.keys(pkg).sort()),
    "one complete package role for every current file");
  const NS="tests/main3908_original35_candidate_v1",TS="tools/current_runtime/main3908_original35_qualification_v1";
  need(!Object.hasOwn(complete,NS+"/coordinator-contract.json"),"contract is separately caller-bound and not self-hashed");
  need(roster.files.length===14&&roster.new_paths===13&&roster.existing_paths_changed===1,
    "exact final production population");
  for(const row of roster.files){
    const raw=F["production:"+row.path];
    need(typeof raw==="string"&&equal(U.identity(raw),{bytes:row.bytes,sha256:row.sha256}),"full production bytes "+row.path);
    if(Object.hasOwn(pkg,row.path))need(equal(pkg[row.path],{blob_sha:row.blob_sha,bytes:row.bytes,sha256:row.sha256}),
      "current contract whole pin "+row.path);
  }
  need(contract.complete_source_bytes===Object.values(complete).reduce((n,r)=>n+r.bytes,0),
    "complete source-byte census is recomputed from all402 files");
  need(contract.original_comparison_total===16365&&Object.values(contract.original_comparisons).reduce((a,b)=>a+b,0)===16365
    &&contract.original_groups.length===35&&equal(Object.keys(contract.original_comparisons),contract.original_groups),
    "all35 original groups and16365 obligations retain exact order");
  need(contract.separate_F64_view_comparisons===1124&&contract.separate_F64_view_native_sessions===1175,
    "separate strict F64 view1124/1175 population remains mandatory");
  need(contract.canonical800_modified===false&&contract.original_numeric_or_resource_predicates_modified===false
    &&contract.historical_qualification_transferred===false&&contract.original_numeric_qualification_granted===false,
    "no historical, numerical, or canonical qualification is transferred");
  need(contract.source_preflight.native_enabled===false&&contract.source_preflight.reference_execution_enabled===false,
    "new source gate enables neither native nor reference execution");
  need(contract.unchanged_existing_source_files===105&&contract.explicitly_repaired_existing_source_files===1
    &&contract.complete_existing_boundary_repairs.length===1,"only the explicit inherited Resource7 repair is admitted");
  need(equal(contract.complete_existing_boundary_repairs[0].original,roster.existing_override_before?{
    blob_sha:roster.existing_override_before.blob_sha,bytes:roster.existing_override_before.bytes,sha256:roster.existing_override_before.sha256}:null),
    "the inherited override binds its complete original identity");

  const checker=F["check_source.py"],cp=F["production:"+NS+"/coordinator_package.py"],
    cs=F["production:"+NS+"/coordinator_source.py"];
  const semanticClauses=[
    ['object_pairs_hook=unique',"duplicate-key JSON rejection"],
    ['parse_constant=lambda token:',"non-finite JSON rejection"],
    ['sort_keys=True, ensure_ascii=True, allow_nan=False',"complete exact-integer report writer"],
    ['path.resolve(strict=True) == path and not path.is_symlink()',"canonical source entity"],
    ['stat.S_ISREG(before.st_mode) and before.st_nlink == 1',"single-link regular source"],
    ['fields(before) == fields(opened) == fields(closed) == fields(path.lstat())',"all seven physical snapshots"],
    ['old == record',"complete repeated-source custody"],
    ['sys.addaudithook(audit)',"installed runtime execution audit guard"],
    ['("torch", "numpy")',"forbidden scientific-runtime import guard"],
    ['event.startswith("socket.")',"forbidden network audit guard"],
    ['sys.implementation.name == "cpython" and sys.version_info[:2] == (3, 12)',"real CPython3.12 guard"],
    ['sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode',"isolated no-site no-bytecode flags"],
    ['not sys.flags.optimize and __debug__',"enabled Python assertions"],
    ['not repository.is_relative_to(parent) and not parent.is_relative_to(repository)',"disjoint canonical/current checkouts"],
    ['output.mkdir(parents=True, exist_ok=False)',"fresh separate source output"],
    ['str(Path(__file__).resolve(strict=True)) == str(repository / SELF)',"actual checker path"],
    ['SELF in spec["package_files"]',"manifest-pinned checker itself"],
    ['package.bind_all(repository, inputs, args.contract_sha256)',"full source binder before interfaces"],
    ['compile(raw, str(repository / path), "exec", dont_inherit=True, optimize=0)',"whole Python compilation"],
    ['code.co_filename == str(repository / path)',"exact compiled source filename"],
    ['"executed_by_compile": False',"compilation not represented as execution"],
    ['historical == inputs.bind(repository / relative, complete[relative])',"three complete historical beforeimages"],
    ['len(ledger["complete_edits"]) == 78',"all78 derivation records"],
    ['offsets == edit["original_character_offsets"]',"whole scoped edit coordinates"],
    ['identity(changed.encode("ascii")) == edit["complete_output"]',"whole edited source hashes"],
    ['restored == text',"complete coordinate inverse"],
    ['changed[:reverse_start] + reverse_region.replace(after, before)',"independent scoped inverse"],
    ['text.encode("ascii") == current',"final whole coordinator byte equality"],
    ['and len(unchanged) == 17',"all17 unmodified complete definitions"],
    ['changed == ["schema"]',"original main report field structure retained"],
    ['list(plan["required_suites"]) == list(coordinator.GROUPS)',"ordered original35 population"],
    ['parameter.kind == inspect.Parameter.KEYWORD_ONLY',"real keyword-only reader context signatures"],
    ['parameter.default is inspect.Parameter.empty',"mandatory nondefault reader context"],
    ['["report", "repository", "build", "build_sha", "output", "inputs", "candidate_context"]',"actual complete F64 reader signature"],
    ['disabled["native_execution_enabled"] = False',"disabled native rejection fixture"],
    ['disabled["actual_source_qualification"] = None',"missing actual-source rejection fixture"],
    ['C.actual_source_gate(repository, disabled, generator_inputs)',"real native gate rejection control"],
    ['raise ValueError("disabled Generator preparation was admitted")',"no disabled gate bypass"],
    ['CONTROLLER_TIMEOUT_SECONDS == {"qualify": 600, "custody": 600}',"original independent controller bounds"],
    ['coordinator.SUITE_TIMEOUT_SECONDS["generator131"] == 600',"original numerical run600"],
    ['object.__new__(coordinator._generator.PreparedGenerator)',"explicit argv-only fixture avoids native constructor"],
    ['SOURCE_ONLY_ARGV_FIXTURE_NOT_A_CANDIDATE_ADMISSION',"argv context cannot qualify native"],
    ['set(expected_scripts) | {"generator131"} == set(coordinator.GROUPS)',"all35 original argv routes"],
    ['coordinator.runner_command(name, build, build_sha, directory, fixtures, inputs,',"real argv selector invocation"],
    ['flags = ["-B"] if name in ("base270", "generator131")',"two original normal-site private routes"],
    ['["-E", "-S", "-B"] if name == "sum_f32_17"',"original F32 flag distinction"],
    ['argv.count("--candidate-context") == 1',"one current context per route"],
    ['argv.count("--output") == 1',"one actual output per route"],
    ['argv[:4] == [sys.executable, "-I", "-S", "-B"]',"remaining phases retain isolated interpreter"],
    ['derived, proof = source.apply(original, ledger["complete_edits"])',"actual original derivation API"],
    ['len(ledger["complete_edits"]) == 4',"private run exactly four explicit edits"],
    ['[name for name in old if old[name] != new[name]] == ["main"]',"all numerical/run phase functions identical"],
    ['len(guard_nodes) == 3',"exact real main guard population"],
    ['body=[copy.deepcopy(guard_nodes[0]), copy.deepcopy(requested), copy.deepcopy(guard_nodes[1])]',"real guard AST and requested-path assignment"],
    ['type_params=[]',"CPython3.12 FunctionDef AST field"],
    ['scope["guard"](args, runtime)',"exact guard function invoked by future controls"],
    ['guard_fixture_is_not_actual_interpreter_qualification',"simulated flags do not grant interpreter qualification"],
    ['len(checks.keys) == 11',"complete original11 provenance predicates"],
    ['text.index(predicate) < text.index("    for name in PLAN:")',"provenance before original native loop"],
    ['before.replace(a, b, 1) == producer',"whole Resource7 forward recheck"],
    ['producer.replace(b, a, 1) == before',"whole Resource7 inverse recheck"],
    ['if isinstance(node, ast.Compare) and syntax(node) == wanted',"actual source comparison AST selection"],
    ['len(found) == 1',"unique actual comparison at each boundary"],
    ['spec["package_files"][historical_path]',"complete historical public proof is pinned"],
    ['all(type(value) is int for value in row["physical"])',"exact Python integer physical fields"],
    ['row["physical"] = tuple(row["physical"])',"only tuple/list representation is reconstructed"],
    ['fresh != serialized',"original direct comparison mismatch is retained"],
    ['evaluate(serialized) == [True, True]',"both original complete expressions positive"],
    ['for index in range(7):',"all seven physical-field mutations"],
    ['for key in ("bytes", "sha256"):',"both original image-identity mutations"],
    ['list(reversed(value["image_physical_facts"]["a"]["physical"]))',"array order remains mandatory"],
    ['fresh_physical_candidate_or_runtime_qualification_claimed": False',"no historical physical qualification transfer"],
    ['report["all_input_rechecks"] = inputs.recheck()',"full source recheck before PASS"],
    ['all(value == 0 for value in AUDIT.values())',"zero forbidden activities required"],
    ['relative in complete and relative.endswith(".py")',"every imported repository module belongs to manifest"],
    ['report["status"] = "FAIL_COMPLETE_SOURCE_PREFLIGHT"',"complete source failures remain failures"],
    ['report["error"] = traceback.format_exc()',"complete source traceback preserved"],
    ['destination.read_bytes() == raw',"full report readback before emission"],
    ['"runtime_qualified": False, "original35_numerically_complete": False',"no native/numerical source-only promotion"]
  ];
  for(const [token,label] of semanticClauses)has(checker,token,"source-check interface: "+label);
  for(const event of ["subprocess.Popen","os.system","os.posix_spawn","os.posix_spawnp","os.fork","os.forkpty","os.exec","ctypes.dlopen","ctypes.call_function"])
    has(checker,'"'+event+'"',"forbidden execution audit event "+event);
  const privateRefusals=["wrong_phase","wrong_implementation","optimized","bytecode_enabled","isolated","no_site","relative_requested_path","wrong_actual_interpreter"];
  for(const name of privateRefusals)has(checker,'"'+name+'"',"exact private-guard refusal case "+name);
  const writeAt=checker.indexOf("destination.write_bytes(raw)"),capAt=checker.indexOf("need(len(raw) <= 1048576"),emitAt=checker.indexOf('print("MAIN3908_ORIGINAL35_COMPLETE_SOURCE_REPORT ');
  need(writeAt>=0&&writeAt<capAt&&capAt<emitAt,"whole source outcome is durable before the unchanged1MiB inline cap");
  need(contract.source_preflight_result_limits.inline_complete_report_bytes===1048576
    &&contract.source_preflight_result_limits.whole_report_written_first===true,"contract agrees with exact report cap and preservation order");
  for(const token of ['st_nlink == 1','row(before) == row(opened) == row(closed) == row(filename.lstat())',
      'git_blob(raw) == expected["blob_sha"]','inputs.bind(filename, observed["sha256"]) == raw',
      'not set(spec["original_files"]).intersection(spec["package_files"])',
      '"runtime_qualified_by_source_binder": False'])
    has(cp,token,"complete package custody interface: "+token);
  const model=JSON.parse(F["production:"+NS+"/coordinator-cat-model.json"]);
  need(model.complete_dependency_closure_claimed===false&&model.numerical_qualification_transferred===false
    &&model.original_four_actual_packets_and_expanded_capacity_required===true,"cat body source relations do not transfer transitive numerical qualification");
  need(equal(model.complete_comparisons.map(x=>x.name),["concat_copy","incoming_describe_cat","tensor_join"]),
    "all three explicit cat body relations retain their exact population");
  for(const row of model.complete_comparisons){
    need(equal(U.identity(row.complete_actual_body),row.actual_body)&&equal(U.identity(row.complete_canonical_body),row.canonical_body),
      "both complete cat bodies "+row.name);
    let body=row.complete_actual_body;
    for(const e of row.edits){need(occurrences(body,e.before)===e.count,"cat exact call edit population "+row.name);
      const oldBody=body;body=body.split(e.before).join(e.after);
      need(occurrences(body,e.after)===e.count&&body.split(e.after).join(e.before)===oldBody,"cat entire inverse "+row.name);}
    need(body===row.complete_canonical_body,"cat entire normalized body equals original "+row.name);
  }
  need(equal(U.identity(model.complete_forwarder.body),model.complete_forwarder.identity)
    &&model.complete_forwarder.calls.length===1&&model.complete_forwarder.calls[0]==="getw",
    "complete unchanged one-call helper identity and ABI body");
  for(const token of ['historical700, outer_proof = outer.restore_source(old_raw, inputs.bind)',
    'restored, proof = transition.restore_source(historical700, inputs.bind)',
    'actual = bodies(actual_raw, 3908)','old = bodies(old_raw, 800)',
    'current_source_replaced_by_historical_source','original_four_native_packets_and_capacity_case_still_required'])
    has(cs,token,"actual cat source API: "+token);

  const gate=JSON.parse(F["generator-contract.json"]);
  need(gate.native_execution_enabled===false&&gate.actual_source_qualification===null,
    "published Generator native contract remains disabled with no actual-source admission");
  need(gate.future_execution.enabled===false,"the separate future native execution flag remains disabled");
  need(equal(U.identity(F["helper-reviewed.py"]),pkg[NS+"/coordinator_generator.py"]?{
    bytes:pkg[NS+"/coordinator_generator.py"].bytes,sha256:pkg[NS+"/coordinator_generator.py"].sha256}:null),
    "final manifest retains the entire independently reviewed private-interpreter helper");
  need(equal(U.identity(F["private-controller-reviewed.py"]),{
    bytes:pkg[TS+"/generator-run.py"].bytes,sha256:pkg[TS+"/generator-run.py"].sha256}),
    "final manifest retains the exact reviewed run-only controller");
  for(const n of ["source","prepare","qualify","custody"])
    need(contract.private_Generator_run.separate_isolated_CPython_phases.includes(n),
      "distinct isolated controller phase "+n);
  need(equal(contract.private_Generator_run.flags,["-B"])
    &&contract.private_Generator_run.original_run_timeout_seconds===600
    &&equal(contract.private_Generator_run.separate_controller_timeout_seconds,{qualify:600,custody:600})
    &&contract.private_Generator_run.original11_provenance_before_native_case_loop===true
    &&contract.private_Generator_run.preparation_outer_deadline_invented===false,
    "final contract keeps original private interpreter, run600, provenance and independent pure deadlines");
  const workflow=F["workflow.yml"],wf=JSON.parse(F["workflow-edits.json"]);
  need(wf.complete_after===workflow&&equal(U.identity(workflow),wf.current),
    "entire final workflow is the declared derived output");
  let wr=wf.complete_before;const workflowInverse=[];
  need(equal(U.identity(wr),wf.original)&&wf.complete_edits.length===6,
    "whole original workflow and all six edits");
  for(const e of wf.complete_edits){
    need(equal(U.identity(wr),e.complete_input),"workflow edit "+e.ordinal+" whole input");
    need(wr.indexOf(e.before)===e.character_offset&&occurrences(wr,e.before)===1,
      "workflow edit "+e.ordinal+" exact original coordinate");
    const oldwr=wr;wr=wr.replace(e.before,e.after);
    need(equal(U.identity(wr),e.complete_output),"workflow edit "+e.ordinal+" whole output");
    need(wr.slice(e.character_offset,e.character_offset+e.after.length)===e.after
      &&wr.slice(0,e.character_offset)+e.before+wr.slice(e.character_offset+e.after.length)===oldwr,
      "workflow edit "+e.ordinal+" entire coordinate inverse");
    need(occurrences(wr,e.after)===1&&wr.replace(e.after,e.before)===oldwr,
      "workflow edit "+e.ordinal+" entire unique inverse");
    workflowInverse.push({ordinal:e.ordinal,label:e.label,whole_forward_inverse:true});
  }
  need(wr===workflow,"all six edits reproduce every workflow byte");
  const sections=workflow.split(/^      - name: /m).slice(1);
  need(sections.length===4,"exactly four complete source workflow steps");
  const githubSha="$"+"{{ github.sha }}",runnerTemp="$"+"{{ runner.temp }}";
  need(sections[0].includes('ref: "'+githubSha+'"')&&sections[0].includes('path: "current35"'),
    "current source checkout binds this actual commit in its own directory");
  need(sections[1].includes('ref: "'+contract.canonical_parent+'"')&&sections[1].includes('path: ".original35-parent"'),
    "canonical beforeimages use a distinct fixed-commit sibling checkout");
  const firstPaths=[...sections[0].matchAll(/^            \/(.+)$/gm)].map(x=>x[1]);
  const canonicalPaths=[...sections[1].matchAll(/^            \/(.+)$/gm)].map(x=>x[1]);
  const expected=[...Object.keys(complete),NS+"/coordinator-contract.json"].sort();
  need(firstPaths.length===403&&equal(firstPaths,expected)&&equal(firstPaths,wf.current_checkout_paths),
    "all402 complete sources plus independent contract are selected exactly once");
  const canonicalExpected=["tests/qualify_current_runtime.py","tools/current_runtime/qualification.py","validation/current-runtime800/qualification-plan.json"];
  need(equal(canonicalPaths,canonicalExpected)&&equal(canonicalPaths,wf.canonical_checkout_paths),
    "all three complete original canonical beforeimages are checked out");
  for(const [path,pin] of Object.entries(complete)){
    need(typeof pin.blob_sha==="string"&&/^[0-9a-f]{40}$/.test(pin.blob_sha)
      &&Number.isSafeInteger(pin.bytes)&&pin.bytes>=0&&/^[0-9a-f]{64}$/.test(pin.sha256),
      "whole manifest identity fields "+path);
    need(firstPaths.includes(path),"actual sparse checkout contains "+path);
  }
  has(sections[2],U.identity(checker).sha256,"CLI checks the complete final checker SHA");
  need(occurrences(sections[2],U.identity(F["contract.json"]).sha256)===2,
    "contract SHA is bound before Python and passed unchanged to the checker");
  has(sections[2],'/usr/bin/python3 -I -S -B "current35/'+TS+'/complete-source-check.py"',
    "actual source step uses the exact isolated Python/checker invocation");
  has(sections[2],'--repository "$GITHUB_WORKSPACE/current35" --canonical-parent "$GITHUB_WORKSPACE/.original35-parent"',
    "CLI current/canonical roots match checker disjoint-path requirements");
  need(!/^\s*if:\s*false\b/m.test(sections[2]),"source-only checker is runnable while native remains disabled");
  need(sections[3].includes("if: always()")&&sections[3].includes("actions/upload-artifact@")
    &&sections[3].includes(runnerTemp+"/main3908-original35-complete-source"),
    "all success/failure source reports are preserved by the always artifact step");
  need(workflow.includes("permissions:\n  contents: read")&&!/^\s+env:\s*$/m.test(workflow),
    "source gate has read-only repository permission and no job-level context misuse");
  need(!sections.some(x=>/^\s+run:\s*\|[\s\S]*--phase (?:run|prepare)\b/.test(x)),
    "the new source workflow never invokes an actual native/controller run");
  need(wf.child_runtime_enabled===false&&wf.Torch_enabled===false&&wf.workflow_executed===false,
    "workflow derivation does not claim runtime/Torch/CI execution");
  return {schema:"heptatorch.original35.independent-complete-final-peer.v1",
    status:"PASS_FINITE_COMPLETE_SOURCE_INTERFACE_REVIEW_ONLY",
    check_count:checks.length,complete_checks:checks,
    complete_source_read_roster:input.complete_sources.map(({name,origin,identity})=>({name,origin,identity})),
    whole_coordinator_edits:78,complete_original_unchanged_definitions:unchanged,
    complete_resource_producer_repair:producer,complete_resource_outer_repair:outer,
    complete_workflow_edit_inverses:workflowInverse,
    source_population:{current:117,original:285,total:402,bytes:contract.complete_source_bytes,
      inherited87:87,unchanged_generator19:19,new11:11,explicit_inherited_repairs:1},
    original_group_count:35,original_comparisons:16365,separate_F64_view_comparisons:1124,separate_F64_view_sessions:1175,
    private_guard_controls_defined:{positive:1,negative:privateRefusals.length,names:privateRefusals},
    complete_value_controls_defined:{expressions:2,positive_inputs:1,negative_inputs:19,physical_fields:14,image_identity_fields:4,array_order:1},
    SOURCE_only:true,CPython_executed:false,native_executed:false,Torch_executed:false,archive_decoded:false,
    runtime_qualified:false,original35_numerically_qualified:false,
    full402_source_bodies_fresh_read_by_this_peer:false,
    boundary:"Entire14 final production files and the named complete original interfaces were read. All402 manifest identities and checkout selections were checked, without re-reading the entire39,991,408-byte dependency tree. The later real CPython source gate must bind every complete source before any native source qualification."};
}