async function reviewStreamedLinkerActualSuccess(input,identity,parseJSON,readOriginal,helperFactory) {
  "use strict";
  const checks=[],cfg=JSON.parse(input.contract),fixture=JSON.parse(input.fixtures),files=new Map(input.roster.files.map(f=>[(f.path.includes("/original/")?f.path.split("/original/")[1]:f.path),f]));
  function need(ok,label){if(!ok)throw Error(label);checks.push(label);}
  function norm(v){if(Array.isArray(v))return v.map(norm);if(v&&typeof v==="object")return Object.fromEntries(Object.keys(v).sort().map(k=>[k,norm(v[k])]));return v;}
  function same(a,b,label){need(JSON.stringify(norm(a))===JSON.stringify(norm(b)),label);}
  const consumed=new Set();
  async function get(path){const f=files.get(path);need(!!f,"complete immutable report "+path);const raw=await readOriginal(f);same(identity(raw),{bytes:f.bytes,sha256:f.sha256},"complete raw report SHA "+path);consumed.add(path);return parseJSON(raw).value;}
  const source=await get("source/result.json"),cmp=await get("cold-comparison.json"),behavior=await get("behavior/result.json"),custody=await get("custody/result.json");
  same(source.producer_environment,{GITHUB_JOB:"native",GITHUB_REPOSITORY:"TrillionniumFoundation/HeptaTorch",GITHUB_RUN_ATTEMPT:"1",
    GITHUB_RUN_ID:"50455917374",GITHUB_SHA:"6fe9c58becbc23c47ffcf5c085bc89b1b7512f70"},"exact real producer environment");
  need(source.status==="PASS_COMPLETE_FIXED_SOURCE_ADMISSION"&&source.qualification==="SOURCE_ONLY"
    &&source.native_executed===false&&source.Torch_executed===false,"actual source receipt does not confer native behavior qualification");
  same(source.whole_candidate,cfg.candidate_source,"complete actual candidate source binding");
  same(source.complete_fixture_binding,fixture,"all eighteen source fixtures and eight expected cases unchanged");
  const expectedInputs={};
  for(const[p,pin]of Object.entries(cfg.baseline_inputs))expectedInputs["baseline/"+p]=pin;
  for(const[p,pin]of Object.entries(cfg.current_inputs))expectedInputs["current/"+p]=pin;
  expectedInputs["current-contract"]=identity(input.contract);expectedInputs["current-workflow"]=identity(input.workflow);
  expectedInputs["upstream-contract"]=cfg.upstream_contract;
  same(Object.keys(source.complete_fixed_inputs).sort(),Object.keys(expectedInputs).sort(),"all230 fixed producer inputs exact population");
  for(const[name,pin]of Object.entries(expectedInputs)){
    const row=source.complete_fixed_inputs[name];same(row.identity,pin,"complete admitted input "+name);
    need(row.physical.st_size===pin.bytes&&typeof row.path==="string","complete input original physical/path preserved "+name);
  }
  const composition=source.complete_candidate_composition;
  same(composition.changed_functions,["f0","f4"],"two selected original HIA body changes only");
  need(composition.functions===44&&composition.complete_unchanged_functions.length===42
    &&composition.whole_forward_and_global_and_coordinate_inverse===true,"all original HIA scope and inverse recorded");
  same(composition.candidate,cfg.candidate_source,"actual composition whole candidate");
  same(composition.parent,cfg.parent_source,"actual full original image16 parent");
  need(cmp.status==="PASS_EXACT_INDEPENDENT_STREAMED_LINKER_COLD_BUILDS"&&cmp.qualification==="BUILD_ONLY_PENDING_FINITE_NATIVE_GATE"
    &&cmp.candidate_application_executed===false&&cmp.Torch_executed===false
    &&cmp.candidate_native_children===8&&cmp.original_control_native_children===4,"build-only cold outcome and true child populations");
  const names=["compile-bootstrap","link-bootstrap","compile-entropy","link-entropy"],coldSummary={};
  for(const label of ["old","cold-a","cold-b"]){
    const rawFact=files.get(label+"/build.json"),report=await get(label+"/build.json"),bound=cmp.complete_builds[label];
    same(bound.complete_build_report,{bytes:rawFact.bytes,sha256:rawFact.sha256},"entire build report in cold comparison "+label);
    need(report.status===(label==="old"?"PASS_NATIVE_IMAGE16_LINKER_BUILD_ONLY":"PASS_UNPINNED_OBJECT_STREAMED_IMAGE16_BUILD")
      &&report.all_inputs_unchanged===true&&report.candidate_executed===false&&report.application_executed===false,
      "original full successful build status "+label);
    same([report.input_bytes,report.application_image_limit,report.workspace_bytes,report.stack_bytes],
      [33554432,16777216,33554432,8388608],"all original native build budgets "+label);
    same(report.processes.map(p=>p.name),names,"four original compiler/linker children "+label);
    need(bound.complete_four_children.length===4,"four complete comparison children "+label);
    for(let k=0;k<4;k++){
      const p=report.processes[k],q=bound.complete_four_children[k];
      same(q.complete_original_receipt,p,"entire actual child receipt retained "+label+"/"+p.name);
      need(p.started===true&&p.exit_code===0&&p.stdout_EOF===true&&p.stderr_EOF===true&&p.timed_out===false
        &&p.stderr_bytes===0&&p.stderr_sha256===identity("").sha256&&p.argv.length===1,"real successful child/EOF "+label+"/"+p.name);
      same(q.stdin,{bytes:p.stdin_bytes,sha256:p.stdin_sha256},"complete child stdin "+label+"/"+p.name);
      same(q.stdout,{bytes:p.stdout_bytes,sha256:p.stdout_sha256},"complete child stdout "+label+"/"+p.name);
      same(q.stderr,{bytes:0,sha256:identity("").sha256},"complete original child empty stderr "+label+"/"+p.name);
      same(bound.complete_products[p.name],q.stdout,"actual object/tool product equals full stdout "+label+"/"+p.name);
      if(p.name.startsWith("compile"))need(p.tool_sha256===cfg.compiler.sha256&&p.stdout_bytes<=1048576,"fixed actual compiler/object cap");
      if(p.name==="compile-entropy")same(q.stdin,label==="old"?cfg.parent_source:cfg.candidate_source,"whole actual linker HIA compile input");
    }
    const native={bytes:report.native_bytes,sha256:report.native_sha256};
    same(bound.native,native,"actual whole native product "+label);same(bound.complete_products["link-entropy"],native,"native equals final complete link stdout "+label);
    coldSummary[label]={native,complete_build_report:bound.complete_build_report,actual_children:4};
    if(label==="old")same(native,cfg.old_linker,"fixed old global32768 binary unchanged");else same(native,cmp.candidate_native,"same unqualified actual candidate native");
  }
  need(cmp.complete_equal_files.length===452&&new Set(cmp.complete_equal_files.map(f=>f.path)).size===452,"all452 complete cold comparison paths");
  for(const f of cmp.complete_equal_files)need(f.complete_bytes_equal===true&&f.identity.bytes>=0&&/^[0-9a-f]{64}$/.test(f.identity.sha256)
    &&f.separate_inodes.length===2&&f.separate_inodes[0]!==f.separate_inodes[1],"separate real cold files whole equality "+f.path);
  need(behavior.status==="PASS_FINITE_COMPILER_AUTHORED_OBJECT_STREAMED_NATIVE_GATE"
    &&behavior.actual_recorded_child_processes===53&&behavior.processes.length===53&&behavior.cases.length===8
    &&behavior.native_executed===true&&behavior.generated_application_executed===true&&behavior.Torch_executed===false
    &&behavior.actual_compiler_children===18&&behavior.actual_linker_children===24
    &&behavior.actual_generated_application_children===11&&behavior.actual_response_frames===22
    &&behavior.all_fixed_inputs_unchanged===true&&!behavior.error,"complete actual53-process finite native success");
  need(behavior.old_inclusive_global32768_observed===true&&behavior.new_cross_object32769_observed===true
    &&behavior.hand_authored_ELF_objects===false&&behavior.per_object32768_native_extreme_executed===false
    &&behavior.per_object_extreme_unreachable_with_original_compiler_limits===true
    &&behavior.original_global_capacity_profile_unchanged===true&&behavior.whole_main3727_application_executed===false
    &&behavior.full_pytorch_rewrite_complete===false,"finite original compiler inputs and honest unexecuted scope");
  const H=helperFactory(identity,need,same),corpus=H.sourceCorpus(),objectProofs={};
  same(Object.keys(corpus),Object.keys(fixture.source_identities_and_metrics),"full original source creation order");
  const fixedSourcePins={
    cases:cfg.current_inputs[cfg.namespace+"/cases.py"],contract:identity(input.contract),
    workflow:identity(input.workflow),fixtures:cfg.current_inputs[cfg.namespace+"/fixtures.json"],
    candidate:cfg.candidate_source,behavior:cfg.current_inputs[cfg.namespace+"/behavior.py"],
    run:cfg.current_inputs[cfg.namespace+"/run.py"],build:cfg.current_inputs[cfg.namespace+"/build.py"],
    stack_inspector:cfg.baseline_inputs["tools/stack_budget/inspect_stack.py"]
  };
  for(const[key,pin]of Object.entries(fixedSourcePins))same(identity(input[key]),pin,"whole fixed semantic source "+key);
  same(fixedSourcePins.contract,{bytes:43491,sha256:"f59fccc26709ddc851e931684cf359f863809a16887859c69ecbf394fc346138"},"corrected immutable6fe contract");
  same(fixedSourcePins.workflow,{bytes:12551,sha256:"fa6c8b1af94cfb92197aadde3526e6b7028237872e1f498972d5958a647650b6"},"corrected immutable6fe workflow");
  const objectNames=Object.keys(fixture.source_identities_and_metrics);
  same(Object.keys(behavior.objects).sort(),[...objectNames].sort(),"all18 actual native compiler object reports");
  need(objectNames.length===18,"exact18 original sources");
  let allRelocations=0;const objects=[];
  for(const name of objectNames){
    const p=await get("behavior/"+name+".object.json"),f=fixture.source_identities_and_metrics[name],b=behavior.objects[name],pin=files.get("behavior/"+name+".object.json");
    same(identity(await readOriginal(pin)),b.complete_report,"whole object diagnostic report bound by actual behavior "+name);
    H.checkObject(name,corpus[name],p);objectProofs[name]=p;
    same(p.source,f.source,"object exact original HIA source "+name);same(p.source_metrics,f.source_metrics,"complete source metric report "+name);
    same(p.object,b.object,"actual compiler object whole pin "+name);
    need(p.object_bytes_authored_or_modified_by_host===false&&p.relocation_count===b.relocation_count
      &&p.relocation_count===p.complete_external_relocations.length&&p.relocation_count===f.source_metrics.external_call_sites,
      "full reported actual ELF relocation census "+name);
    const rel=p.complete_external_relocations;
    need(rel.every(r=>r.type===4&&r.addend===-4&&r.width===4&&Number.isSafeInteger(r.offset)&&r.offset>=0
      &&Number.isSafeInteger(r.symbol)&&r.symbol>=0&&f.source_metrics.imports.includes(r.name)),
      "all compiler-reported external PLT32 records bind original imports "+name);
    const sorted=[...rel].sort((a,b)=>a.offset-b.offset);
    need(sorted.every((r,i)=>!i||r.offset>=sorted[i-1].offset+4),"all reported relocation fields disjoint "+name);
    const inspect=p.complete_original_stack_and_call_inspection;
    need(inspect.object_sha256===p.object.sha256&&inspect.source_sha256===p.source.sha256
      &&inspect.records.length===inspect.function_count&&inspect.function_count===f.source_metrics.functions,
      "full original stack/call inspector binds exact source and object "+name);
    const child=behavior.processes.find(p=>p.label==="compile-"+name);
    need(!!child,"one actual compiler child for "+name);
    same(child.stdin,p.source,"actual full compiler stdin "+name);same(child.stdout,p.object,"actual full compiler stdout "+name);
    same(child.tool,cfg.compiler,"fixed compiler identity for "+name);
    allRelocations+=rel.length;objects.push({name,source:p.source,object:p.object,actual_relocations:rel.length,complete_original_report:b.complete_report});
  }
  const expectedProcesses=Object.keys(corpus).map(name=>({
    label:"compile-"+name,tool:cfg.compiler,exit_code:0,stdin:identity(corpus[name]),
    stdout:behavior.objects[name].object,kind:"compiler"}));
  const completeCases=[];
  for(let ci=0;ci<fixture.complete_specifications.length;ci++){
    const spec=fixture.complete_specifications[ci],actual=behavior.cases[ci];
    same(actual.specification,spec,"every original exact finite specification "+ci);
    same(Object.keys(actual.linkers).sort(),["cold-a","cold-b","old"],"all three actual linker trials "+spec.name);
    need(actual.actual_objects===spec.objects.length&&actual.actual_objects<=64,
      "actual original object count "+spec.name);
    const relocationSum=spec.objects.reduce((n,name)=>n+objectProofs[name].relocation_count,0);
    need(relocationSum===actual.actual_relocations,"all actual object relocation rows sum "+spec.name);
    if(Object.hasOwn(spec,"relocation_count"))need(relocationSum===spec.relocation_count,
      "exact original relocation boundary "+spec.name);
    const requestBytes=32+4+spec.objects.reduce((n,name)=>n+8+objectProofs[name].object.bytes,0)+(spec.trailing_byte?1:0);
    need(requestBytes===actual.request.bytes&&requestBytes<=33554432,"complete request length and unchanged input32 bound "+spec.name);
    if(spec.candidate_accept){
      const recomputed=H.longest(spec.objects.map(name=>objectProofs[name].complete_original_stack_and_call_inspection));
      same(actual.complete_original_independent_stack_path,recomputed,"complete independently recomputed source/machine stack graph "+spec.name);
      need(recomputed.required_stack_bytes<=8388608&&recomputed.maximum_path_bytes<=8384512,
        "all original stack path and reserve limits "+spec.name);
    }else need(!Object.hasOwn(actual,"complete_original_independent_stack_path"),"original refused-case stack observation not invented "+spec.name);
    const completeOutcomes={};
    for(const label of ["old","cold-a","cold-b"]){
      const wanted=label==="old"?spec.old_accept:spec.candidate_accept,item=actual.linkers[label];
      const tool=label==="old"?cfg.old_linker:cmp.candidate_native;
      need(item.accepted===wanted,"actual acceptance equals immutable original expectation "+spec.name+"/"+label);
      same(item.receipt.tool,tool,"actual selected full native tool "+spec.name+"/"+label);
      same(item.receipt.stdin,actual.request,"same whole request used by each linker "+spec.name+"/"+label);
      same(item.receipt.stdout,item.actual_output,"whole linker stdout identity "+spec.name+"/"+label);
      need(item.actual_output.bytes<=16777216,"unchanged complete image16 limit "+spec.name+"/"+label);
      expectedProcesses.push({label:spec.name+"-"+label,tool,exit_code:wanted?0:2,stdin:actual.request,
        stdout:item.actual_output,kind:"linker",complete_embedded_receipt:item.receipt});
      if(wanted){
        need(item.actual_output.bytes>0&&item.public_response_frames===2,"two actual public response frames "+spec.name+"/"+label);
        const expected=H.wire(true,spec.executed_additions),request=H.wire(false);
        same(item.execution.stdin,identity(request),"independent entire ordinary request wire "+spec.name+"/"+label);
        same(item.execution.stdout,identity(expected),"independent all response bytes and modular arithmetic "+spec.name+"/"+label);
        expectedProcesses.push({label:spec.name+"-"+label+"-execute",tool:item.actual_output,exit_code:0,
          stdin:identity(request),stdout:identity(expected),kind:"application",complete_embedded_receipt:item.execution});
        completeOutcomes[label]={accepted:true,native:item.actual_output,complete_request:identity(request),
          complete_response:identity(expected),public_frames:2};
      }else{
        same(item.actual_output,identity(""),"complete refused output remains empty "+spec.name+"/"+label);
        same(Object.keys(item).sort(),["accepted","actual_output","receipt"],"no invented application after original refusal "+spec.name+"/"+label);
        completeOutcomes[label]={accepted:false,exit_code:2,stdout:item.actual_output};
      }
    }
    if(spec.candidate_accept){
      same(actual.linkers["cold-a"].actual_output,actual.linkers["cold-b"].actual_output,
        "both actual candidate complete ELF pins "+spec.name);
      const comparisons={candidate_cold_ELFs_whole_equal:true,
        internal_workspace_counters_directly_observed:false,two_phase_equal_count_gate_required_by_bound_source:true};
      if(spec.old_accept){comparisons.old_and_new_ELFs_whole_equal=true;
        same(actual.linkers.old.actual_output,actual.linkers["cold-a"].actual_output,
          "complete original and candidate ELF equality receipt "+spec.name);}
      same(actual.comparisons,comparisons,"entire actual equivalence scope "+spec.name);
    }else same(actual.comparisons,{},"no nonexistent negative-case ELF comparison "+spec.name);
    completeCases.push({name:spec.name,original_specification:spec,whole_request:actual.request,
      actual_objects:actual.actual_objects,actual_relocations:relocationSum,outcomes:completeOutcomes,
      comparisons:actual.comparisons,independent_stack:actual.complete_original_independent_stack_path||null});
  }
  need(expectedProcesses.length===53,"independent actual ordered53-child population");
  same(expectedProcesses.reduce((r,x)=>(r[x.kind]=(r[x.kind]||0)+1,r),{}),
    {compiler:18,linker:24,application:11},"independently counted18 plus24 plus11 children");
  const pids=new Set();
  for(let k=0;k<behavior.processes.length;k++){
    const p=behavior.processes[k],want=expectedProcesses[k],raw=await get("behavior/processes/"+p.label+"/receipt.json");
    same(raw,p,"full independently saved process receipt "+k);
    if(want.complete_embedded_receipt)same(p,want.complete_embedded_receipt,"full case-embedded process receipt "+k);
    need(p.ordinal===k+1&&p.label===want.label&&p.started===true&&p.stdin_EOF_sent===true
      &&p.stdout_EOF===true&&p.stderr_EOF===true&&p.timed_out===false&&p.output_truncated===false
      &&p.timeout_seconds===120&&!Object.hasOwn(p,"error")&&p.complete_tool_bytes_unchanged===true
      &&p.tool_physical_unchanged===true,"complete actual bounded child lifecycle "+k);
    same(p.tool,want.tool,"whole selected executable identity "+k);same(p.stdin,want.stdin,"whole original stdin "+k);
    same(p.stdout,want.stdout,"whole original stdout "+k);same(p.stderr,identity(""),"whole empty original stderr "+k);
    same(p.tool_physical_before,p.tool_physical_after,"entire executable physical record unchanged "+k);
    need(p.tool_physical_before.st_size===p.tool.bytes&&p.tool_physical_before.st_nlink===1
      &&(p.tool_physical_before.st_mode&61440)===32768,"real complete executable physical type "+k);
    same(p.environment,{PATH:""},"original empty PATH "+k);
    need(p.argv.length===1&&p.argv[0].startsWith(p.cwd.replace(/\/behavior$/,"")+"/")
      &&p.exit_code===want.exit_code&&Number.isSafeInteger(p.pid)&&p.pid>0&&!pids.has(p.pid),
      "exact actual status, single native argv and unique child PID "+k);pids.add(p.pid);
  }
  need(custody.status==="PASS_COMPLETE_AVAILABLE_INPUT_CUSTODY"&&custody.native_gate_outcomes_unchanged===true
    &&custody.snapshots_are_new_physical_files===true,"actual custody retains original failing outcomes and distinct snapshots");
  for(const row of Object.values(custody.complete_inputs))need(row.complete_bytes_equal===true&&row.original_current_physical.st_size===row.original_pin.bytes
    &&row.snapshot==="custody/complete-inputs/"+row.original_pin.sha256+".bin","complete original custody snapshot equality "+row.original_path);
  const byCustody=new Map(custody.complete_inputs.map(row=>[row.original_path,row]));
  need(byCustody.size===custody.complete_inputs.length&&byCustody.size===650,"entire650 original custody paths");
  const union=new Map();
  function addInput(path,pin){if(union.has(path))same({bytes:union.get(path).bytes,sha256:union.get(path).sha256},{bytes:pin.bytes,sha256:pin.sha256},"same whole input across producer stages "+path);else union.set(path,pin);}
  for(const row of Object.values(source.complete_fixed_inputs)){
    addInput(row.path,row.identity);
    need(byCustody.has(row.path),"original source input has complete final custody "+row.path);
    same(byCustody.get(row.path).original_current_physical,row.physical,"full original admitted physical identity survives "+row.path);
  }
  const tc=await get("toolchain/build.json");
  need(tc.status==="PASS_NATIVE_TOOLCHAIN_BUILD_ONLY"&&tc.all_inputs_unchanged===true
    &&tc.upstream_commit===cfg.upstream_commit&&tc.original_capacity_controls===16
    &&tc.native_application_built===false&&tc.native_application_executed===false
    &&tc.runtime_qualified===false,"whole actual original toolchain receipt and honest scope");
  same({bytes:tc.tools.compiler.bytes,sha256:tc.tools.compiler.sha256},cfg.compiler,"entire actual fixed compiler identity");
  same(tc.processes.map(p=>p.label),["seed","capacity-source","capacity-packer","capacity-native","capacity-controls",
    "module-compiler-source","module-linker-source","modules-native","owned-native","sessions-native","stack-native","entropy-native"],
    "all original toolchain orchestration phases");
  for(const p of tc.processes)need(p.returncode===0&&p.both_stream_eof===true&&p.timed_out===false
    &&p.timeout_seconds===600&&p.stderr_bytes===0&&p.stderr_sha256===identity("").sha256
    &&p.argv.length>0&&p.cwd.endsWith("/.toolchain/object-stream-baseline"),
    "actual original toolchain EOF and600-second limit "+p.label);
  for(const[path,pin]of Object.entries(tc.inputs))addInput(path,pin);
  same(await get("old/source-admission.json"),source.complete_original_image16_source_proof,"entire old source admission stays original");
  const buildReports={toolchain:tc};
  for(const label of ["old","cold-a","cold-b"]){
    const b=await get(label+"/build.json");buildReports[label]=b;
    same(Object.keys(b.complete_input_snapshots).sort(),Object.keys(b.inputs).sort(),"all original complete source snapshots "+label);
    for(const[path,pin]of Object.entries(b.inputs)){
      addInput(path,pin);const snap=b.complete_input_snapshots[path];
      same({bytes:snap.bytes,sha256:snap.sha256,mode:snap.mode},pin,"entire original source snapshot identity "+label+"/"+path);
      need(snap.path==="input-snapshots/"+pin.sha256+".bin","content-addressed original snapshot path "+label+"/"+path);
    }
    for(const p of b.processes){
      if(p.name==="link-bootstrap")need(p.tool_sha256===cfg.original_tool_linker_sha256,"unchanged bootstrap linker "+label);
      if(p.name==="link-entropy")need(p.tool_sha256===cmp.complete_builds[label].complete_products["link-bootstrap"].sha256,"complete actual cold-built linker compiler chain "+label);
    }
    if(label!=="old"){
      const sa=await get(label+"/source-admission.json"),der=await get(label+"/stream-build-derivation.json"),driver=await get(label+"/driver-result.json");
      same(sa.complete_fixed_image16_source_admission,source.complete_original_image16_source_proof,"whole historical source proof preserved "+label);
      same(sa.complete_streamed_source_composition,composition,"same whole current composition compiled "+label);
      need(sa.source_sha256===cfg.candidate_source.sha256&&sa.all_42_other_image16_bodies_unchanged===true
        &&sa.native_executed===false&&sa.application_executed===false&&sa.Torch_executed===false,"source proof boundaries "+label);
      same(sa.fixed_streamed_source_contract,cfg.current_inputs[cfg.source_namespace+"/contract.json"],"whole streamed HIA source contract "+label);
      same(b.build_derivation,der,"whole actual native bootstrap derivation repeated exactly "+label);
      same(der.complete_image16_parent,cfg.original_image16_derived_bootstrap,"original complete bootstrap pin "+label);
      same(der.derived,cfg.streamed_derived_bootstrap,"new complete four-edit bootstrap pin "+label);
      need(der.complete_edit_ledger.length===4&&der.complete_global_and_coordinate_inverse===true
        &&der.original_processes_timeouts_EOF_and_input_checks_unchanged===true
        &&der.candidate_native_identity_predeclared===false,"four original bootstrap changes no anticipated native hash "+label);
      let previous=der.complete_image16_parent;
      for(const edit of der.complete_edit_ledger){same(edit.original,previous,"continuous entire bootstrap ledger "+label+"/"+edit.purpose);previous=edit.candidate;}
      same(previous,der.derived,"complete bootstrap ledger final pin "+label);
      need(driver.status==="PASS_COLD_CANDIDATE_BUILD"&&driver.complete_four_native_processes_required===true
        &&driver.error===null&&driver.new_native_pin_predeclared===false&&driver.application_executed===false
        &&driver.Torch_executed===false&&driver.qualification==="BUILD_ONLY","whole cold driver completion "+label);
      same(driver.candidate_source,cfg.candidate_source,"whole cold driver source "+label);
    }
  }
  same([...union.keys()].sort(),[...byCustody.keys()].sort(),"complete source plus every build input union equals final650 custody records");
  for(const[path,pin]of union){
    const row=byCustody.get(path);
    same({bytes:row.original_pin.bytes,sha256:row.original_pin.sha256},{bytes:pin.bytes,sha256:pin.sha256},"whole final original input pin "+path);
    if(Object.hasOwn(pin,"mode"))need(row.original_pin.mode===pin.mode,"original input mode "+path);
    need(row.original_current_physical.st_size===pin.bytes&&(row.original_current_physical.st_mode&4095)===row.original_pin.mode,
      "complete final physical size and mode "+path);
  }
  need(custody.complete_observed_build_reports.length===4,"all four real build reports in final custody");
  for(const row of custody.complete_observed_build_reports){
    const label=row.path.includes("/toolchain/")?"toolchain":row.path.split("/").at(-2);
    same(row.identity,{bytes:files.get(label+"/build.json").bytes,sha256:files.get(label+"/build.json").sha256},"entire build report final custody "+label);
    need(row.status===buildReports[label].status,"actual build status final custody "+label);
  }
  const coldFiles=new Map(cmp.complete_equal_files.map(f=>[f.path,f])),a=buildReports["cold-a"];
  const expectedColdPaths=["bootstrap-authoring.txt","bootstrap.hepta","bootstrap-prefix.bin",
    "bootstrap-startup-authoring.txt","linker.hepta","derived-build.py","stream-build-derivation.json",
    "source-admission.json","generator-session-linker-object-stream"];
  for(const name of names)expectedColdPaths.push(name+"/input.bin",name+"/stdout.bin",name+"/stderr.bin",
    name+"/"+(name.startsWith("compile")?"object.o":"tool"));
  expectedColdPaths.push(...Object.values(a.complete_input_snapshots).map(x=>x.path));
  same([...new Set(expectedColdPaths)].sort(),[...coldFiles.keys()].sort(),"entire452 cold file population independently derived");
  for(const[path,pin]of Object.entries({"linker.hepta":cfg.candidate_source,"derived-build.py":cfg.streamed_derived_bootstrap,
    "generator-session-linker-object-stream":cmp.candidate_native,
    "source-admission.json":{bytes:files.get("cold-a/source-admission.json").bytes,sha256:files.get("cold-a/source-admission.json").sha256},
    "stream-build-derivation.json":{bytes:files.get("cold-a/stream-build-derivation.json").bytes,sha256:files.get("cold-a/stream-build-derivation.json").sha256}}))
    same(coldFiles.get(path).identity,pin,"complete cold compared product/source "+path);
  for(const p of a.processes){
    const q=cmp.complete_builds["cold-a"].complete_four_children.find(x=>x.complete_original_receipt.name===p.name);
    for(const key of ["stdin","stdout","stderr"])same(coldFiles.get(p.name+"/"+(key==="stdin"?"input":key)+".bin").identity,q[key],"every compared whole child stream "+p.name+"/"+key);
    same(coldFiles.get(p.name+"/"+(p.name.startsWith("compile")?"object.o":"tool")).identity,q.stdout,"every compared complete child product "+p.name);
  }
  for(const snap of Object.values(a.complete_input_snapshots))same(coldFiles.get(snap.path).identity,{bytes:snap.bytes,sha256:snap.sha256},"every compared entire input snapshot "+snap.path);
  const supervisorResults=[];
  for(const label of ["toolchain","old","cold-a","cold-b","behavior"]){
    const q=await get("processes/"+label+"/runner.json"),streamPins={};
    for(const side of ["stdout","stderr"]){
      const path="processes/"+label+"/runner."+side,f=files.get(path),raw=await readOriginal(f);consumed.add(path);
      same(identity(raw),{bytes:f.bytes,sha256:f.sha256},"whole original supervisor stream "+path);
      same(identity(raw),{bytes:q[side+"_bytes"],sha256:q[side+"_sha256"]},"complete supervisor EOF stream identity "+path);
      streamPins[side]=identity(raw);
    }
    need(q.started===true&&q.exit_code===0&&q.stdout_EOF===true&&q.stderr_EOF===true&&q.forced_cleanup===false
      &&q.timeout_seconds===1800&&q.stderr_bytes===0&&q.cleanup_errors.length===0
      &&q.running_descendants_after_cleanup.length===0&&q.terminated_process_groups.length===0
      &&q.tracked_processes.some(p=>p.pid===q.pid),"all actual supervisor lifecycle fields "+label);
    same(q.argv.slice(1,4),["-I","-S","-B"],"original isolated Python supervisor flags "+label);
    supervisorResults.push({label,complete_receipt:{bytes:files.get("processes/"+label+"/runner.json").bytes,
      sha256:files.get("processes/"+label+"/runner.json").sha256},streams:streamPins,exit_code:q.exit_code});
  }
  const requestBody=input.cases.slice(input.cases.indexOf("\ndef request("),input.cases.indexOf("\ndef wire("));
  need(requestBody.includes('raw = (b"HIACGS01" + struct.pack("<3Q", len(objects), 4, 0) + b"step"'),
    "corrected complete producer uses original entropy protocol magic");
  let expectedMagic="";for(let k=0;k<8;k++)expectedMagic+=String.fromCharCode(Number(3544424472276715848n>>BigInt(8*k)&255n));
  need(expectedMagic==="HIACGS01"&&input.entropy_source.includes('v42:u64 = const() {"value":3544424472276715848}'),
    "complete fixed original HIA header guard preserved");
  need(input.frozen_generator.includes("image=link(linker,b'HIACGS01',objects,out/'generator-session',entry=b'step')"),
    "original complete producer reference protocol preserved");
  same([...consumed].sort(),[...files.keys()].sort(),"every one of101 complete original reports audited");
  return {schema:"heptatorch.streamed-linker.successful-run.complete-semantics.v1",
    status:"PASS_COMPLETE_ACTUAL_FINITE_STREAMED_LINKER_NATIVE_EVIDENCE",qualification:"QUALIFIED_FINITE_LINKER_BOUNDARY_PROFILE",
    official_run:50455917374,official_job:155684330402,head_sha:"6fe9c58becbc23c47ffcf5c085bc89b1b7512f70",attempt:1,
    candidate_source:cfg.candidate_source,qualified_native:cmp.candidate_native,original_global_native:cfg.old_linker,
    actual_builds:coldSummary,actual_behavior_children:{compiler:18,linker:24,generated_application:11,total:53},
    actual_public_response_frames:22,actual_complete_linker_build_children:12,
    actual_fixed_toolchain_orchestration_commands:tc.processes.length,
    whole_original_object_reports:objects,all_actual_object_report_relocation_rows:allRelocations,
    complete_eight_cases:completeCases,complete_source_inputs:230,complete_cold_equal_files:452,
    complete_custody_input_files:byCustody.size,complete_original_report_count:consumed.size,
    complete_original_supervisors:supervisorResults,
    original_inclusive_global32768_and_new_cross_object32769_verified:true,
    original_global_profile_unchanged:true,single_object32768_extreme_executed:false,
    internal_two_pass_counters_directly_observed:false,
    two_pass_same_count_predicate_enforced_by_complete_bound_HIA_source:true,
    original_ZIP_TAR_or_ELF_bytes_independently_downloaded:false,
    full_ELF_equality_basis:"Complete fixed-producer native receipts, hashes and whole-byte comparison fields; binary archive not independently downloaded",
    original_failed_run50450120809_unchanged:true,current_main3727_or3777_native_qualified:false,
    audit_executed_native:false,audit_executed_HIA:false,audit_executed_Python:false,audit_executed_Torch:false,
    complete_checks:checks,checks:checks.length};
}
