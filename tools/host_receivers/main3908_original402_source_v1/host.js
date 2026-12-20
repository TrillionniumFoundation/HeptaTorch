function createOriginal402SourceReceiptReader(profile, dependencies) {
  "use strict";
  const {identity,gitBlob,parseLossless,restorePythonPretty} = dependencies;
  if (![identity,gitBlob,parseLossless,restorePythonPretty].every(x=>typeof x==="function"))
    throw Error("original402 receipt: all four fixed pure dependencies required");
  const NS="tests/main3908_original35_candidate_v1";
  const CHECKER="tools/current_runtime/main3908_original35_qualification_v1/complete-source-check.py";
  const CONTRACT=NS+"/coordinator-contract.json";
  const PRIVATE_RUN="tools/current_runtime/main3908_original35_qualification_v1/generator-run.py";
  const FIELDS=["st_dev","st_ino","st_mode","st_size","st_mtime_ns","st_ctime_ns","st_nlink"];
  const own=(o,k)=>Object.prototype.hasOwnProperty.call(o,k);
  const object=v=>v!==null && typeof v==="object" && !Array.isArray(v);
  function equal(a,b) {
    if (a===b) return true;
    if (!object(a) || !object(b)) {
      if (Array.isArray(a) && Array.isArray(b))
        return a.length===b.length && a.every((x,i)=>equal(x,b[i]));
      return false;
    }
    const ak=Object.keys(a).sort(),bk=Object.keys(b).sort();
    return equal(ak,bk) && ak.every(k=>equal(a[k],b[k]));
  }
  const exactKeys=(o,keys)=>object(o)&&equal(Object.keys(o).sort(),keys.slice().sort());
  function integer(v) {
    if (typeof v==="number" && Number.isSafeInteger(v)) return BigInt(v);
    if (object(v) && Object.getPrototypeOf(v)===Object.prototype &&
        exactKeys(v,["exact_integer"]) && typeof v.exact_integer==="string" &&
        /^-?(?:0|[1-9][0-9]*)$/.test(v.exact_integer))
      return BigInt(v.exact_integer);
    throw Error("original402 receipt: exact integer token required");
  }
  const baseNeed=(ok,label)=>{if(!ok)throw Error("original402 receipt: "+label);};
  const samePin=(raw,pin)=>typeof raw==="string" &&
    equal(identity(raw),{bytes:pin.bytes,sha256:pin.sha256}) && gitBlob(raw)===pin.blob_sha;
  baseNeed(profile.schema==="heptatorch.main3908.original402.host-receipt-profile.v1" &&
    profile.run===50580806652 && profile.job===156073327693 && profile.workflow===461018680 &&
    profile.attempt===1 && profile.source_publication==="31e2b01c57b1965f75beb2e89fbe2c5c35129cee" &&
    profile.source_workflow===".github/workflows/hia-main3908-original35-complete-source-preflight.yml" &&
    profile.whole_report_limit_bytes===1048576 && profile.whole_log_limit_bytes===16777216 &&
    profile.complete_inputs===402 && profile.original_inputs===285 && profile.package_inputs===117 &&
    profile.complete_source_bytes===39991408 && profile.native_qualified===false &&
    profile.numeric_qualified===false &&
    equal(profile.parent_contract,{"blob_sha":"7491f9d6965f390247fc2c674c46315b8d0e097f","bytes":111707,"sha256":"4f1443b0b1c9a9d3c2fe8431f5f1d17d2cbc637e25e8380acf7e9ed87e060c16"}) &&
    equal(profile.checker,{"blob_sha":"bc278b20330a2b85c8ee33d6b8dc059a7375d88b","bytes":38349,"sha256":"22c7580946bc3d6d164e021df545763ee22bf71211d216cd66745370c5328e39"}) &&
    equal(profile.coordinator_edits,{"blob_sha":"9099562972979963cd1b9f7bdcb58c592b9e5a0f","bytes":71310,"sha256":"789fa4a1843a088966127c78bf3fb5492602e6cae5cf4bebc0dfcfbcd0258ae4"}) &&
    profile.branch==="hia/continuation-20261215" &&
    profile.artifact_name==="hia-main3908-original35-complete-source-50580806652-1" &&
    equal(profile.required_step_names,["Read all complete current and original source dependencies","Read all three unchanged canonical beforeimages","Complete CPython source, all35 routing and exact boundary controls","Preserve the complete source outcome including failures"]),
    "one immutable original402 receipt profile");
  const parse=(raw,label,limit)=>{
    baseNeed(typeof raw==="string" && identity(raw).bytes<=limit,label+" complete bounded text");
    const p=parseLossless(raw);
    baseNeed(p.stats.complete_parse===true && p.stats.duplicate_keys_rejected===true &&
      p.stats.exact_nonfinite_number_tokens===0,label+" whole strict lossless JSON");
    return p;
  };
  function admit(input) {
    const checks=[];
    const need=(ok,label)=>{baseNeed(ok,label);checks.push(label);};
    need(samePin(input.complete_parent_contract,profile.parent_contract),"whole immutable parent contract");
    need(samePin(input.complete_checker,profile.checker),"whole immutable actual CPython checker");
    need(samePin(input.complete_coordinator_edits,profile.coordinator_edits),"whole immutable coordinator edits");
    const spec=parse(input.complete_parent_contract,"parent contract",1048576).value;
    const ledger=parse(input.complete_coordinator_edits,"coordinator edits",1048576).value;
    const original=spec.original_files,packageFiles=spec.package_files;
    const expected=Object.assign(Object.create(null),original,packageFiles);
    need(Object.keys(original).length===285 && Object.keys(packageFiles).length===117 &&
      Object.keys(expected).length===402 &&
      Object.keys(original).every(k=>!own(packageFiles,k)) &&
      Object.values(expected).reduce((n,p)=>n+p.bytes,0)===39991408,
      "all distinct402 source pins and complete source byte denominator");
    need(spec.canonical_parent==="5d19332f36bbc7b6a8193c1098c64d0bc96ec287" &&
      spec.candidate_profile==="main3908" && spec.original_comparison_total===16365 &&
      spec.separate_F64_view_comparisons===1124 && spec.separate_F64_view_native_sessions===1175 &&
      Object.keys(spec.original_comparisons).length===35 &&
      equal(spec.original_groups,Object.keys(spec.original_comparisons)) &&
      Object.values(spec.original_comparisons).reduce((a,b)=>a+b,0)===16365 &&
      equal(spec.source_preflight,{path:CHECKER,native_enabled:false,reference_execution_enabled:false}),
      "fixed candidate and complete original source-only obligations");
    const run=parse(input.complete_run,"official run",1048576).value;
    need(run.id===profile.run && run.run_attempt===profile.attempt &&
      run.workflow_id===profile.workflow && run.head_sha===profile.source_publication &&
      run.path===profile.source_workflow && run.head_branch===profile.branch,
      "exact original official workflow tuple");
    need(run.status==="completed" && run.conclusion==="success","actual source run must have completed successfully");
    const jobs=parse(input.complete_jobs,"official jobs",1048576).value;
    need(Array.isArray(jobs.jobs) && Number.isSafeInteger(jobs.total_count) &&
      jobs.total_count===jobs.jobs.length && new Set(jobs.jobs.map(j=>j.id)).size===jobs.jobs.length,
      "complete distinct official jobs population");
    const selected=jobs.jobs.filter(j=>j.id===profile.job);
    need(selected.length===1,"one exact original source job");
    const job=selected[0];
    need(job.run_id===profile.run && job.run_attempt===profile.attempt &&
      job.head_sha===profile.source_publication && job.status==="completed" &&
      job.conclusion==="success" && Array.isArray(job.steps),"same-source successful original job");
    need(job.steps.length>0 && job.steps.every(s=>Number.isSafeInteger(s.number)) &&
      new Set(job.steps.map(s=>s.number)).size===job.steps.length &&
      job.steps.every(s=>s.status==="completed" && ["success","skipped"].includes(s.conclusion)),
      "complete terminal official step population");
    for(const name of profile.required_step_names) {
      const rows=job.steps.filter(s=>s.name===name);
      need(rows.length===1 && rows[0].status==="completed" && rows[0].conclusion==="success",
        "actual mandatory source step: "+name);
    }
    const artifacts=parse(input.complete_artifacts,"official artifacts",1048576).value;
    need(Array.isArray(artifacts.artifacts) && Number.isSafeInteger(artifacts.total_count) &&
      artifacts.total_count===artifacts.artifacts.length &&
      new Set(artifacts.artifacts.map(a=>a.id)).size===artifacts.artifacts.length,
      "complete official artifact metadata population");
    const ars=artifacts.artifacts.filter(a=>a.name===profile.artifact_name);
    need(ars.length===1,"one exact original source artifact descriptor");
    const artifact=ars[0];
    need(Number.isSafeInteger(artifact.id) && artifact.id>0 && artifact.expired===false &&
      Number.isSafeInteger(artifact.size_in_bytes) && artifact.size_in_bytes>0 &&
      /^sha256:[0-9a-f]{64}$/.test(artifact.digest) &&
      artifact.workflow_run?.id===profile.run &&
      artifact.workflow_run.head_sha===profile.source_publication &&
      artifact.workflow_run.head_branch===profile.branch,
      "complete matching artifact descriptor without ZIP download or custody claim");
    need(typeof input.complete_log==="string" &&
      identity(input.complete_log).bytes<=profile.whole_log_limit_bytes,"whole bounded original official log");
    const prefix="MAIN3908_ORIGINAL35_COMPLETE_SOURCE_REPORT ";
    const originalLines=input.complete_log.split(/\r?\n/);
    const candidates=[],terminals=[];
    const plainLine=line=>{
      const match=/^\ufeff?\d{4}-\d\d-\d\dT\d\d:\d\d:\d\d(?:\.\d+)?Z /.exec(line);
      return match?line.slice(match[0].length):line;
    };
    for(let i=0;i<originalLines.length;i++) {
      const line=originalLines[i],position=line.indexOf(prefix);
      if(position>=0) {
        const before=line.slice(0,position);
        need(before==="" || /^\ufeff?\d{4}-\d\d-\d\dT\d\d:\d\d:\d\d(?:\.\d+)?Z $/.test(before),
          "report record has only its original official timestamp prefix");
        candidates.push({line:i+1,raw:line.slice(position+prefix.length)});
      }
      const plain=plainLine(line);
      if(plain.startsWith("{") && plain.includes('"complete_report"') &&
         plain.includes('"original35_numerically_complete"')) {
        const p=parse(plain,"original complete report terminal",16384).value;
        if(exactKeys(p,["status","complete_report","runtime_qualified","original35_numerically_complete"]))
          terminals.push({line:i+1,value:p});
      }
    }
    need(candidates.length===1 && terminals.length===1,"one complete original report record and terminal identity");
    need(candidates[0].line<terminals[0].line,"complete original body precedes its terminal identity");
    const compact=candidates[0].raw;
    const parsed=parse(compact,"complete compact original source report",1048576);
    const pretty=restorePythonPretty(compact,parseLossless);
    const originalPretty=pretty.complete_original_pretty_raw;
    const completeIdentity=identity(originalPretty);
    need(completeIdentity.bytes<=1048576 &&
      pretty.original_number_and_string_tokens_preserved===true &&
      equal(parsed.value,parseLossless(originalPretty).value),
      "whole original pretty report restored with all number/string lexemes unchanged");
    const report=parsed.value,terminal=terminals[0].value;
    need(equal(terminal.complete_report,completeIdentity) &&
      terminal.status===report.status && terminal.runtime_qualified===false &&
      terminal.original35_numerically_complete===false,
      "entire reconstructed original file matches the producer terminal length and SHA");
    need(report.schema==="heptatorch.main3908.original35.complete-source-preflight.v1" &&
      report.status==="PASS_MAIN3908_COMPLETE_ORIGINAL35_SOURCE_PREFLIGHT_ONLY" &&
      report.CPython_executed===true && report.runtime_qualification==="HOLD" &&
      report.error===null,"whole actual successful isolated CPython source report");
    for(const key of ["native_executed","Torch_executed","reference_programs_executed",
      "archive_decoded","original35_complete_numerical_qualification"])
      need(report[key]===false,"actual source-only observed scope: "+key);
    const custody=report.complete_source_custody;
    need(custody.schema==="heptatorch.main3908.original35.complete-source-custody.v1" &&
      custody.original_file_count===285 && custody.current_package_file_count===117 &&
      custody.complete_file_count===402 && custody.complete_source_bytes===39991408 &&
      custody.candidate_profile==="main3908" && equal(custody.source,spec.candidate_source) &&
      equal(custody.native,spec.candidate_native) && custody.original_groups===35 &&
      custody.original_comparisons===16365 && custody.separate_F64_view_comparisons===1124 &&
      custody.canonical800_changed===false && custody.native_executed_by_source_binder===false &&
      custody.Torch_executed_by_source_binder===false &&
      custody.runtime_qualified_by_source_binder===false,"complete actual402 source custody");
    const pinIdentity=p=>({bytes:p.bytes,sha256:p.sha256});
    function physical(row,pin,label) {
      need(exactKeys(row,["identity","physical","mode"]) &&
        exactKeys(row.identity,["bytes","sha256"]) &&
        Number.isSafeInteger(row.identity.bytes) && row.identity.bytes>=0 &&
        typeof row.identity.sha256==="string" && /^[0-9a-f]{64}$/.test(row.identity.sha256) &&
        equal(row.identity,pinIdentity(pin)) && exactKeys(row.physical,FIELDS),
        label+" whole identity and seven named physical fields");
      const p=Object.fromEntries(FIELDS.map(k=>[k,integer(row.physical[k])]));
      need(p.st_size===BigInt(pin.bytes) && p.st_nlink===1n &&
        (p.st_mode&61440n)===32768n && integer(row.mode)===(p.st_mode&4095n),
        label+" exact integer size/link/mode facts");
    }
    physical(custody.contract,profile.parent_contract,"caller-bound parent contract");
    need(exactKeys(custody.complete_files,Object.keys(expected)),"every source fact occurs exactly once");
    const compiled=report.compiled_complete_sources;
    const py=Object.keys(expected).filter(p=>p.endsWith(".py"));
    need(exactKeys(compiled,py),"every complete Python input appears in actual compile report");
    const filename=compiled[CHECKER].co_filename;
    need(typeof filename==="string" && filename.startsWith("/") && filename.endsWith("/"+CHECKER),
      "actual complete checker compilation path");
    const repository=filename.slice(0,-CHECKER.length-1);
    const all=report.complete_inputs,rechecks=report.all_input_rechecks;
    need(object(all) && exactKeys(rechecks,Object.keys(all)) &&
      Object.values(rechecks).every(x=>x===true),"all complete original physical rechecks");
    for(const [path,pin]of Object.entries(expected)) {
      const row=custody.complete_files[path];
      need(exactKeys(row,["role","identity","physical","mode"]) &&
        row.role===(own(original,path)?"original":"package"),"complete source role: "+path);
      const fact={identity:row.identity,physical:row.physical,mode:row.mode};
      physical(fact,pin,"complete source "+path);
      need(equal(all[repository+"/"+path],fact),"same full fact across original source populations: "+path);
      if(path.endsWith(".py")) {
        const unit=compiled[path];
        need(exactKeys(unit,["identity","co_filename","complete_compilation","executed_by_compile"]) &&
          equal(unit.identity,pinIdentity(pin)) && unit.co_filename===repository+"/"+path &&
          unit.complete_compilation===true && unit.executed_by_compile===false,
          "whole actual complete Python compilation: "+path);
      }
    }
    need(equal(all[repository+"/"+CONTRACT],custody.contract),"caller contract is completely rechecked");
    for(const [path,row]of Object.entries(all)) {
      need(path.startsWith("/") && !path.includes("\\") &&
        path.split("/").slice(1).every(x=>x && x!=="." && x!==".."),"complete canonical absolute input path");
      physical(row,row.identity,"complete input "+path);
    }
    need(exactKeys(report.audit_counts,["process_starts","Torch_imports","network_connections","FFI_calls"]) &&
      Object.values(report.audit_counts).every(x=>x===0),"all four original actual source audit counters zero");
    need(report.complete_original_groups===35 && report.original_comparison_obligations===16365 &&
      report.separate_F64_view_obligations===1124 && report.separate_F64_view_sessions===1175 &&
      report.all_original_source_bytes_unchanged===true &&
      report.candidate_provider_and_explicit_context_only===true &&
      report.original_numeric_and_resource_predicates_preserved===true &&
      report.canonical800_qualification_transferred===false &&
      report.Generator_actual_source_and_nine_process_preparation_still_required===true,
      "all actual source postconditions without native or numerical transfer");
    const edits=report.complete_coordinator_derivation;
    const expectedEdits=ledger.complete_edits.map(e=>({ordinal:e.ordinal,label:e.label,scope:e.scope,
      input:e.complete_input,output:e.complete_output,count:e.count,
      coordinate_inverse:true,scoped_inverse:true}));
    const defs=Object.fromEntries(ledger.complete_unchanged_definitions.map(d=>[d.name,pinIdentity(d)]));
    need(expectedEdits.length===78 && Object.keys(defs).length===17 &&
      equal(edits.complete_edits,expectedEdits) && equal(edits.complete_unchanged_definitions,defs) &&
      equal(edits.changed_definitions,["build_binding","cat_source_binding","public_f64_view_binding",
        "runner_command","qualify_resource7","main"]) && edits.whole_forward_and_two_inverses===true,
      "all78 actual edit proofs and17 entire unchanged definitions match original ledger");
    const obligations=report.complete_original_obligations;
    need(equal(obligations.original_groups,spec.original_groups) &&
      equal(obligations.complete_original_comparisons,spec.original_comparisons) &&
      obligations.original_comparisons===16365 && obligations.separate_F64_view_comparisons===1124 &&
      obligations.separate_F64_view_sessions===1175 &&
      equal(obligations.complete_preserved_constants,
        ["FORWARD_PROOFS","WHEEL_PROOF","GROUPS","SUITE_TIMEOUT_SECONDS"]) &&
      equal(obligations.initial_report_changed_fields,["schema"]) && obligations.canonical800_unchanged===true,
      "complete original constants, group order and separate F64 obligations");
    const face=report.complete_actual_source_interfaces;
    need(face.Generator_contract_native_enabled===false &&
      face.Generator_actual_source_qualification_present===false &&
      face.source_and_preparation_execute_in_separate_CPython===true &&
      face.preparation9_is_not_original11_or_original71===true &&
      face.preparation_outer_deadline_invented===false &&
      face.Generator_pending_gate_rejection?.type==="ValueError" &&
      face.Generator_pending_gate_rejection.message.includes("disabled until complete source receipt") &&
      equal(face.Generator_reader_parameters,["report","repository","build","build_sha","directory",
        "package","candidate","original26","preparation","stack_build","candidate_context","inputs"]) &&
      object(face.reader_cli_signatures) && Object.keys(face.reader_cli_signatures).length===3 &&
      Object.values(face.reader_cli_signatures).every(s=>typeof s==="string" && s.includes("candidate_context")) &&
      face.strict_F64_view_reader==="(report, repository, build, build_sha, output, inputs, candidate_context)",
      "complete actual source interfaces retain disabled original Generator and explicit context");
    const routes=report.complete_source_argv_routing;
    need(exactKeys(routes.complete35_commands,spec.original_groups) &&
      exactKeys(routes.separate_Generator_phase_commands,["qualify","custody"]) &&
      routes.fixture_status==="ARGUMENT_ROUTING_ONLY_INVALID_NATIVE_ADMISSION" &&
      routes.actual_case_or_reference_created===false && routes.native_processes===0 &&
      routes.Torch_processes===0 && routes.reference_programs_executed===false,
      "all35 complete argument routes remain source-only invalid-native fixtures");
    const scriptNames={
      bool27:"current_runtime_historical/run.py",integral24:"current_runtime_historical/run.py",
      original76:"current_runtime_legacy/run.py",sum32:"current_runtime_legacy/sum32.py",
      sum_f32_17:"sum_f32_review/fusion.py",current35:"current_runtime35.py",base270:"current_runtime270.py",
      live32:"current_runtime_live32.py",logical147:"logical_reductions/qualify.py",
      resource7:"current_runtime_resources/qualify.py",asstrided16:"current_runtime_asstrided/qualify.py",
      cat4:"current_runtime_cat4/run.py",metadata10:"current_runtime_metadata10/worker.py",
      public_f64_logical192:"public_f64_logical/qualify736.py",f64_48:"current_runtime_f64_fixtures.py",
      half47:"current_runtime_half_fixtures.py",half_logical264:"half_logical/run.py",
      half_transactions12:"half_logical/run.py"};
    for(const n of ["numeric_predicates","bf16_copy","half_mul","half_neg","half_addsub","wide_neg",
      "half_div","public_f64_arithmetic","same_f64_arithmetic","typed_relu","signbit",
      "typed_index_select","indexed_f32","forward_nograd","join_forward","spatial_forward"])
      scriptNames[n]=n+"/run.py";
    let sharedContext=null,sharedInterpreter=null;
    const getOption=(argv,key)=>{
      need(argv.filter(x=>x===key).length===1 && argv.indexOf(key)<argv.length-1,
        "one complete routing option: "+key);
      return argv[argv.indexOf(key)+1];
    };
    for(const name of spec.original_groups) {
      const row=routes.complete35_commands[name],argv=row.argv;
      const flags=["base270","generator131"].includes(name)?["-B"]:
        name==="sum_f32_17"?["-E","-S","-B"]:["-I","-S","-B"];
      const relative=name==="generator131"?PRIVATE_RUN:NS+"/"+scriptNames[name];
      need(Array.isArray(argv) && argv.every(x=>typeof x==="string") && row.process_started===false &&
        argv[0].startsWith("/") && equal(argv.slice(1,flags.length+1),flags) &&
        argv[flags.length+1]===repository+"/"+relative &&
        equal(row.source,pinIdentity(expected[relative])),"complete original command and source: "+name);
      const context=getOption(argv,"--candidate-context"),out=getOption(argv,"--output");
      if(sharedContext===null){sharedContext=context;sharedInterpreter=argv[0];}
      need(context===sharedContext && argv[0]===sharedInterpreter &&
        out.startsWith("/") && context.endsWith("/source-only-argv-context.json"),
        "same complete argument fixture and interpreter: "+name);
      if(name==="generator131")need(getOption(argv,"--phase")==="run" &&
        getOption(argv,"--side")==="a" && out.endsWith("/separate-generator-output"),
        "complete Generator run output and side route");
      else need(out.endsWith("/argv-"+name),"complete ordinary original route output: "+name);
    }
    for(const phase of ["qualify","custody"]) {
      const row=routes.separate_Generator_phase_commands[phase],argv=row.argv;
      need(row.process_started===false && row.timeout_seconds===600 &&
        equal(argv.slice(0,4),[sharedInterpreter,"-I","-S","-B"]) &&
        getOption(argv,"--phase")===phase &&
        getOption(argv,"--output").endsWith("/separate-generator-output"),
        "separate complete bounded Generator source route: "+phase);
    }
    const controls=report.private_Generator_run_controls;
    need(equal(controls.run_controller,pinIdentity(expected[PRIVATE_RUN])) &&
      equal(controls.original_controller,pinIdentity(expected["tools/current_runtime/main3908_generator131_v1/run.py"])) &&
      controls.whole_four_edit_derivation===true && controls.only_changed_definition==="main" &&
      controls.all_original_run_phase_bodies_identical===true && controls.exact_guard_positive===true &&
      controls.guard_fixture_is_not_actual_interpreter_qualification===true &&
      controls.actual_Torch_or_native_executed===false &&
      equal(controls.complete_original_Torch_provenance_checks,["python_matches","platform_matches","version_backend_matches","git_matches_oracle_build_pin","distribution_version_matches","direct_url_matches","direct_url_archive_sha256_matches","pip_report_url_matches","pip_report_archive_sha256_matches","pip_report_version_matches","pip_report_requested"]),
      "whole original Generator run body and all11 original provenance predicates");
    const originalGuardRefusals=["wrong_phase","wrong_implementation","optimized","bytecode_enabled","isolated","no_site","relative_requested_path","wrong_actual_interpreter"];
    need(exactKeys(controls.exact_guard_refusals,originalGuardRefusals) &&
      originalGuardRefusals.every(name=>exactKeys(controls.exact_guard_refusals[name],["type","message"]) &&
        controls.exact_guard_refusals[name].type==="ValueError" &&
        typeof controls.exact_guard_refusals[name].message==="string" &&
        controls.exact_guard_refusals[name].message.length>0),
      "all eight complete original private-run guard refusals");
    const proof=report.complete_proof_JSON_boundary_controls;
    const rejected=[];
    for(const side of ["a","b"]) {
      for(let index=0;index<7;index++)rejected.push({side,physical_index:index});
      for(const key of ["bytes","sha256"])rejected.push({side,identity_field:key});
    }
    need(equal(proof.complete_actual_historical_record,
        pinIdentity(expected["tools/current_runtime/main3908_original35_qualification_v1/source-evidence/public-cli.json"])) &&
      proof.historical_record_is_representation_control_only===true &&
      proof.old_direct_equality_failure_preserved===true && proof.two_complete_comparisons===true &&
      equal(proof.complete_A_B_field_rejections,rejected) && proof.array_order_rejected===true &&
      proof.fresh_physical_candidate_or_runtime_qualification_claimed===false,
      "all original Resource7 JSON-boundary controls with all seven physical fields retained");
    const loaded=report.complete_loaded_repository_modules;
    need(object(loaded) && Object.keys(loaded).length>0,"complete actual loaded repository module population");
    for(const [name,row]of Object.entries(loaded))need(exactKeys(row,["path","identity"]) &&
      typeof row.path==="string" && own(expected,row.path) && row.path.endsWith(".py") &&
      equal(row.identity,pinIdentity(expected[row.path])),"whole loaded current module: "+name);
    const official={run:identity(input.complete_run),jobs:identity(input.complete_jobs),
      artifacts:identity(input.complete_artifacts),whole_log:identity(input.complete_log)};
    const receipt={schema:"heptatorch.main3908.original402.complete-host-source-receipt.v1",
      status:"PASS_COMPLETE_ACTUAL_ORIGINAL402_SOURCE_RECEIPT_ONLY",
      source_publication:profile.source_publication,run:profile.run,job:profile.job,
      workflow:profile.workflow,attempt:profile.attempt,complete_official_identities:official,
      complete_parent_contract:profile.parent_contract,complete_checker:profile.checker,
      complete_coordinator_edits:profile.coordinator_edits,
      complete_original_pretty_report:completeIdentity,
      complete_original_compact_report:identity(compact),
      original_pretty_git_blob:gitBlob(originalPretty),
      complete_original_report_lossless_view:report,
      lossless_view_unsafe_integer_representation:"exact_integer preserves original token text; original report file remains separate unchanged bytes",
      compact_original_line:candidates[0].line,terminal_original_line:terminals[0].line,
      all_number_and_string_lexemes_preserved:true,lossless_parse_stats:parsed.stats,
      original_repository:repository,complete_source_inputs:402,compiled_complete_inputs:py.length,
      complete_physical_input_count:Object.keys(all).length,complete_loaded_module_count:Object.keys(loaded).length,
      artifact_descriptor:artifact,artifact_ZIP_downloaded:false,artifact_ZIP_custody_claimed:false,
      complete_checks:checks,check_count:checks.length,
      CPython_executed_by_host:false,native_executed_by_host:false,Torch_executed_by_host:false,
      archive_decoded_by_host:false,old402_receipt_qualifies_active402:false,
      native_qualified:false,numeric_qualified:false,whole_project_status:"HOLD"};
    return {receipt,complete_original_pretty_raw:originalPretty,
      complete_original_compact_raw:compact,producer_terminal:terminal};
  }
  return {admit,equal,integer};
}
