function reviewOriginal35NativeEntryFinal(I,U,gitBlob) {
  "use strict";
  const checks=[],sources=new Map(),sourceRows=[];
  const canon=x=>JSON.stringify(x,(k,v)=>v&&typeof v==="object"&&!Array.isArray(v)?Object.fromEntries(Object.keys(v).sort().map(n=>[n,v[n]])):v);
  const check=(ok,label,evidence=null)=>{if(!ok){const error=new Error("original35 independent final interface: "+label);error.complete_partial_checks=checks.slice();error.failed_evidence=evidence;throw error;}checks.push({ordinal:checks.length,label,pass:true,evidence});};
  const equal=(a,b,label)=>check(canon(a)===canon(b),label,typeof a==="string"&&typeof b==="string"?{expected_whole:U.identity(b),observed_whole:U.identity(a),complete_texts_in_input:true}:{complete_expected:b,complete_observed:a});
  const id=s=>({blob_sha:gitBlob(s),...U.identity(s)});
  const pinId=p=>({blob_sha:p.blob_sha,bytes:p.bytes,sha256:p.sha256});
  check(I.schema==="heptatorch.original35.native-entry-final-independent-input.v1","fixed complete source input schema");
  for(const row of I.complete_sources){
    check(row&&typeof row.raw==="string"&&typeof row.role==="string"&&!sources.has(row.role),"unique full source "+row.role);
    const actual=id(row.raw);
    equal(actual,pinId(row.pin),"complete Git/UTF8 identity "+row.role);
    sources.set(row.role,row);sourceRows.push({role:row.role,path:row.path,...actual});
  }
  const S=role=>{check(sources.has(role),"complete source available "+role);return sources.get(role).raw;};
  const J=role=>JSON.parse(S(role));
  const has=(role,text,label)=>{const raw=sources.get(role).raw;check(raw.includes(text),label,{role,character_offset:raw.indexOf(text),complete_required_source:text});};
  const no=(role,text,label)=>check(!sources.get(role).raw.includes(text),label,{role,forbidden_source:text});
  const func=(raw,name)=>{const marker="def "+name+"(";let at=raw.indexOf(marker);
    check(at>=0&&(at===0||raw[at-1]==="\n")&&raw.indexOf("\n"+marker,at+marker.length)<0,"one complete top-level function "+name);
    const tail=raw.slice(at+marker.length),m=/\n(?:def |class |if __name__)/.exec(tail);
    return raw.slice(at,m?at+marker.length+m.index+1:raw.length);
  };
  const reverseLedger=(ledger,before,after,label)=>{
    check(typeof before==="string"&&typeof after==="string","whole inverse strings "+label);
    equal(ledger.complete_before,before,"complete beforeimage "+label);
    equal(ledger.complete_after,after,"complete afterimage "+label);
    equal(id(before),pinId(ledger.before||ledger.original),"before identity "+label);
    equal(id(after),pinId(ledger.after||ledger.current),"after identity "+label);
    let raw=before;
    for(let ordinal=0;ordinal<ledger.complete_edits.length;ordinal++){
      const e=ledger.complete_edits[ordinal],at=e.character_offset;
      check(Number.isSafeInteger(at)&&at>=0&&at===e.byte_offset,"ASCII exact coordinate "+label+" "+ordinal);
      equal(U.identity(raw),e.complete_input,"whole edit input "+label+" "+ordinal);
      check(raw.slice(at,at+e.before.length)===e.before,"exact before span "+label+" "+ordinal);
      raw=raw.slice(0,at)+e.after+raw.slice(at+e.before.length);
      equal(U.identity(raw),e.complete_output,"whole edit output "+label+" "+ordinal);
    }
    equal(raw,after,"whole forward "+label);
    for(let ordinal=ledger.complete_edits.length-1;ordinal>=0;ordinal--){
      const e=ledger.complete_edits[ordinal],at=e.character_offset;
      equal(U.identity(raw),e.complete_output,"reverse full output "+label+" "+ordinal);
      check(raw.slice(at,at+e.after.length)===e.after,"reverse exact span "+label+" "+ordinal);
      raw=raw.slice(0,at)+e.before+raw.slice(at+e.after.length);
      equal(U.identity(raw),e.complete_input,"reverse full input "+label+" "+ordinal);
    }
    equal(raw,before,"whole original recovered "+label);
    return {edits:ledger.complete_edits.length,before:id(before),after:id(after),whole_forward:true,whole_reverse:true};
  };
  const ns="tools/current_runtime/main3908_original35_execution_v1";
  const run=S("native-run-fixed.py"),oldRun=S("native-run.py"),common=S("execution_common.py"),
        genCommon=S("original:tools/current_runtime/main3908_generator131_v1/common.py"),
        genRun=S("original:tools/current_runtime/main3908_generator131_v1/run.py"),
        activation=S("activation.py"),reference=S("reference.py"),archive=S("archive.py"),
        checker=S("check_source.py"),workflow=S("final-workflow.yml"),contract=J("final-contract.json"),
        parent=J("baseline:tests/main3908_original35_candidate_v1/coordinator-contract.json"),
        genParent=J("original:Generator-contract.json"),
        assets=J("runtime-inputs.json"),q=J("Generator64-published-template.json");
  const physicalFix=J("Generator-physical-boundary-delta.json"),
        cascade=J("physical-contract-workflow-cascade.json"),archiveFix=J("archive-hardlink-delta.json");
  const inverses=[];
  inverses.push(reverseLedger(physicalFix,oldRun,run,"Generator decimal physical row"));
  equal(physicalFix.complete_edits.length,1,"only one current Generator row conversion");
  equal(physicalFix.complete_original_Generator_common.raw,genCommon,"repair includes entire unchanged original Generator common");
  equal(physicalFix.complete_execution_common.raw,common,"repair includes entire unchanged new execution common");
  const corrected=func(run,"generator_phase"),oldGeneratorPhase=func(oldRun,"generator_phase");
  check(corrected!==oldGeneratorPhase,"the Generator phase body contains the explicit representation edit");
  for(const name of [...oldRun.matchAll(/^def ([A-Za-z_][A-Za-z0-9_]*)\(/gm)].map(x=>x[1]).filter(x=>x!=="generator_phase"))
    equal(func(run,name),func(oldRun,name),"entire other run function unchanged "+name);
  const fields=["st_dev","st_ino","st_mode","st_size","st_mtime_ns","st_ctime_ns","st_nlink"];
  has("execution_common.py",'FIELDS = ("st_dev", "st_ino", "st_mode", "st_size", "st_mtime_ns", "st_ctime_ns", "st_nlink")',"seven original field names and order");
  has("execution_common.py","old, new = ({key:getattr(row,key) for key in FIELDS} for row in (before,after))","new common retains Python integers, not lossy float conversion");
  has("original:tools/current_runtime/main3908_generator131_v1/common.py","tuple(str(getattr(row, field)) for field in FIELDS)","original Generator uses exact decimal physical values");
  has("original:tools/current_runtime/main3908_generator131_v1/common.py",'"physical": dict(zip(FIELDS, observed[0]))',"original row retains every physical name");
  has("native-run-fixed.py",'C.need({**physical_input, "physical":{key:str(physical_input["physical"][key])\n                                             for key in C.FIELDS}} == row,',"whole Generator row comparison preserves identity, mode and every key");
  equal(physicalFix.original_Generator_report_changed,false,"original Generator report unchanged");
  equal(physicalFix.original_Generator_inputs_or_native_predicates_changed,false,"original Generator input and native predicates unchanged");
  equal(physicalFix.physical_fields_removed,false,"no physical field removed");
  equal(physicalFix.CPython_executed,false,"author row repair is source-only");
  inverses.push(reverseLedger(cascade.complete_contract,S("final-contract-draft.json"),S("final-contract.json"),"current contract pin cascade"));
  inverses.push(reverseLedger(cascade.complete_workflow,S("final-workflow-draft.yml"),workflow,"current workflow pin cascade"));
  equal(cascade.complete_contract.complete_edits.length,3,"three contract pin lines only");
  equal(cascade.complete_workflow.complete_edits.length,15,"fifteen workflow pin and CLI lines only");
  equal(cascade.complete_run_fix,pinId(sources.get("Generator-physical-boundary-delta.json").pin),"cascade binds full one-edit repair");
  check(cascade.workflow_still_disabled&&cascade.old_review_candidate_preserved&&!cascade.CPython_executed&&!cascade.native_executed,"failed source draft preserved and workflow remains disabled");
  inverses.push(reverseLedger(archiveFix,S("archive-draft-v1.py"),archive,"archive legal hardlink snapshots"));
  equal(archiveFix.complete_edits.length,1,"only archive physical link predicate changed");
  has("original:tests/pinned_reference_custody.py","Local isolated consumers may hardlink the same immutable pool.","original snapshot contract explicitly permits hardlinks");
  has("original:tests/pinned_reference_custody.py","if not destination.exists():os.link(pooled,destination)","original installed snapshot actually creates hardlinks");
  has("archive.py","stat.S_ISREG(before.st_mode) and before.st_nlink >= 1","archive accepts complete regular original snapshots");
  has("archive.py","C.need(old == new and count == before.st_size","archive retains complete seven-field before/after and byte length");
  has("archive.py",'member = tarfile.TarInfo("evidence/" + name)',"each path has a new independent regular TAR member");
  has("archive.py","tar.addfile(member,content)","each archived member carries full bytes");
  has("archive.py",'C.need({"bytes":count,"sha256":digest.hexdigest()} == before[name]["identity"],',"every whole TAR member body is read back");
  has("archive.py",'C.need(inventory(args.output) == before and verified == list(before),',"complete original output inventory and order remain required");
  has("archive.py",'C.need(not any(tail), "only normal TAR end padding after the full member census")',"complete gzip EOF and TAR tail consumed");
  has("execution_common.py",'before.st_nlink == 1, "unique ordinary input"',"runtime input single-link gate not loosened by archive repair");
  check(archiveFix.original_reference_predicates_changed===false&&archiveFix.native_gate_predicates_changed===false&&archiveFix.Python_or_archive_executed===false,"archive correction does not transfer actual runtime or reference qualification");


  const expectedPhases=["receipts","active-source","reference","cold","inputs","generator-source","generator-prepare","f64","original35"];
  has("native-run-fixed.py",'PHASES = ("receipts","active-source","reference","cold","inputs",\n          "generator-source","generator-prepare","f64","original35")',"all nine actual phase entries remain ordered");
  const signatures={
    "native-run-fixed.py":{receipts:["args","spec","inputs","invoke"],active_source:["args","spec","inputs","invoke"],reference:["args","spec","inputs","invoke"],cold:["args","spec","inputs","invoke"],inputs_phase:["args","spec","inputs","invoke"],generator_phase:["args","spec","inputs","invoke","phase"],f64:["args","spec","inputs","invoke"],original35:["args","spec","inputs","invoke"],finalize:["args","spec","inputs"]},
    "activation.py":{activate:["C","repository","spec","inputs"],admit_fresh_active402:["C","repository","path","active","inputs"],F64_complete_proof_controls:["C","repository","active","inputs"]},
    "reference.py":{install:["C","repository","output","spec","inputs","invoke","environment"]},
    "source_receipts_v5.py":{admit_original402:["repository","qualification","parent_contract_raw","inputs"],admit_Generator64:["repository","active_contract_raw","common","inputs","qualification","semantic_evidence"]},
    "archive.py":{package:["args","spec","inputs"]}
  };
  for(const [role,names] of Object.entries(signatures))for(const[name,expected]of Object.entries(names)){
    const raw=sources.get(role).raw,m=new RegExp("^def "+name+"\\(([^)]*)\\):","m").exec(raw);
    check(!!m,"actual callable declaration "+role+" "+name);
    equal(m[1].split(",").map(x=>x.trim()),expected,"exact complete parameters "+role+" "+name);
    has("check_source.py",'"'+name+'":[', "source gate explicitly inspects interface "+name);
  }
  has("check_source.py","inspect.signature(getattr(modules[module_name],name))","actual CPython gate will inspect real functions");
  has("check_source.py","sys.addaudithook(audit)","source gate has process/Torch/network/FFI audit hook");
  for(const category of ["process_starts","Torch_imports","network_connections","FFI_calls"])
    has("check_source.py",'"'+category+'":0',"source-only exact zero category "+category);
  has("check_source.py","compile(tree,str(path),\"exec\",dont_inherit=True,optimize=0)","complete actual CodeType compilation without optimized assertions");
  has("check_source.py",'code.co_filename == str(path)',"source gate binds real source filenames");
  has("check_source.py",'if spec["actual_source_activation"] is None:',"pending input does not fabricate active F64 proof control");
  has("check_source.py",'"actual_current_F64_control_executed":False',"pending actual F64 control marked unexecuted");
  has("activation.py",'tree = ast.parse(', "F64 boundary control reads actual current AST");
  has("activation.py",'"actual_runtime_proof_claimed":False',"F64 boundary fixture is explicitly non-native");
  has("activation.py",'allow_nan=False)',"F64 current expression rejects non-finite JSON");
  has("execution_common.py",'sys.version_info[:2] == (3, 12)',"fixed CPython3.12 runtime");
  has("execution_common.py",'and __debug__ and not sys.flags.optimize and sys.flags.isolated',"original assertions and isolation retained");
  has("execution_common.py",'and sys.flags.no_site and sys.flags.dont_write_bytecode',"source phases require no-site and no bytecode writes");
  has("execution_common.py",'object_pairs_hook=pairs, parse_constant=invalid',"complete strict JSON duplicate-key and non-finite rejection");
  has("execution_common.py",'if len(raw) > 900000:',"large report storage preserves whole originals plus bounded parts");
  has("execution_common.py",'"original_whole_preserved":True, "storage_parts_are_not_transport_streams":True',"storage splitting is not mistaken for new transport qualification");
  has("original:tests/current_runtime_fixtures.py","raw = inputs.bind(path, expected) if inputs is not None else path.read_bytes()","restoration uses the original input object API");
  has("execution_common.py",'if type(expected) is str:',"new input binder accepts original exact SHA string");
  has("execution_common.py",'need(row["identity"]["sha256"] == expected,',"original SHA string still checked exactly");
  has("native-run-fixed.py",'args.repository, args.output / "fixed-sources/original26", inputs)',"original26 restorer receives the actual complete input object");
  has("native-run-fixed.py",'args.repository, args.output / "fixed-sources/candidate31", inputs)',"candidate31 restorer receives the actual complete input object");
  equal(contract.fixed402_original_inputs["tests/current_runtime_fixtures.py"],pinId(sources.get("original:tests/current_runtime_fixtures.py").pin),"original fixture dependency exactly belongs to frozen402");
  has("original:tests/current_runtime_generator_fixtures.py","from current_runtime_fixtures import read, require, restore, safe_name, sha","fixture importer routes through the complete checked dependency");
  has("original:tests/current_runtime_fixtures.py","require(seen == set(pins) and seen_directories == set(directory_modes),","original complete archive inventory checks remain called");
  has("native-run-fixed.py",'candidate = provider.from_context(context_path, inputs.bind)',"source-owned candidate provider gets original whole-byte binder");
  has("native-run-fixed.py",'candidate.admit_build(candidate.build, C.identity(build_raw)["sha256"])',"whole real build admitted through original provider");
  has("native-run-fixed.py",'["whole_cold_products_compared"] == 132',"all132 actual products required before application");
  has("native-run-fixed.py",'built["functions"] == 3908 and len(built["units"]) == 64',"exact source function and object population");
  has("native-run-fixed.py",'root / "streamed-linker/toolchain/hepta-stack-budget"',"original HIASTKR1 toolchain path separate from public launcher");
  has("native-run-fixed.py",'fixtures.restore_original26(', "real unchanged original26 restore function is called");
  has("native-run-fixed.py",'fixtures.restore_candidate(', "real unchanged candidate31 restore function is called");
  has("native-run-fixed.py",'value["application_side"] == "a" and value["other_side_application_executed"] is False',"same-workspace sidea is explicit");
  has("native-run-fixed.py",'C.decode(raw) == value["complete_candidate_context"]',"full candidate context re-read");
  has("native-run-fixed.py",'result["after"] == {name:True for name in result["complete_inputs"]}',"original boolean recheck report API");
  has("original:tools/current_runtime/main3908_generator131_v1/common.py","results[filename] = True","original Generator recheck really returns booleans");
  has("native-run-fixed.py",'"--original-package-root", current["original26"]',"real Generator original package CLI");
  has("native-run-fixed.py",'"--candidate", current["candidate31"]',"real Generator candidate CLI");
  has("native-run-fixed.py",'"--stack-build", current["stack_build"]',"original stack-tool build passed to Generator");
  has("native-run-fixed.py",'"--side", current["application_side"]',"explicit actual candidate side passed");
  has("original:tools/current_runtime/main3908_generator131_v1/run.py",'choices=("source", "prepare", "run", "qualify", "custody")',"original Generator accepts the source/prepare phase names");
  has("native-run-fixed.py",'process = invoke("Generator-" + phase, argv, args.repository, args.output, None)',"no invented aggregate preparation deadline");
  has("native-run-fixed.py",'"preparation9_is_not_original11_or_original71":True',"preparation and original process ledgers remain separate");
  const proc=S("original:tests/current_runtime_process.py");
  check(proc.includes("class ProcessTree:")&&proc.includes("def __init__(self, pid):")&&proc.includes("def track(self):")&&proc.includes("def running(self):")&&proc.includes("def stop(self):"),"all real original ProcessTree methods exist");
  for(const fragment of ["tree = module.ProcessTree(child.pid)","tree.track()","tree.running()","tree.stop()","tree.cleanup_errors"])
    has("native-run-fixed.py",fragment,"original process-tree API called: "+fragment);
  has("native-run-fixed.py","start_new_session=True, env=os.environ.copy()","outer process session is separate and required context inherited");
  has("native-run-fixed.py",'record["exit_code"] == 0',"outer nonzero status still rejected");
  has("native-run-fixed.py",'and not record["timed_out"] and not record["forced_cleanup"]',"outer timeout and cleanup refusals retained");
  has("native-run-fixed.py",'and not record["remaining_owned_processes"] and not record["cleanup_errors"]',"outer remaining processes and cleanup errors rejected");
  has("native-run-fixed.py",'for channel in ("stdout","stderr"):',"both original child streams saved in finally");
  has("native-run-fixed.py",'C.report(directory / "intent.json", record)',"intent precedes process launch");
  has("native-run-fixed.py",'"outer_wrapper_is_not_an_original_inner_process":True',"outer wrappers not relabelled as original tool processes");
  has("native-run-fixed.py",'result["error"] = traceback.format_exc()', "full original phase failure traceback retained");
  has("native-run-fixed.py",'C.report(args.output / ("phase-"+args.phase+".json"),result)', "whole phase report always retained");
  has("reference.py",'"-m", "venv", "--copies", str(venv)',"explicit private interpreter copied into disjoint environment");
  has("reference.py",'python.resolve(strict=True) == python and python.is_file() and not python.is_symlink()',"physical private interpreter admitted");
  has("reference.py",'wheel = expected["wheel"]["url"] + "#sha256=" + expected["wheel"]["sha256"]',"original wheel URL and complete SHA preserved");
  has("reference.py",'"--report", str(install_report), "-r", str(requirements), wheel]',"original URL installation report and requirement bytes preserved");
  has("reference.py",'str(repository / "tests/prepare_independent_reference_wheel.py")',"complete original independent-wheel preparation helper called");
  has("reference.py",'str(repository / "tests/pinned_reference_custody.py")',"complete original private installed-custody helper called");
  has("reference.py",'"--prepare-installed", "--repository", str(repository)',"real original installed-custody CLI");
  has("reference.py",'C.need(len(wheel_raw) == 209530490',"complete independent official wheel length enforced");
  has("reference.py",'repository, output, 60)',"original strict import deadline60 retained");
  has("reference.py",'observed["stdout"]["bytes"] == 0',"reference preflight original empty stdout");
  has("reference.py",'observed["stderr"]["bytes"] == 0',"reference preflight original empty stderr");
  has("reference.py",'"private_environment_in_application_archive":False',"external private environment not claimed archived");
  has("reference.py",'"original_eleven_provenance_checks_still_required_by_every_original_oracle":True',"original provenance obligations remain mandatory");
  has("original:tests/prepare_independent_reference_wheel.py","--repository","original wheel helper accepts repository CLI");
  equal(assets.assets["tests/prepare_independent_reference_wheel.py"].sha256,sources.get("original:tests/prepare_independent_reference_wheel.py").pin.sha256,"whole original wheel helper bound by55-input catalog");
  for(const flag of ["--candidate-context","--build-directory","--expected-build-sha256","--torch-python","--output"])
    has("native-run-fixed.py",'"'+flag+'"',"explicit actual F64 producer argument "+flag);
  for(const flag of ["--candidate-context","--build-directory","--expected-build-sha256","--directory","--output"])
    has("original:tests/main3908_original35_candidate_v1/qualify_f64_view.py",flag,"real original F64 pure reader accepts "+flag);
  has("native-run-fixed.py",'physical["cases"] == 1124 and physical["native_sessions"] == 1175',"complete original separate F64 denominator");
  has("native-run-fixed.py",'physical["complete_raw_physical_replay"] is True',"independent raw F64 bytes must replay");
  has("native-run-fixed.py",'physical["strict_reference_qualified"] is True',"strict F64 reference remains required");
  has("native-run-fixed.py",'physical["original_eleven_provenance_checks_recomputed"] is True',"all11 actual F64 reference checks required");
  has("native-run-fixed.py",'result["required_cases_total"] == result["executed_cases_total"] == 16365',"all original16365 comparisons actually executed");
  has("native-run-fixed.py",'len(result["suites"]) == 35 and result["all_suites_executed"] is True',"all35 groups mandatory");
  has("native-run-fixed.py",'result["required_suites"] == spec["original_group_order"]',"original suite order retained");
  has("native-run-fixed.py",'row["cases"] == result["required_cases"][row["name"]]',"per-suite exact original denominators preserved");
  has("native-run-fixed.py",'result["all_inputs_unchanged"] is True and result["failures"] == []',"original successful input custody and no failures required");
  has("native-run-fixed.py",'passed = len(summaries) == len(PHASES) and not failures',"all nine full phase receipts required for terminal success");
  has("native-run-fixed.py",'"outer_wrapper_records_not_added_to_original_process_denominators":True',"final terminal preserves denominator meanings");
  has("native-run-fixed.py",'"dptr_candidate_qualified":False,"full_project_status":"HOLD"',"unexecuted dptr/global qualification remains held");


  const helperRole="baseline:tests/main3908_original35_candidate_v1/coordinator_generator.py";
  const privateRole="baseline:tools/current_runtime/main3908_original35_qualification_v1/generator-run.py";
  has(helperRole,'expected, python, flags = PRIVATE_RUN, self.torch_python, ["-B"]',"only Generator run uses private Torch interpreter");
  has(helperRole,'expected, python, flags, extra = RUN, Path(sys.executable), ["-I", "-S", "-B"], []',"qualify and custody retain original isolated controller");
  has(helperRole,'"--expected-torch-python-sha256", self.torch_identity["sha256"]',"private executable whole SHA passed");
  has(helperRole,'"--expected-torch-python-bytes", str(self.torch_identity["bytes"])',"private executable whole length passed");
  has(helperRole,'self.inputs.bind(script.with_name("generator-run-edits.json"), PRIVATE_RUN_LEDGER)',"complete controller derivation bound before private run");
  has(helperRole,'CONTROLLER_TIMEOUT_SECONDS[phase]',"original distinct controller timeout applies");
  has(helperRole,'run_phase["complete_result"]["complete_original_report"] == report',"complete actual original Generator report bound before pure qualification");
  has(helperRole,'self.inputs.bind(self.root / "application/report.json")',"whole original application report read");
  has(privateRole,'not sys.flags.isolated and not sys.flags.no_site',"private run explicitly requires site-enabled original oracle interpreter");
  has(privateRole,'Path(sys.executable).absolute() == requested_python',"private interpreter must really be requested entity");
  has(privateRole,'"bytes": args.expected_torch_python_bytes',"private interpreter complete bytes pin enforced");
  has(privateRole,'"sha256": args.expected_torch_python_sha256',"private interpreter complete SHA pin enforced");
  const expectedScalarFields={
    schema:"heptatorch.main3908.original35.execution-contract.v1",status:"SOURCE_DRAFT_NATIVE_DISABLED",
    execution_enabled:false,actual_source_activation:null,parent14_publication:"31e2b01c57b1965f75beb2e89fbe2c5c35129cee",
    candidate_profile:"main3908",candidate_functions:3908,candidate_units:64,candidate_calls:43583,candidate_actual_relocations:32732,
    strict_global_relocation_limit:32768,complete_original_double_cold_required:true,
    original_runtime_children:130,original_streamed_linker_children:8,original_cold_products:132,
    application_side:"a",other_side_numerical_qualification_claimed:false,
    original_groups:35,original_comparisons:16365,separate_F64_view_comparisons:1124,separate_F64_view_sessions:1175,
    Generator_preparation_process_obligations:9,Generator_original_compile_obligations:11,
    Generator_original_process_obligations:71,Generator_original_comparison_obligations:131,
    Generator_reordered_original_objects:64,Generator_joint_original_objects:63,Generator_joint_object:1,
    Generator_joint_source_calls:43591,Generator_joint_external_calls:32739,
    unchanged_reference_provenance_checks:11,original_Generator_run_timeout_seconds:600,
    original_Generator_qualification_custody_controller_timeout_seconds:600,
    preparation_aggregate_timeout_invented:false,active402_CPython_preflight_required:true,
    original402_source_receipt_reused_as_active402:false,canonical800_modified:false,
    original_numeric_or_resource_predicates_modified:false,original_comparison_values_changed:false,
    native_executed_during_generation:false,Torch_executed_during_generation:false,
    numerical_qualification:"HOLD",full_project_status:"HOLD"};
  for(const[key,value]of Object.entries(expectedScalarFields))equal(contract[key],value,"exact contract scope "+key);
  equal(contract.original_group_order,parent.original_groups,"all35 original ordered group names");
  equal(contract.original_comparisons,parent.original_comparison_total,"original16365 unchanged from full parent");
  equal(contract.fixed402_original_inputs,parent.original_files,"all285 original source manifest rows untouched");
  equal(contract.fixed402_parent_package_inputs,parent.package_files,"all117 parent package source manifest rows untouched");
  equal(contract.active402_package_inputs,parent.package_files,"disabled draft does not fabricate an active402 manifest");
  equal(Object.keys(parent.original_files).length,285,"complete original manifest population");
  equal(Object.keys(parent.package_files).length,117,"complete current parent package population");
  equal(parent.complete_source_file_count,402,"old full402 source denominator");
  equal(contract.Generator_original_packing_limits,genParent.packing_limits,"original Generator packing limits unchanged");
  equal(contract.Generator_original_native_limits,genParent.native_limits,"original Generator native limits unchanged");
  equal(contract.Generator_original_source_builder_limits,genParent.original_source_builder_limits,"original Generator builder limits unchanged");
  equal(contract.Generator_original_process_limits,genParent.process_limits,"original Generator process limits unchanged");
  equal(contract.private_Torch_run_flags,["-B"],"private original oracle flags");
  equal(contract.isolated_source_preparation_reader_flags,["-I","-S","-B"],"isolated source/preparation/reader flags");
  equal(contract.original_cold_phase_order,["source","linker-source","toolchain","streamed-a","streamed-b","linker-bind","cold","custody"],"all original public cold phases");
  equal(contract.candidate_source,{bytes:12839315,sha256:"b43c58aa8cda154755ad5843a3e66b0d113c68cb842ab9eff4ac794350910165"},"fixed original3908 source owned identity");
  equal(contract.candidate_image,{bytes:14401536,sha256:"29e86f95955720263a44ddb444487bf2b62c7447282fd3e038afd5860ec8f166"},"fixed original3908 native identity, not dptr candidate");
  const oldQ=J("Generator64-input-template.json"),qReversed=JSON.parse(JSON.stringify(q));
  equal(oldQ.qualification.publication,null,"prior exact Generator storage template was pending");
  equal(q.qualification.publication,"a8b6407fea42c129ba1ddadbfb778d7a87bc7835","real separately published Generator storage now bound");
  qReversed.qualification.publication=null;
  equal(qReversed,oldQ,"only storage publication field changed in Generator template");
  equal(q.qualification.source_run_id,50569940649,"real Generator source run tuple");
  equal(q.qualification.source_job_id,156039285540,"real Generator source job tuple");
  equal(q.qualification.source_publication,"f47a10a14a56d94739ee0e7d3570b08c2a1d01bf","real Generator source head tuple");
  equal(q.qualification.native_qualified,false,"Generator source tuple grants no native qualification");
  equal(q.original_byte_publication,"5334a1e27c3c99a9f5ec080b04848735d4adf5db","original eleven-byte receipt publication kept separate");
  equal(q.semantic_evidence.publication,"1c841c659a2c95dd944c1e2703ce4dea126af606","independent full source semantics publication");
  equal(q.semantic_evidence.root_admission.blob_sha,"f45d1236c7404477b06f62878ba939a2458538c0","full root source admission pin");
  equal(q.semantic_evidence.report.blob_sha,"cc135f4fbc651456f0faf4cf95dbceddf25722ac","whole563510B independent source result pin");
  equal(q.native_or_Torch_execution_enabled,false,"published storage alone enables no actual native or Torch execution");
  const reportRows=Object.entries(q.qualification.complete_original_files);
  equal(reportRows.length,11,"all original eleven reports available by exact fixed locator");
  equal(reportRows.reduce((n,[p,v])=>n+v.identity.bytes,0),14349252,"all original eleven report bytes retained");
  for(const[name,row]of reportRows){let offset=0;
    for(let k=0;k<row.parts.length;k++){const p=row.parts[k];equal(p.index,k,"stored part ordinal "+name+" "+k);equal(p.byte_offset,offset,"stored part contiguous offset "+name+" "+k);check(Number.isSafeInteger(p.bytes)&&p.bytes>=0&&p.bytes<=900000,"whole bounded storage part "+name+" "+k);offset+=p.bytes;}
    equal(offset,row.identity.bytes,"whole report storage extent "+name);
  }
  equal(contract.future_required_Generator64_qualification_template,pinId(sources.get("Generator64-published-template.json").pin),"contract binds the real updated storage template");
  has("source_receipts_v5.py",'source_run_id',"source reader consumes fixed source run field");
  has("source_receipts_v5.py",'source_job_id',"source reader consumes fixed source job field");
  has("source_receipts_v5.py",'f45d1236c7404477b06f62878ba939a2458538c0',"source reader binds whole root semantic admission");
  has("activation.py",'set(result["complete_active_files"]) == {GENERATOR, COORDINATOR, F64}',"three complete future activation files are exact");
  has("activation.py",'len(row["complete_edits"]) == {GENERATOR:4, COORDINATOR:6, F64:1}[row["path"]]',"exact4/6/1 future source transformations");
  has("activation.py",'active["complete_source_file_count"] == 402',"new active source denominator remains402");
  has("activation.py",'active["original_files"] == parent["original_files"]',"all285 original inputs unchanged by activation");
  has("activation.py",'if name not in (GENERATOR, F64))',"only Generator contract and F64 differ inside original402 package map");
  has("activation.py",'["complete_other400_inputs_unchanged"] is True',"other400 actual source inputs must be complete and unchanged");
  has("activation.py",'["changed_HIA_source_files"] == 0',"no original HIA code modified by activation");
  has("native-run-fixed.py",'invoke("active402-complete-CPython", argv, args.repository, args.output, None)',"fresh active402 actual CPython phase separately invoked");
  has("native-run-fixed.py",'A["active_coordinator_identity"]["sha256"]',"fresh active coordinator contract SHA passed to actual source checker");
  has("native-run-fixed.py",'local("activation.py", spec, inputs).admit_fresh_active402(',"fresh actual active402 report semantically consumed");
  has("execution_common.py",'spec["execution_enabled"] is True and spec["actual_source_activation"] is not None',"missing actual source activation always rejects native path");


  equal(assets.asset_count,55,"complete additional asset count");
  equal(Object.keys(assets.assets).length,55,"all runtime asset locator rows present");
  equal(assets.asset_bytes,24644573,"fixed additional original asset bytes");
  equal(Object.values(assets.assets).reduce((n,v)=>n+v.bytes,0),24644573,"whole asset extent recomputed");
  equal(assets.archive_decoded_here,false,"runtime archive catalog is not an archive execution claim");
  equal(contract.runtime_inputs,pinId(sources.get("runtime-inputs.json").pin),"whole catalog identity bound");
  const mapNames={"activation.py":"activation.py","archive.py":"archive.py","check_source.py":"check_source.py","common.py":"execution_common.py","reference.py":"reference.py","run.py":"native-run-fixed.py","source_receipts.py":"source_receipts_v5.py"};
  equal(Object.keys(contract.execution_sources).sort(),Object.keys(mapNames).sort(),"all seven final Python source entries");
  const actualSources={};
  for(const[name,role]of Object.entries(mapNames)){const row=sources.get(role);equal(contract.execution_sources[name],pinId(row.pin),"current source pin "+name);actualSources[ns+"/"+name]=pinId(row.pin);}
  actualSources[ns+"/runtime-inputs.json"]=pinId(sources.get("runtime-inputs.json").pin);
  actualSources[ns+"/activate.js"]=pinId(sources.get("activation_v3.js").pin);
  actualSources[ns+"/basis/f64-proof-repair.json"]=pinId(sources.get("F64-fix-result.json").pin);
  actualSources[ns+"/contract.json"]=pinId(sources.get("final-contract.json").pin);
  const expectedPins={...parent.original_files,...parent.package_files,...assets.assets,
     "tests/main3908_original35_candidate_v1/coordinator-contract.json":pinId(sources.get("baseline:tests/main3908_original35_candidate_v1/coordinator-contract.json").pin),
     ...actualSources};
  const marker="          pins = ",at=workflow.indexOf(marker),end=workflow.indexOf("          for name,pin in pins.items():",at);
  check(at>=0&&end>at&&workflow.indexOf(marker,at+marker.length)<0,"one complete exact workflow source-pin JSON map");
  const wfPins=JSON.parse(workflow.slice(at+marker.length,end).trim());
  equal(Object.keys(wfPins).sort(),Object.keys(expectedPins).sort(),"workflow covers exact original402, extra assets and new sources");
  equal(Object.keys(wfPins).length,469,"all469 complete workflow pins");
  for(const[path,pin]of Object.entries(expectedPins)){
    equal(wfPins[path],{bytes:pin.bytes,sha256:pin.sha256},"actual whole workflow source pin "+path);
    check(workflow.includes("            /"+path+"\n"),"exact source path included in checkout "+path);
  }
  const names=[...workflow.matchAll(/^      - name: (.+)$/gm)].map(m=>JSON.parse(m[1]));
  equal(names.length,18,"exact18-step workflow");
  equal(names.slice(6,15),expectedPhases.map(p=>"Complete original35 phase: "+p),"nine phases in original required order");
  check(workflow.includes("  native:\n    if: false\n"),"native job remains explicitly disabled");
  check(workflow.includes("permissions:\n  contents: read\n"),"workflow has read-only repository permission");
  check(workflow.includes('ref: "\${{ github.sha }}"'),"same-commit complete source checkout");
  for(const[ref,path]of [[contract.baseline_commit,"baseline"],[contract.upstream_commit,"hepta"],[contract.canonical_parent_commit,"canonical-parent"]]){
    check(workflow.includes('ref: "'+ref+'"')&&workflow.includes('path: "'+path+'"'),"fixed separate checkout "+path);
  }
  const runCommands=workflow.split("\n").filter(l=>l.includes(ns+"/run.py")&&l.includes("--phase "));
  equal(runCommands.length,10,"one isolated process per nine phases plus finalization");
  for(const [k,line]of runCommands.entries()){
    const expected=k<9?expectedPhases[k]:"finalize";
    check(line.includes("python3.12 -I -S -B")&&line.includes("--phase "+expected+" "),"one actual isolated CPython command "+expected);
    check(line.includes("--contract-sha256 "+sources.get("final-contract.json").pin.sha256),"current whole contract pin in command "+expected);
    for(const flag of ["--repository","--baseline","--upstream","--canonical-parent","--reference-environment","--output","--execution-source-report"])
      check(line.includes(flag+" "),"required root/report CLI "+expected+" "+flag);
  }
  const always=(workflow.match(/        if: always\(\)/g)||[]).length;
  equal(always,3,"finalize, archive and upload always preserve failures");
  check(workflow.includes('\${{ runner.temp }}/main3908-original35-artifact/')&&workflow.includes('\${{ runner.temp }}/main3908-original35-execution-source/'),"both complete original output archive and external source report uploaded");
  check(workflow.includes("include-hidden-files: true"),"hidden output members not silently omitted by upload");
  check(workflow.includes('if-no-files-found: "error"'),"missing archive is an explicit failure");
  check(workflow.includes('before.st_nlink==1,name'),"source checkout pin verification retains single-link predicate");
  equal(I.original402_actual_report_not_supplied,true,"real original402 receipt remains absent in this review");
  equal(I.actual_execution_permissions,{Python:false,native:false,Torch:false,archive:false,job_logs:false,refs:false},"review has no actual runtime or artifact operation");
  return {
    schema:"heptatorch.original35.native-entry-final-independent-review.v1",
    status:"PASS_COMPLETE_FINITE_NATIVE_ENTRY_SOURCE_REVIEW_ONLY",
    complete_source_count:sourceRows.length,complete_source_identities:sourceRows,
    checks:checks.length,complete_checks:checks,complete_inverse_summaries:inverses,
    complete_actual_source_manifest_population:469,
    original402:{status:"PENDING_ACTUAL_REPORT_NOT_SUPPLIED",original_inputs:285,parent_package_inputs:117,separate_contract_is_403rd:true,activated402_claimed:false},
    Generator_source:{source_run_id:q.qualification.source_run_id,source_job_id:q.qualification.source_job_id,source_head:q.qualification.source_publication,storage_publication:q.qualification.publication,semantics_publication:q.semantic_evidence.publication,whole_report_count:11,whole_report_bytes:14349252,source_only:true},
    complete_native_obligations:{same_profile:"main3908",functions:3908,objects:64,original_runtime_children:130,streamed_linker_children:8,cold_products:132,Generator_preparation:9,original_Generator_compile:11,original_Generator_tools:71,original_groups:35,original_comparisons:16365,separate_F64_comparisons:1124,separate_F64_sessions:1175},
    author_corrected_source_drafts_preserved:{Generator_integer_decimal_boundary:true,archive_legal_hardlinks:true,original_F64_complete_proof_boundary:true},
    independent_read_resolution:{original_fixture_restorer:"actual inputs.bind object API confirmed by complete imported module; no production edit",complete_source_preflight_report:"explicit separate full artifact upload"},
    actual_CPython_controls_executed:false,native_executed:false,Torch_executed:false,archives_decoded:false,original_job_logs_read:false,refs_changed:false,
    unexecuted_current402_native_and_F64_qualification:"HOLD",
    source_scope:"Exact final12 production files, two complete schema repairs and pin cascades, original helper APIs,469 source bindings and18 disabled steps. No actual native/CPython/Reference execution inferred from source review."
  };
}
