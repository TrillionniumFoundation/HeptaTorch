function reviewGenerator64SmallReports(R, fixed, S, U, G) {
  "use strict";
  const {need,equal,keys}=S, begin=S.audit.check_count;
  const C=S.parse(R["contract.json"],"original source contract"),P=S.parse(R["original-plan.json"],"original complete64 plan"),
    native=S.parse(R["native-contract.json"],"original native contract"),M=S.parse(R["original-generator-manifest.json"],"original generator manifest");
  const NS="tools/current_runtime/main3908_generator_probe64_v1",SOURCE="tools/current_runtime/main3884_call_forwarders_source_v1";
  const parent="5d19332f36bbc7b6a8193c1098c64d0bc96ec287",head="f47a10a14a56d94739ee0e7d3570b08c2a1d01bf";
  const originalLimits={source_bytes:1048576,object_bytes:1048576,functions:256,blocks:2560,blocks_per_function:256,instructions:8192,parameters:16,results:3,objects:64,link_bytes:8388608,stack_path_bytes:8384512,stack_bytes:8388608,stack_reserve_bytes:4096};
  const nativeLimits={...originalLimits,link_bytes:33554432,image_bytes:16777216},packing={functions:65,blocks:1000,instructions:3600};
  const scope={qualification:"HOLD",native_qualified:false,compiler_executed:false,linker_executed:false,HIA_executed:false,Torch_executed:false,actual_object_bytes:null,actual_image:null,actual_ELF_relocations:null,actual_stack:null,original_generator131_qualified:false,original64_cold_objects_reused_or_modified:false,required_future_probe_protocol:"HIASTKR1",future_image16_probe_tool_qualification:"HOLD",HIACGS01_launcher_is_not_a_probe_ABI:true,original_probe_compile_required:true,original11_compile_ledger_preserved:true,original71_tool_probe_ledger_preserved:true,joint_compile_requires_separate_preparation_ledger:true,reordered_service_uses_original64_objects:true};
  const context={GITHUB_JOB:"source",GITHUB_REF:"refs/heads/hia/continuation-20261215",GITHUB_REPOSITORY:"TrillionniumFoundation/HeptaTorch",GITHUB_RUN_ATTEMPT:"1",GITHUB_RUN_ID:"50569940649",GITHUB_SHA:head,GITHUB_WORKFLOW_REF:"TrillionniumFoundation/HeptaTorch/.github/workflows/hia-main3908-generator-probe64-source-preflight.yml@refs/heads/hia/continuation-20261215"};
  const counter={Torch_import_attempts:0,child_process_attempts:0,network_connection_attempts:0};
  need(C.schema==="heptatorch.main3908.generator-probe64.source-contract.v1"&&C.namespace===NS&&C.repository===context.GITHUB_REPOSITORY&&C.fixed_parent_commit===parent,"exact source-owned contract");
  need(C.native_execution_enabled===false&&C.qualification==="HOLD"&&C.actual_source_preflight===null&&C.current_source_is_independent_qualification_variant===true&&C.original64_cold_manifest_unchanged===true&&C.canonical800_unchanged===true&&C.original131_unchanged===true,"contract untransferred qualification and source boundary");
  equal(C.original_builder_limits,originalLimits,"entire unchanged original builder limits");equal(C.original_native_limits,nativeLimits,"entire original native limits");equal(C.packing_limits,packing,"entire packing limits");
  equal(C.source_process_limits,{address_space_bytes:805306368,cpu_seconds:600,maximum_output_file_bytes:16777216},"complete source process limits");
  equal(C.limits,{single_report_bytes:16777216,total_report_bytes:67108864,part_bytes:900000,chunk_characters:16384,total_encoded_characters:4194304},"all original report limits");
  const literal=R["builder.py"].slice(R["builder.py"].indexOf("LIMITS = ")+9,R["builder.py"].indexOf("\nNAME ="));
  equal(JSON.parse(literal),originalLimits,"original builder full literal");
  equal(native.limits,nativeLimits,"parent native limit agreement");equal(native.source_partition_limits,originalLimits,"parent source limits agreement");equal(native.source_packing_limits,packing,"parent packing agreement");equal(native.source_parts,C.source_parts,"all five original part pins");
  equal(P.source,C.source,"entire parent source pin");need(P.units_planned===64&&P.complete_function_count===3908&&P.total_native_defined_functions===3936&&P.global_exports===3919,"original complete fixed plan population");
  equal(P.unchanged_original_builder_limits,originalLimits,"plan original builder caps");equal(P.unchanged_original_packing_limits,packing,"plan original packing caps");
  equal(P.source_call_prediction,{actual_ELF_relocation_rows_received:false,all_calls:43583,external_calls:32732,original_global_prediction_accepted:true,original_strict_threshold:32768},"original exact source call prediction");
  equal(C.original_call_sites,{all:43583,external:32732,strict_external_limit:32768},"contract original all and external calls");
  need(C.original_module_count===64&&C.original_total_native_definitions===3936,"original module/native definition counts");
  equal(C.required_future_runtime,{protocol:"HIASTKR1",maximum_objects:64,maximum_source_bytes:1048576,maximum_object_bytes:1048576,strict_external_call_limit:32768,qualified_image16_compiler:null,qualified_image16_stack_link_service:null,actual_joint_object:null,actual_probe_image:null,actual_ELF_stack:null,qualification:"HOLD",old8MiB_tool_substitution_allowed:false,original_HIACGS01_runtime_is_not_a_probe_service:true,known_prior_HIACGS01_image_evidence:{bytes:14401536,sha256:"29e86f95955720263a44ddb444487bf2b62c7447282fd3e038afd5860ec8f166",report:{blob_sha:"ecdbb75ac3579e22116f28d46b8b33eb8b5038ac",bytes:563079,sha256:"8b65e1792931de4c6d1a0bf3c35dd78a02f04df92fc07401d61539ece6f4215d"},is_same_workspace_probe_receipt:false}},"all future actual probe boundaries");
  equal(C.report_names,["syntax.json","syntax-failure.json","input-custody-before.json","restoration.json","original-source.json","composition.json","qualification-plan.json","controls.json","source-check.json","input-custody-after.json","result.json","failure.json","workflow-context.json"],"entire source report population");
  need(C.complete_index_included_in_encoded_cap===true&&C.complete_sources_are_in_composition_report===true,"whole metadata and original composition source inclusion");
  need(C.original_generator.original_compile_events===11&&C.original_generator.original_tool_probe_events===71&&C.original_generator.original_standalone_probe_compilation_retained===true&&C.original_generator.joint_compile_ledger==="SEPARATE_PREPARATION_NOT_ORIGINAL_TOOL_COUNTS"&&C.original_generator.reordered_service_uses_original64_objects===true,"original11/71 separate future preparation");
  need(Object.keys(C.repository_inputs).length===77&&Object.keys(C.package_inputs).length===5&&C.input_count===82&&C.input_bytes===29227625,"entire82 input population");
  let total=0;const expectedInputs=Object.create(null);
  for(const [kind,map] of [["package",C.package_inputs],["parent",C.repository_inputs]])for(const [path,p] of Object.entries(map)){S.relative(path,"fixed input");need(/^[a-f0-9]{40}$/.test(p.blob_sha),"fixed whole Git identity "+path);S.identity({bytes:p.bytes,sha256:p.sha256},"fixed input "+path);total+=p.bytes;expectedInputs[kind+":"+path]=p;}
  equal(total,C.input_bytes,"entire82 input byte sum");
  for(const file of ["common.py","compose.py","preflight.py","export.py"]){const p=C.package_inputs[NS+"/"+file];equal(U.identity(R[file]),{bytes:p.bytes,sha256:p.sha256},"complete executed Python "+file);equal(G(R[file],U),p.blob_sha,"executed Python whole Git "+file);}
  for(const [name,path] of [["builder.py",C.builder_path],["native-contract.json",C.native_contract_path],["original-plan.json",C.plan_path],["original-generator-manifest.json",C.original_generator.manifest.path],["original-restore-helper.py",C.original_generator.restore_helper]]){const p=C.repository_inputs[path];equal(U.identity(R[name]),{bytes:p.bytes,sha256:p.sha256},"complete parent source "+name);equal(G(R[name],U),p.blob_sha,"whole parent Git "+name);}
  equal(S.parse(P.manifest_raw,"original physical source manifest"),P.manifest,"whole source manifest values");equal(U.identity(P.manifest_raw),P.manifest_identity,"whole source manifest bytes");
  const manifestPin=C.repository_inputs[SOURCE+"/manifest.json"];equal(U.identity(P.manifest_raw),{bytes:manifestPin.bytes,sha256:manifestPin.sha256},"physical manifest input pin");equal(G(P.manifest_raw,U),manifestPin.blob_sha,"whole physical manifest Git");
  const snippets=[
    ["common.py",'FIELDS = ("st_dev", "st_ino", "st_mode", "st_size",\n          "st_mtime_ns", "st_ctime_ns", "st_nlink")'],
    ["common.py",'need(stat.S_ISREG(before.st_mode) and before.st_nlink == 1,'],
    ["common.py",'need(all(value == states[0] for value in states) and len(raw) == before.st_size,'],
    ["common.py",'with path.open("xb") as stream:'],
    ["common.py",'if event.startswith(("subprocess.", "os.exec", "os.spawn"))'],
    ["common.py",'if event == "import" and str(arguments[0]).split(".")[0] == "torch":'],
    ["common.py",'if event in ("socket.connect", "socket.connect_ex"):'],
    ["preflight.py",'sys.addaudithook(C.audit)'],
    ["preflight.py",'C.need(sys.implementation.name == "cpython" and sys.version_info[:2] == (3, 12)\n           and __debug__ and sys.flags.isolated and sys.flags.no_site\n           and sys.flags.dont_write_bytecode and not sys.flags.optimize,'],
    ["preflight.py",'resource.setrlimit(resource.RLIMIT_AS, (limits["address_space_bytes"],) * 2)'],
    ["preflight.py",'resource.setrlimit(resource.RLIMIT_CPU, (limits["cpu_seconds"],) * 2)'],
    ["preflight.py",'resource.setrlimit(resource.RLIMIT_FSIZE, (limits["maximum_output_file_bytes"],) * 2)'],
    ["preflight.py",'actual_aggregate, units, summary = builder.check_sources(manifest, source_root, bind)'],
    ["preflight.py",'helper.restore(repository, destination, fixture["directory"],'],
    ["preflight.py",'C.need(decoder.eof and decoder.unused_data == b""'],
    ["preflight.py",'rows == before_record["complete_inputs"]'],
    ["preflight.py",'and contract_state == before_record["contract_physical"]'],
    ["preflight.py",'C.need(composer.check_inverse(joint, reports["composition.json"], C),'],
    ["preflight.py",'"complete_traceback": traceback.format_exc()'],
    ["export.py",'total_encoded + len(encode(record)) <= limits["total_encoded_characters"]'],
    ["export.py",'identity(raw) == row["identity"] and state == row["physical"]'],
    ["original-restore-helper.py","member.isfile() and name not in seen and name in pins"],
    ["original-restore-helper.py","require(seen == set(pins) and seen_directories == set(directory_modes),"]
  ];
  const sourceClauses=[];for(const [name,text] of snippets){const at=R[name].indexOf(text);need(at>=0,"exact original guard source "+name+"/"+text.slice(0,65));sourceClauses.push({source:name,start:at,end:at+text.length,complete_text:text});}
  const workflow=R["workflow.yml"],names=[...workflow.matchAll(/^      - name: "([^"]+)"$/gm)].map(m=>m[1]);
  need(names.length===7,"exact7 workflow source steps");
  for(const text of ["contents: read",'timeout-minutes: 20','ref: "${{ github.sha }}"','ref: "'+parent+'"','path: ".generator-probe64-parent"','if: always()'])need(workflow.includes(text),"exact workflow boundary "+text);
  need((workflow.match(/if: always\(\)/g)||[]).length===2,"both complete export/archive always steps");
  for(const phase of ["before","compose","after"]){const line=workflow.split("\n").filter(l=>l.includes('--phase '+phase+" "));need(line.length===1&&line[0].includes("/usr/bin/python3 -I -S -B")&&line[0].includes(U.identity(R["contract.json"]).sha256),"separate exact isolated phase "+phase);}
  for(const p of Object.values(C.package_inputs).filter(x=>Object.values(C.package_inputs).includes(x)))S.digest(p.sha256,"package SHA");
  const sourceResult=S.stage("whole source provenance and original fixed limits",begin,{input_count:82,input_bytes:total,complete_guard_clauses:sourceClauses,workflow_steps:names,original_builder_limits:originalLimits,original_native_limits:nativeLimits,packing_limits:packing,source_process_limits:C.source_process_limits,source_scope:scope});
  let mark=S.audit.check_count;
  const run=S.parse(R["official:run"],"official run"),jobs=S.parse(R["official:jobs"],"official jobs"),arts=S.parse(R["official:artifacts"],"official artifacts");
  need(run.id===50569940649&&run.run_attempt===1&&run.head_sha===head&&run.workflow_id===460951084&&run.path===".github/workflows/hia-main3908-generator-probe64-source-preflight.yml"&&run.status==="completed"&&run.conclusion==="success","complete official original run tuple");
  need(run.head_branch==="hia/continuation-20261215"&&run.repository.full_name===context.GITHUB_REPOSITORY,"official repository and branch");
  need(jobs.total_count===1&&jobs.jobs.length===1,"one actual source job");
  const job=jobs.jobs[0];need(job.id===156039285540&&job.run_id===run.id&&job.run_attempt===1&&job.head_sha===head&&job.name==="source"&&job.status==="completed"&&job.conclusion==="success","exact actual source job");
  equal(job.steps.map(s=>s.number),[1,2,3,4,5,6,7,8,15,16,17],"entire original noncontiguous step population");
  equal(job.steps.slice(1,8).map(s=>s.name),names,"all original workflow step names");
  for(const step of job.steps)need(step.status==="completed"&&step.conclusion==="success"&&typeof step.started_at==="string"&&typeof step.completed_at==="string"&&Date.parse(step.started_at)<=Date.parse(step.completed_at),"actual complete successful step "+step.number);
  need(arts.total_count===1&&arts.artifacts.length===1,"complete original artifact metadata population");
  const a=arts.artifacts[0];need(a.id===17347290110&&a.name==="hia-main3908-generator-probe64-source-50569940649-1"&&a.size_in_bytes===1027530&&a.expired===false&&a.digest==="sha256:1e86fe3305154fbcf3452acd70713b01dc8765b54ce600cddde07bf4ad859781"&&a.workflow_run.id===run.id&&a.workflow_run.head_sha===head,"original whole artifact metadata only");
  S.stage("official run and every original job step",mark,{run:run.id,job:job.id,head,attempt:1,workflow:run.workflow_id,complete_steps:job.steps,complete_artifact:a,artifact_bytes_read_here:false});
  mark=S.audit.check_count;
  const syntax=S.parse(R["report:syntax.json"],"syntax.json"),before=S.parse(R["report:input-custody-before.json"],"input-custody-before.json"),after=S.parse(R["report:input-custody-after.json"],"input-custody-after.json");
  keys(syntax,["schema","status","complete_files","native_executed","Python","qualification"],"complete actual syntax report");
  need(syntax.schema==="heptatorch.main3908.generator-probe64.syntax.v1"&&syntax.status==="PASS_COMPLETE_CPYTHON_SYNTAX_ONLY"&&syntax.native_executed===false&&syntax.qualification==="HOLD"&&/^3\.12\.[0-9]+ /.test(syntax.Python),"actual original CPython syntax receipt");
  equal(Object.keys(syntax.complete_files).sort(),C.Python_files.slice().sort(),"all4 full Python syntax inputs");
  for(const name of C.Python_files)equal(syntax.complete_files[name],{bytes:C.package_inputs[name].bytes,sha256:C.package_inputs[name].sha256},"actual compiled source whole identity "+name);
  keys(before,["compiled_all_declared_Python_sources","complete_inputs","contract","contract_physical","fixed_parent_commit","official_context","phase","schema","scope"],"whole before custody");
  keys(after,["all_inputs_unchanged","complete_inputs","contract","contract_physical","official_context","phase","schema","scope"],"whole after custody");
  for(const [name,r] of [["before",before],["after",after]]){need(r.schema==="heptatorch.main3908.generator-probe64.input-custody.v1"&&r.phase===name,"complete actual custody phase "+name);equal(r.official_context,context,"actual whole environment "+name);equal(r.scope,scope,"whole scope "+name);equal(r.contract,U.identity(R["contract.json"]),"actual whole contract "+name);S.physical(r.contract_physical,r.contract.bytes,"actual physical contract "+name);equal(Object.keys(r.complete_inputs).sort(),Object.keys(expectedInputs).sort(),"all82 exact paths "+name);}
  need(before.fixed_parent_commit===parent&&before.compiled_all_declared_Python_sources===true&&after.all_inputs_unchanged===true,"complete before/after assertions");
  const custody=[];for(const [name,p] of Object.entries(expectedInputs).sort(([a],[b])=>a<b?-1:a>b?1:0)){
    const b=before.complete_inputs[name],a=after.complete_inputs[name];keys(b,["identity","physical","blob_sha"],"complete custody input "+name);equal(b.identity,{bytes:p.bytes,sha256:p.sha256},"original whole input "+name);equal(b.blob_sha,p.blob_sha,"original whole Git input "+name);S.physical(b.physical,p.bytes,"input physical "+name);equal(a,b,"all seven exact before/after fields and bytes "+name);custody.push({path:name,...b});
  }
  equal(after.contract_physical,before.contract_physical,"all contract physical fields unchanged");equal(after.complete_inputs,before.complete_inputs,"entire82 custody equality");
  S.stage("actual CPython syntax and82 whole before-after inputs",mark,{Python:syntax.Python,complete_custody:custody,contract:before.contract,contract_physical:before.contract_physical,full_flags_basis:"Fixed original guard and exact successful phases; no separately captured executable binary identity.",no_native_or_Torch:true});
  mark=S.audit.check_count;
  const restoration=S.parse(R["report:restoration.json"],"restoration.json");
  keys(restoration,["archive","archived_Python_or_HIA_executed","complete_original63_files","complete_probe_inverse","complete_restore_read_custody","expanded_TAR","frozen_probe","manifest","only_four_probe_name_edits","original_probe","schema","whole_original_manifest"],"entire restoration report");
  need(restoration.schema==="heptatorch.main3908.generator-probe64.original-restore.v1"&&restoration.archived_Python_or_HIA_executed===false,"restoration source-only schema");
  equal(restoration.archive,C.original_generator.archive,"original whole XZ pin");equal(restoration.manifest,C.original_generator.manifest,"original whole manifest pin");equal(restoration.whole_original_manifest,R["original-generator-manifest.json"],"whole original generator manifest text");
  need(M.schema===C.original_generator.manifest_schema&&M.file_count===62&&Object.keys(M.files).length===62&&M.payload_bytes===709160,"exact original62 manifest population");equal(Object.values(M.files).reduce((n,p)=>n+p.bytes,0),709160,"all62 original payload bytes");
  S.identity(restoration.expanded_TAR,"reported complete expanded TAR identity");need(restoration.expanded_TAR.bytes<=4194304,"original bounded TAR");
  const allFiles={...M.files,"package-manifest.json":{...U.identity(R["original-generator-manifest.json"]),mode:420}},files=restoration.complete_original63_files;
  need(Array.isArray(files)&&files.length===63,"all63 original source files");equal(files.map(f=>f.path),Object.keys(allFiles).sort(),"entire sorted restored source population");
  const observations=restoration.complete_restore_read_custody;need(Object.keys(observations).length===65,"all65 original complete restoration observations");
  const tmp=Object.keys(observations).filter(k=>k.endsWith("/original/README.md"));need(tmp.length===1,"one canonical restoration destination");
  const restorePrefix=tmp[0].slice(0,-"README.md".length);need(/^\/home\/runner\/work\/_temp\/generator-probe64-restore-[A-Za-z0-9_-]+\/original\/$/.test(restorePrefix),"actual source restoration directory");
  const observationKeys=[];for(const f of files){S.relative(f.path,"original source file");const pin=allFiles[f.path];keys(f,["identity","mode","path","physical"],"full original restored row "+f.path);equal(f.identity,{bytes:pin.bytes,sha256:pin.sha256},"entire original restored source "+f.path);equal(f.mode,pin.mode,"original mode "+f.path);S.physical(f.physical,pin.bytes,"original restored physical "+f.path);need((BigInt(f.physical.st_mode)&0o7777n)===BigInt(pin.mode),"full restored permission bits "+f.path);equal(observations[restorePrefix+f.path],{identity:f.identity,physical:f.physical},"original full-read observation "+f.path);observationKeys.push(restorePrefix+f.path);}
  const parentPrefix="/home/runner/work/HeptaTorch/HeptaTorch/.generator-probe64-parent/";
  for(const pin of [C.original_generator.archive,C.original_generator.manifest]){const key=parentPrefix+pin.path;equal(observations[key],{identity:before.complete_inputs["parent:"+pin.path].identity,physical:before.complete_inputs["parent:"+pin.path].physical},"whole restoration original input "+pin.path);observationKeys.push(key);}
  equal(Object.keys(observations).sort(),observationKeys.sort(),"no omitted or extra restoration read");
  equal(restoration.original_probe,C.original_generator.probe,"whole original probe");equal(restoration.frozen_probe,{bytes:C.original_generator.frozen_probe.bytes,sha256:C.original_generator.frozen_probe.sha256},"whole frozen probe");
  equal(allFiles["probe.hia"],allFiles["parent-source04/probe.hia"],"both original probe lineage copies");equal(allFiles["frozen/probe.hia"],allFiles["parent-source04/frozen/probe.hia"],"both original frozen probe lineage copies");
  S.stage("complete original63 restored-source metadata and65 observations",mark,{archive:restoration.archive,expanded_TAR:restoration.expanded_TAR,manifest:restoration.manifest,complete_original_files:files,complete_observation_identity:U.identity(S.canonical(observations)+"\n"),archive_bytes_reread_here:false,archived_programs_executed_here:false});
  mark=S.audit.check_count;
  const controls=S.parse(R["report:controls.json"],"controls.json");
  const expectedControls=[
    {name:"complete_original21_import_ABI",status:"PASS"},
    {name:"ABI_string_token_not_bytes",status:"EXPECTED_REJECTION",exception_type:"ValueError",message:"main3908 generator probe64 source: original parser ABI token is bytes"},
    {name:"ABI_non_ASCII_bytes",status:"EXPECTED_REJECTION",exception_type:"UnicodeDecodeError",message:"'ascii' codec can't decode byte 0xff in position 0: ordinal not in range(128)"},
    {name:"mismatched_local_step_ABI",status:"EXPECTED_REJECTION",exception_type:"ValueError",message:"main3908 generator probe64 source: exact ABI of locally defined imported function step"},
    {name:"duplicate_original_external",status:"EXPECTED_REJECTION",exception_type:"ValueError",message:"duplicate function: step"},
    {name:"original65_object_shape_not_allowed",status:"EXPECTED_REJECTION",exception_type:"ValueError",message:"main3908 generator probe64 source: exact64 qualification compilation units"},
    {name:"changed_complete_joint_bytes",status:"EXPECTED_REJECTION",exception_type:"ValueError",message:"main3908 generator probe64 source: whole joint source before reverse"}
  ];
  equal(controls,{schema:"heptatorch.main3908.generator-probe64.source-controls.v1",status:"PASS_TARGETED_ORIGINAL_SOURCE_CONTROLS",complete_controls:expectedControls,native_executed:false},"all7 actual original controls with exact errors");
  const controlsStart=R["preflight.py"].indexOf("def controls("),controlsEnd=R["preflight.py"].indexOf("\ndef compose(",controlsStart);
  need(controlsStart>=0&&controlsEnd>controlsStart,"complete original controls function source");
  S.stage("all7 actually executed source controls",mark,{positive_controls:1,rejections:6,complete_controls:controls.complete_controls,original_control_function_identity:U.identity(R["preflight.py"].slice(controlsStart,controlsEnd)),host_rerun_of_CPython_controls:false});
  return {C,P,M,native,scope,context,counter,sourceResult,syntax,before,after,restoration,controls,workflow_steps:names,official:{run:run.id,job:job.id,head,attempt:1,workflow:run.workflow_id}};
}
