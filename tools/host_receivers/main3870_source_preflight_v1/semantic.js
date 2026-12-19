function reviewMain3870ActualSourceReports(T, O, E, U, UTF8, parseJSON, transportUtils) {
  "use strict";
  let checks=0;const audit=[];
  function need(ok,msg){checks++;if(!ok)throw Error("main3870 actual source report review: "+msg);}
  function canon(x){if(x===null||typeof x!=="object")return JSON.stringify(x);if(Array.isArray(x))return "["+x.map(canon).join(",")+"]";return "{"+Object.keys(x).sort().map(k=>JSON.stringify(k)+":"+canon(x[k])).join(",")+"}";}
  function same(a,b,msg){need(a!==undefined&&b!==undefined&&canon(a)===canon(b),msg);}
  function keys(v,names,msg){need(v&&typeof v==="object"&&!Array.isArray(v),"object "+msg);same(Object.keys(v).sort(),names.slice().sort(),"complete keys "+msg);}
  function entry(path){need(T.decoded_files[path]!==undefined,"whole report available "+path);return T.decoded_files[path];}
  function value(path){return entry(path).value;}
  function context(v,label){same(v,O.official_context,"complete original seven-field official context "+label);}
  function absolute(path,label){need(typeof path==="string"&&path.startsWith("/")&&!path.includes("\\")&&!path.includes("\0")&&!path.includes("//")&&!path.split("/").some(x=>x==="."||x===".."),"canonical absolute "+label);return path;}
  const m=E.manifest,p=E.plan,c=E.component,NS=m.source_namespace;
  need(T.status==="PASS_COMPLETE_ORIGINAL_SOURCE_REPORT_TRANSPORT"&&O.status==="PASS_FIXED_TERMINAL_OFFICIAL_METADATA_BINDING","strict complete transport and immutable official metadata first");
  const wc=value("workflow-context.json");
  need(wc.schema==="heptatorch.main3870.source-preflight.workflow-context.v1"&&wc.native_executed===false&&wc.qualification==="HOLD","original workflow context scope");
  context(wc.official_context,"workflow context");same(wc.source_publication,m.source_publication,"original nullable source publication preserved");
  need(wc.result_exists===T.complete_export.result_exists,"workflow context and whole export result existence");
  if(T.artifact_record){
    const a=T.artifact_record;keys(a,["status","RECEIVED_ARTIFACT_ID","RECEIVED_ARTIFACT_DIGEST","RECEIVED_ARTIFACT_URL"],"original artifact log");
    need(O.artifact!==null&&a.RECEIVED_ARTIFACT_ID===String(O.artifact.id)&&a.RECEIVED_ARTIFACT_DIGEST===O.artifact.digest.replace(/^sha256:/,"")&&a.RECEIVED_ARTIFACT_URL==="https://github.com/"+E.fixed.repository+"/actions/runs/"+E.fixed.run+"/artifacts/"+O.artifact.id,"artifact metadata and complete original log identity agree");
  }else need(O.run_conclusion!=="success","successful workflow requires complete artifact identity line");
  if(!T.complete_export.result_exists){
    need(O.run_conclusion!=="success","official success cannot omit actual result");
    return {schema:"heptatorch.main3870.actual-source-report-review.v1",status:"COMPLETE_ACTUAL_SOURCE_FAILURE_PRESERVED",checks,official_conclusion:O.run_conclusion,missing:T.complete_export.missing,complete_reports:T.complete_files,original_failure:T.decoded_files["prepared/failure.json"]?.value||null,actual_complete_source_preflight_pass:false,actual_native_executed:false,Torch_executed:false,qualification:"HOLD"};
  }
  need(O.source_checks_completed===true&&O.complete_export_step_succeeded===true,"all four source stages and whole export actually completed");
  same(T.complete_export.missing,["prepared/failure.json"],"exact successful source report population");
  same(Object.keys(T.decoded_files),transportUtils.REPORT_NAMES.filter(n=>n!=="prepared/failure.json"),"all thirteen complete source-success reports");
  const b=value("input-custody-before.json"),a=value("input-custody-after.json");
  for(const [phase,r]of[["before",b],["after",a]]){
    need(r.schema==="heptatorch.main3870.source-preflight.input-custody.v1"&&r.phase===phase&&r.actual_native_execution===false,"complete original "+phase+" input custody");
    context(r.official_context,phase);same(r.manifest,{bytes:E.complete_dependency_identities["input-pins"].bytes,sha256:E.complete_dependency_identities["input-pins"].sha256},"full107 contract identity");
    same(Object.keys(r.complete_inputs).sort(),Object.keys(m.inputs).sort(),"exact107 "+phase+" source inputs");
    for(const [path,wanted]of Object.entries(m.inputs)){const actual=r.complete_inputs[path];keys(actual,["identity","physical"],phase+" "+path);same(actual.identity,wanted,"whole fixed input "+path);transportUtils.physical(actual.physical,wanted.bytes,path);}
  }
  same(b.complete_inputs,a.complete_inputs,"all107 complete identities and seven physical fields unchanged");
  need(b.Python_sources_compiled===12&&a.all_inputs_unchanged===true,"all twelve original Python sources compiled and custody unchanged");
  const prep=value("prepared/report.json"),admit=value("prepared/source/source-admission.json"),composition=value("prepared/source/composition.json"),part=value("prepared/partition/partition.json"),build=value("prepared/independent-check-only/build.json"),result=value("result.json");
  need(prep.schema==="heptatorch.main3870-wide-adam.complete-CPython-source-preparation.v1"&&prep.status==="PASS_WIDE_ADAM3870_CPYTHON_SOURCE_AND63_CHECK_ONLY"&&prep.functions===3870&&prep.units_planned===63,"complete actual CPython preparation");
  same(prep.parent,c.parent,"original parent whole identity");same(prep.source,m.source,"complete current source identity");same(prep.Owner_source,m.Owner_source,"complete current Owner identity");same(prep.RNG_source,m.RNG_source,"complete original RNG identity");
  for(const [field,path]of [["source_report","prepared/source/source-admission.json"],["partition_report","prepared/partition/partition.json"],["independent_build_report","prepared/independent-check-only/build.json"]])same(prep[field],entry(path).identity,"full preserved original "+field);
  same(prep.complete_original_partition_report,part,"whole original partition report embedded without changes");same(prep.complete_original_build_report,build,"whole original builder report embedded without changes");
  same(prep.complete_package_inputs,E.package_pins,"all102 actual whole source package files");
  for(const key of ["compiler_executed","linker_executed","HIA_VM_executed","native_executed","Torch_executed","original_Adam16_or_other_case_objects_changed","actual_object_sizes_or_stack_checked","original_global_prediction_accepted"])need(prep[key]===false,"original source-only preparation flag "+key);
  need(prep.complete_all63_source_bytes_read_back===true&&prep.source_external_call_prediction===39504&&prep.native_image===null&&prep.qualification==="HOLD","exact source-only success boundary");
  need(admit.schema==="heptatorch.current-c55d-wide-adam.actual-Python-source-admission.v1"&&admit.status==="PASS_COMPLETE_3870_WIDE_ADAM_CPYTHON_SOURCE_ONLY"&&admit.functions===3870&&admit.parent_functions===3777&&admit.unchanged_parent_functions===3757,"complete actual source admission population");
  same(admit.parent,c.parent,"actual original parent pin");same(admit.source,m.source,"actual3870 source pin");
  same(admit.changed_parent_functions,E.changed_parent_functions,"twenty complete changed parent functions in source order");
  same(admit.added_functions,c.added_functions,"all93 exact added functions");
  same(admit.source_inputs,E.package_pins,"every complete actual source package input");
  same(admit.complete_support,{owners:m.Owner_source,rng03:m.RNG_source,Owner_imports:21},"complete original support sources and21 imports");
  same(admit.original_native_limits,c.original_native_limits,"all original native hard limits");same(admit.original_packing_limits,c.original_packing_limits,"all original packing limits");
  same(admit.previous_four_platform_math_differences_preserved,c.prior_four_platform_math_differences_identity,"original four platform differences retained");
  for(const key of ["complete_parent_inverse","all_original_ABIs_preserved","original_Python_checkers_executed","complete_source_inputs_unchanged","all_original_case_objects_unchanged","original_Adam16_gate_unchanged"])need(admit[key]===true,"actual original source assertion "+key);
  for(const key of ["compiler_executed","linker_executed","HIA_executed","native_executed","Torch_executed","partition_64_objects_verified","previous_numerical_qualification_transferred"])need(admit[key]===false,"unaltered source-only admission flag "+key);
  need(admit.native_image===null&&admit.qualification==="HOLD","no native identity or historical numerical qualification");
  need(Array.isArray(admit.complete_original_source_and_SSA_checks)&&admit.complete_original_source_and_SSA_checks.length===3898&&Array.isArray(admit.complete_scoped_calls)&&admit.complete_scoped_calls.length===3898,"all3898 complete typed and call rows");
  const scopes={aggregate:0,rng03:0,owners:0};let calls=0,highest=-1;
  for(let i=0;i<E.expected_scoped_rows.length;i++){
    const expected=E.expected_scoped_rows[i],row=admit.complete_original_source_and_SSA_checks[i],called=admit.complete_scoped_calls[i];
    keys(row,["scope","function","whole_body","highest_ssa_slot","original_structural_checker"],"complete original structural/SSA row");
    need(row.scope===expected.scope&&row.function===expected.function&&row.original_structural_checker===true&&Number.isSafeInteger(row.highest_ssa_slot)&&row.highest_ssa_slot>=-1&&row.highest_ssa_slot<=2047,"original whole structural/SSA check "+i);
    same(row.whole_body,expected.whole_body,"full actual body identity "+row.scope+"::"+row.function);
    same(called,expected,"all complete direct-call counts/providers/body identities "+row.scope+"::"+row.function);
    scopes[row.scope]++;calls+=called.calls;highest=Math.max(highest,row.highest_ssa_slot);
  }
  same(scopes,{aggregate:3870,rng03:18,owners:10},"complete scoped population");need(calls===43366,"all43366 actual typed call instructions");
  same(composition.source,m.source,"actual composition whole final pin");
  same(composition.stages,admit.complete_stage_inverses,"all actual composition stage objects preserved");
  need(composition.stages.length===6,"exact six complete source stages");
  let previous=c.parent;
  for(let i=0;i<6;i++){
    const actual=composition.stages[i],stage=c.stages[i],replace=stage.edits.filter(x=>x.kind==="replace"),added=stage.edits.filter(x=>x.kind==="add");
    keys(actual,["name","before","after","coordinates","suffix","global_inverse","coordinate_inverse"],"complete stage transaction");
    need(actual.name===stage.name&&actual.global_inverse===true&&actual.coordinate_inverse===true,"actual stage name and both complete inverses");
    same(actual.before,previous,"complete stage chain prior identity");same(actual.suffix,U.identity(added.map(x=>x.after).join("")),"entire exact added stage suffix");
    need(actual.coordinates.length===replace.length,"all complete replacement coordinates");
    let offset=0,delta=0;const seen=new Set();
    for(const row of actual.coordinates){const edit=replace.find(e=>e.name===row.name);need(edit&&!seen.has(row.name),"one complete original replacement coordinate");seen.add(row.name);
      keys(row,["name","before_offset","after_offset","before_bytes","after_bytes"],"whole replacement coordinate");
      const old=U.identity(edit.before),fresh=U.identity(edit.after);
      need(Number.isSafeInteger(row.before_offset)&&row.before_offset>=offset&&row.before_offset+row.before_bytes<=actual.before.bytes&&row.before_bytes===old.bytes&&row.after_bytes===fresh.bytes&&row.after_offset===row.before_offset+delta,"exact complete coordinate sizes and disjoint ordered ranges");
      offset=row.before_offset+row.before_bytes;delta+=row.after_bytes-row.before_bytes;
    }
    need(actual.after.bytes===actual.before.bytes+delta+actual.suffix.bytes&&/^[0-9a-f]{64}$/.test(actual.after.sha256),"entire stage size and actual SHA");previous=actual.after;
  }
  same(previous,m.source,"last whole stage equals exact3870 source");
  for(const [name,r]of[["partition",part],["build",build]]){
    need(r.status==="SOURCE_CHECKED_NATIVE_NOT_RUN"&&r.source_sha256===m.source.sha256&&r.functions===3870&&r.blocks===42163&&r.instructions===177871&&r.units_planned===63&&r.complete_core_bodies_matched===3870&&r.global_exports===3881,"all original source checker counters "+name);
    same(r.module_dependencies,E.module_dependencies,"all63 complete module dependencies "+name);
    need(r.manifest_sha256===entry("prepared/partition/manifest.json").identity.sha256,"full original manifest pin "+name);
  }
  need(part.schema==="heptatorch.complete-runtime-partition.v1"&&part.compiler_executed===false&&part.runtime_executed===false&&part.original_unit_pins_reproduced===false&&part.all_frozen_unit_identities_and_ABIs_reparsed===true,"complete actual source-only frozen partition");
  same(part.frozen_complete_plan,{bytes:E.complete_dependency_identities.plan.bytes,sha256:E.complete_dependency_identities.plan.sha256},"full exact frozen63 plan");
  need(part.complete_source_call_sites===43366&&part.predicted_external_source_call_sites===39504&&part.original_global_prediction_accepted===false&&part.streamed_linker_native_qualification==="HOLD"&&part.actual_ELF_relocation_rows_received===false,"original global refusal and independent native qualification boundary");
  need(build.schema==="heptatorch.complete-runtime-build.v1"&&build.profile===p.manifest.name&&build.compiler_sha256===E.builder_tool_pins.COMPILER&&build.linker_sha256===E.builder_tool_pins.LINKER&&build.all_inputs_unchanged===true,"original complete builder and tool identities");
  same(build.limits,c.original_native_limits,"all original builder limits");same(build.processes,[],"no compiler/linker processes");same(build.units,[],"no actual native object reports");
  for(const key of ["objects_reused","historical_runtime_executed","result_executable_executed","torch_executed","runtime_qualified","full_pytorch_rewrite_complete"])need(build[key]===false,"original check-only flag "+key);
  for(const key of ["native_sha256","native_bytes","native_basename","link_exit","stack"])need(!Object.prototype.hasOwnProperty.call(build,key),"no unreceived native output "+key);
  need(entry("prepared/partition/manifest.json").raw===entry("prepared/independent-check-only/manifest.json").raw&&entry("prepared/partition/manifest.json").raw===p.manifest_raw,"both entire actual manifests equal exact frozen bytes");
  same(value("prepared/partition/manifest.json"),p.manifest,"every original manifest field");
  const inv=prep.partition_invocation,bi=prep.original_build_check_only;
  need(inv.same_process===true&&inv.sys_argv_restored===true&&bi.same_process===true&&bi.native_children===0,"actual in-process original APIs and restored argv; zero native children");
  same(inv.module,E.package_pins["partition.py"],"complete original partition API body");same(bi.module,E.package_pins["build_portable.py"],"complete original builder API body");
  need(Array.isArray(inv.argv)&&inv.argv.length===13&&Array.isArray(bi.argv),"full original actual argv");
  const suffix="/"+NS+"/partition.py";absolute(inv.argv[0],"partition entry");need(inv.argv[0].endsWith(suffix),"fixed actual partition entry path");
  const workspace=inv.argv[0].slice(0,-suffix.length);absolute(workspace,"producer workspace");absolute(inv.argv[12],"actual partition output");
  need(inv.argv[12].endsWith("/prepared/partition"),"exact actual fresh source output suffix");
  const prepared=inv.argv[12].slice(0,-"/partition".length),output=prepared.slice(0,-"/prepared".length);
  need(output.endsWith("/hia-main3870-wide-adam-source-preflight")&&workspace!==output&&!output.startsWith(workspace+"/")&&!workspace.startsWith(output+"/"),"fresh original fixed source output separate from workspace");
  same(inv.argv,[workspace+"/"+NS+"/partition.py","--runtime",prepared+"/source/aggregate.hepta","--rng",workspace+"/"+NS+"/units/rng03.hepta","--owners",workspace+"/"+NS+"/units/owners.hepta","--name",p.manifest.name,"--prefix",p.prefix,"--output",prepared+"/partition"],"all thirteen original partition argv tokens");
  same(bi.argv,["--manifest",prepared+"/partition/manifest.json","--source-root",prepared+"/partition","--check-only","--output",prepared+"/independent-check-only"],"all original independent check-only argv tokens");
  same(prep.whole_parent_inputs,E.parent_parts.map(r=>({ordinal:r.ordinal,path:workspace+"/"+r.path,identity:{bytes:r.bytes,sha256:r.sha256}})),"all five actual parent source files");
  const expectedPartitionInputs={
    [workspace+"/"+NS+"/partition.py"]:E.package_pins["partition.py"].sha256,
    [workspace+"/"+NS+"/build_portable.py"]:E.package_pins["build_portable.py"].sha256,
    [workspace+"/"+NS+"/complete-plan.json"]:E.package_pins["complete-plan.json"].sha256,
    [prepared+"/source/aggregate.hepta"]:m.source.sha256,
    [workspace+"/"+NS+"/units/rng03.hepta"]:m.RNG_source.sha256,
    [workspace+"/"+NS+"/units/owners.hepta"]:m.Owner_source.sha256
  };
  same(part.inputs,expectedPartitionInputs,"every exact actual partition input path and whole SHA");
  const expectedBuildInputs={
    [workspace+"/"+NS+"/build_portable.py"]:E.package_pins["build_portable.py"],
    [prepared+"/partition/manifest.json"]:entry("prepared/partition/manifest.json").identity,
    [prepared+"/partition/runtime.hepta"]:m.source
  };
  for(const row of p.unit_roster)expectedBuildInputs[prepared+"/partition/"+row.path]=row.source;
  same(build.inputs,expectedBuildInputs,"all66 complete original builder inputs");
  const reportParts=[];
  for(const path of ["prepared/report.json","prepared/source/source-admission.json"]){
    const original=entry(path),idx=value(path+".parts/index.json"),base=path.split("/").at(-1),bytes=UTF8.encode(original.raw);
    need(idx.schema==="heptatorch.lossless-ordered-utf8-source-report.v1"&&idx.whole_path===base&&idx.maximum_part_bytes===900000&&idx.complete_original_report_retained===true&&idx.all_part_payloads_read_back===true&&idx.whole_reconstruction_exact===true,"complete original lossless sidecar index "+path);
    same(idx.whole,original.identity,"whole sidecar source report pin");
    need(Array.isArray(idx.parts)&&idx.parts.length===Math.ceil(bytes.length/900000),"all actual source-report sidecar parts");
    let at=0;
    for(let i=0;i<idx.parts.length;i++){
      const row=idx.parts[i];keys(row,["ordinal","offset","path","bytes","sha256"],"full original source report part row");
      need(row.ordinal===i&&row.offset===at&&row.path===base+".parts/part-"+String(i).padStart(4,"0")+".json.txt"&&row.bytes===Math.min(900000,bytes.length-at),"exact contiguous original source sidecar range");
      const partBytes=bytes.subarray(at,at+row.bytes),text=UTF8.decode(partBytes);
      same(U.identity(text),{bytes:row.bytes,sha256:row.sha256},"complete sidecar rederived from received original report");
      at+=row.bytes;
    }
    need(at===bytes.length,"complete sidecar original whole extent");
    if(path==="prepared/source/source-admission.json")same(prep.source_report_parts,idx,"complete actual source sidecar index preserved in preparation");
    reportParts.push({path,whole:idx.whole,parts:idx.parts,complete_bytes_reconstructed_from_received_whole_report:true,sidecar_files_independently_downloaded:false});
  }
  need(result.schema==="heptatorch.main3870.python-source-preflight.result.v1"&&result.status==="PASS_COMPLETE_MAIN3870_PYTHON_SOURCE_PREFLIGHT_ONLY","complete original terminal source result");
  context(result.official_context,"terminal result");
  need(result.source_publication===E.fixed.head&&result.functions===3870&&result.complete_fixed_inputs===107&&result.all_inputs_unchanged===true&&result.actual_six_stage_composition_executed===true&&result.original_check_only_builder_executed===true,"exact actual source result");
  same(result.source,m.source,"actual terminal source identity");same(result.Owner_source,m.Owner_source,"actual terminal Owner identity");same(result.units,E.unit_rows,"all63 three-way whole unit identities");
  const reportNames=["prepared/report.json","prepared/source/composition.json","prepared/source/source-admission.json","prepared/partition/partition.json","prepared/partition/manifest.json","prepared/independent-check-only/build.json","prepared/independent-check-only/manifest.json"];
  same(result.complete_reports,Object.fromEntries(reportNames.map(path=>[path,entry(path).identity])),"all seven complete actual result input reports");
  for(const key of ["old_global_prediction_accepted","HIA_VM_executed","native_executed","Torch_executed","runtime_qualified"])need(result[key]===false,"terminal original source-only flag "+key);
  need(result.qualification==="HOLD","original actual runtime qualification remains HOLD");
  return {schema:"heptatorch.main3870.actual-source-report-review.v1",status:"PASS_COMPLETE_ACTUAL_MAIN3870_SOURCE_REPORTS_ONLY",checks,official_conclusion:O.run_conclusion,fixed:E.fixed,source:m.source,parent:c.parent,Owner_source:m.Owner_source,RNG_source:m.RNG_source,
    complete_original_report_identities:T.complete_files.map(r=>({path:r.path,identity:r.identity,physical:r.physical})),
    complete_input_custody:b.complete_inputs,complete_parent_source_inputs:prep.whole_parent_inputs,complete_six_stage_transactions:composition.stages,
    original_function_checks:{scopes,functions:3898,calls,maximum_reported_SSA:highest,complete_expected_scoped_rows:U.identity(JSON.stringify(E.expected_scoped_rows)),all_actual_body_pins_calls_and_callees_exact:true,highest_slots_checked_against_original2047_bound:true},
    complete_units:result.units,complete_module_dependencies:E.module_dependencies,complete_report_sidecar_reconstructions:reportParts,
    original_CPython_API_calls:{workspace,output,partition:inv,check_only:bi,partition_inputs:part.inputs,check_only_inputs:build.inputs},
    original_limits:{native:c.original_native_limits,packing:c.original_packing_limits,transport:m.limits},
    source_prediction:{all_calls:43366,external_calls:39504,old_strict_threshold:32768,old_global_prediction_accepted:false},
    actual_CPython_source_reports_received:true,actual_complete_source_preflight_pass:true,whole_runtime_source_and_unit_files_independently_received_by_this_reader:false,
    actual_ELF_rows_received:false,archive_ZIP_bytes_received:false,native_executed:false,Torch_executed:false,old_image_qualification_transferred:false,qualification:"HOLD"};
}