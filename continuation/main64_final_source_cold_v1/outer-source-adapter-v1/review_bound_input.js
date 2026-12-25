async function reviewBoundFinalMain64Outer(IO,H){
  const PINS={
  "derivation": {
    "path": "continuation/main64_final_source_cold_v1/outer-source-adapter-v1/complete-binding-derivation.json",
    "blob_sha": "901391b20648f3b2402e0f988b19ef595c3d6561",
    "bytes": 788878,
    "sha256": "05559b8f122091fd43d6f11fc546ccad42a6d02f082203ff4f0d255e06b6ae19"
  },
  "old_W": {
    "path": "continuation/main64_object_layout_observation_v1/outer-source-adapter-v1/workflow-input.json",
    "blob_sha": "4f2ba1b204df12059fc35784fbf2ef89c3d8d584",
    "bytes": 230349,
    "sha256": "4c1c9ce54fc1dd3a4c4094ead1677c0a7a2f4af2f2a07cc963315c572eb317b1"
  },
  "draft_controller": {
    "path": "continuation/main64_final_source_cold_v1/outer-source-adapter-v1/draft-interface-v1/workflow.py",
    "blob_sha": "c363b369ce345fe0873322dd2ba0b023c4d859b9",
    "bytes": 42831,
    "sha256": "1ed29d8a30511d8f5af4367588f3fe50e51aeb045d65025f2f4338b0967ff9bb"
  },
  "draft_preflight": {
    "path": "continuation/main64_final_source_cold_v1/outer-source-adapter-v1/draft-interface-v1/preflight.py",
    "blob_sha": "6139af77e1399e855497136bba918bad0c7ee347",
    "bytes": 17223,
    "sha256": "1a4afaff2775d8071c57027f0e741973bd8b1c315a4b08999508a6cf259baa9c"
  },
  "plan": {
    "path": "continuation/main64_final_source_cold_v1/outer-source-adapter-v1/draft-interface-v1/workflow-input-plan.json",
    "blob_sha": "01d47458ed6b772b3e8eb18053fbb85a97a6bcb4",
    "bytes": 86912,
    "sha256": "6edf274a76f7e56d9f2b07f3ef0827227264bea0b47852793bc45b15d9b41a60"
  },
  "controller": {
    "path": "continuation/main64_final_source_cold_v1/outer-source-adapter-v1/workflow.py",
    "blob_sha": "e05cc3d9d17113015b596d49b46fbae5711f6e29",
    "bytes": 43416,
    "sha256": "563c7cd74cd6ffb237a24bafc16671b4616b62a174668448b66d9b98e4a5d900"
  },
  "preflight": {
    "path": "continuation/main64_final_source_cold_v1/outer-source-adapter-v1/preflight.py",
    "blob_sha": "3fc5fde97f54e6109542377ab410fba294888d43",
    "bytes": 17882,
    "sha256": "ff0d377a7d0b3f484abb7bb4783fab12dd024a24355259b306b13da61d572130"
  },
  "W": {
    "path": "continuation/main64_final_source_cold_v1/outer-source-adapter-v1/workflow-input.json",
    "blob_sha": "ce40f9e37944883156245feaf2baf07e26260354",
    "bytes": 361258,
    "sha256": "0270dd4039d21a74cb965ddab719157ccf795d25a1bbbc9041570ae65fcdadf7"
  },
  "Q": {
    "path": "continuation/main64_final_source_cold_v1/cold-source-adapter-v1/qualify_two_cold.py",
    "blob_sha": "d68333cca75dca1a33dc67edc41a172697230fef",
    "bytes": 50659,
    "sha256": "ad9312836763abbda631807406b0edd661a52806337995dff68c07b8aa2dd8bf"
  },
  "QI": {
    "path": "continuation/main64_final_source_cold_v1/cold-source-adapter-v1/input.json",
    "blob_sha": "ca4aa5f59735740f7641d2c3afa24505ca75b824",
    "bytes": 289043,
    "sha256": "9da04a18fcae5b9fd68eff36e0c15b94b74ff214c591fe4b311a5fff73f81bc2"
  },
  "M": {
    "path": "continuation/main64_final_source_cold_v1/observing-source-v1/materialize_source.py",
    "blob_sha": "c11d9f97579ee53789717ac360c0e7461986672c",
    "bytes": 37193,
    "sha256": "a8e4c4b1579ccb608d33aa490aec8748a47b60a243b0124f2ab2e1247c381e29"
  },
  "MI": {
    "path": "continuation/main64_final_source_cold_v1/observing-source-v1/input.json",
    "blob_sha": "3c600bd7ec91c3ee021a8f04b451f88cdd3d5f6b",
    "bytes": 312426,
    "sha256": "a591807abab361daa1bdd022a6f16ae31991daec48eef9dbe8d19d8ebc27e608"
  },
  "Batch": {
    "path": "continuation/main64_final_source_cold_v1/source-cascade-v1/batch_source.py",
    "blob_sha": "9b9442a2cf6abc11699e56af0a0a5b2dc1c14e36",
    "bytes": 26346,
    "sha256": "3b8611e4d9d0444b8b260d36f1a91cf353ce8071effe4fb9e5e94327bbb926aa"
  },
  "BI": {
    "path": "continuation/main64_final_source_cold_v1/source-cascade-v1/input.json",
    "blob_sha": "fd69170cb6c7f1fe0836f079904e04a2698e4972",
    "bytes": 249076,
    "sha256": "7fc501574426f347ea87e49401aa727f9401edb5b548ac9e54f8d1ce4a4da7c4"
  },
  "FI": {
    "path": "continuation/main_f32_current86_closed_round_v1/input.json",
    "blob_sha": "9c4bfeb5ad9f79663e0a5ae1593a5a800f829451",
    "bytes": 263428,
    "sha256": "c693a8d5b98a6511db6bb2002fba427d45651a1520f4f0886afab2fd8b07199d"
  },
  "FD": {
    "path": "continuation/main_f32_current86_closed_round_v1/complete-source-derivation.json",
    "blob_sha": "95b03b4f02a44e0391c9aee8c27d1da25717dd33",
    "bytes": 775959,
    "sha256": "b43304f2916ecabffc6f38ebb182771159347846f0f8e4fa895996700602c2ba"
  },
  "FR": {
    "path": "continuation/main_f32_current86_closed_round_v1/READY-source.json",
    "blob_sha": "46a36ed19fce903fdd2eebb590e70d1448e9ae67",
    "bytes": 594943,
    "sha256": "ddc83207a6c773e0ba98c6a26a57ede90dadb3d0e36ad286313bfc630852500e"
  },
  "utilities": {
    "blob_sha": "65b261e0e5d5ca121a974bd6c77d16839705ff46",
    "bytes": 82855,
    "path": "continuation/integrated_root_seed_profile_v1/build.py",
    "sha256": "487ffdbb74325a8b9d0e1085f55f3f23201a7e0102b2c73c5eb27ae9a110ff42"
  },
  "supervisor": {
    "blob_sha": "d4341ebeaea9423433f92b1ea19807445a843724",
    "bytes": 9586,
    "path": "tests/current_runtime_process.py",
    "sha256": "36e3432deac48085ba0586c85547cee8432d1533c5915238db2439b43dbca523"
  },
  "parent_supervisor": {
    "blob_sha": "d975e931c43657e1a88d7eb772d8b8f7d3ab5e9a",
    "bytes": 12929,
    "path": "continuation/main_f32_current86_conv_pair_v1/cold-workflow-v1/parent_supervisor.py",
    "sha256": "c8c2898edae55f2aeb98a254129e4aedfb03cd579775816165904ac74d6be684"
  },
  "emitter": {
    "blob_sha": "64e56fb15d933d104233e480540e03350797e108",
    "bytes": 17618,
    "path": "continuation/main_f32_current86_conv_pair_v1/cold-workflow-v1/whole-file-gzip-emission-v1/emit_outputs.py",
    "sha256": "f298954b43c1dec8d88f64101bfaa876bd1414e794829682803e674707e7fbac"
  },
  "gzip_decoder": {
    "blob_sha": "004596938dc3331a1357e644cb56e78acadb3e8a",
    "bytes": 10717,
    "path": "continuation/installed_profile_isolated_reader_v1/actual-workflow-v1/read_common_profile.js",
    "sha256": "31f87d8ad87cacbaa458e03754d320d323df27479d3a54d965202ea7bc0aa29f"
  },
  "parser_donor": {
    "blob_sha": "89b4c0281376a77a4e8b98659b19db34934304fe",
    "bytes": 34127,
    "path": "continuation/main_f32_current86_pool_rank4_v1/review_source.js",
    "sha256": "4c539251f3aff11a06e3d015cfa78d268d16473e8b37e1c756b0cf83a9253ec2"
  }
};
  const checks=[],wholes=[],raw={},values={};
  function need(ok,message,detail){if(!ok)throw new Error(message+(detail===undefined?"":": "+JSON.stringify(detail)));checks.push({check:message,pass:true});}
  function canonical(x){if(Array.isArray(x))return x.map(canonical);if(x&&typeof x==="object")return Object.fromEntries(Object.keys(x).sort().map(k=>[k,canonical(x[k])]));return x;}
  function equal(a,b){return JSON.stringify(canonical(a))===JSON.stringify(canonical(b));}
  function enc(v){return JSON.stringify(v,null,2)+"\n";}
  function cp(v){return JSON.parse(JSON.stringify(v));}
  function three(pin){return{blob_sha:pin.blob_sha,bytes:pin.bytes,sha256:pin.sha256};}
  function exactPin(pin,label){need(pin&&equal(Object.keys(pin).sort(),["blob_sha","bytes","path","sha256"]),label+" exact four-key pin");need(typeof pin.path==="string"&&!pin.path.startsWith("/")&&!pin.path.includes("\\")&&pin.path.split("/").every(x=>x&&x!=="."&&x!==".."),label+" canonical relative path");need(Number.isSafeInteger(pin.bytes)&&pin.bytes>=0&&/^[0-9a-f]{40}$/.test(pin.blob_sha)&&/^[0-9a-f]{64}$/.test(pin.sha256),label+" exact identity fields");}
  for(const [role,pin] of Object.entries(PINS)){exactPin(pin,"small input "+role);const body=await IO.read(pin);need(typeof body==="string"&&equal(H.identity(body),three(pin)),"whole small input "+role);raw[role]=body;wholes.push({role,pin});if(pin.path.endsWith(".json"))values[role]=JSON.parse(body);}
  const D=values.derivation,W=values.W,old=values.old_W,QI=values.QI,MI=values.MI,BI=values.BI,FI=values.FI,FD=values.FD,FR=values.FR,plan=values.plan;
  const parse=Function(raw.parser_donor+";return completePythonDefinitions")();
  const defs=s=>Object.fromEntries(parse(s).filter(r=>r.indent===0).map(r=>[r.name,r.body]));
  const functions={};
  function replaceExact(body,before,after,label){need(typeof before==="string"&&before.length>0&&typeof after==="string"&&before!==after,label+" distinct full literal");need(body.split(before).length===2,label+" unique complete before");return body.replace(before,after);}
  function assignment(body,name){const re=new RegExp("^"+name+" = (.+)$","m"),m=body.match(re);need(!!m,"complete assignment "+name);try{return JSON.parse(m[1]);}catch(e){throw new Error("non-JSON fixed assignment "+name);}}
  need(D.schema==="heptatorch.main64-final-observing-outer.complete-bound-interface-derivation.v1"&&D.status==="COMPLETE_STATIC_BINDING_ONLY_ACTUAL_EXECUTION_PENDING","complete binding derivation schema and limited status");
  need(equal(D.actual,{controller:PINS.controller,preflight:PINS.preflight,input:PINS.W}),"D exact actual outer three pins");
  need(equal(D.cold_component.program,PINS.Q)&&equal(D.cold_component.input,PINS.QI),"D exact actual Q authority");
  need(equal(D.original_outer.input,PINS.old_W),"D exact whole original W");
  need(equal(D.unbound_component.controller,PINS.draft_controller)&&equal(D.unbound_component.preflight,PINS.draft_preflight)&&equal(D.unbound_component.input_plan,PINS.plan),"D exact original draft bindings");
  const expectedNames=["module_documentation","SOURCE_PROFILE","COLD","COLD_INPUT","EXECUTION_STEP_MINUTES","JOB_MINUTES"];
  for(const role of ["controller","preflight"]){
    const d=D.complete_program_derivations.find(x=>x.role===role),before=raw["draft_"+role],after=raw[role];
    need(d&&equal(d.before,PINS["draft_"+role])&&equal(d.after,PINS[role]),role+" exact full before/after pins");
    need(d.before_utf8===before&&d.after_utf8===after,role+" complete source bodies retained in derivation");
    need(equal(d.literal_replacements.map(x=>x.role),expectedNames),role+" only documentation plus five final bindings");
    let forward=before;for(const e of d.literal_replacements)forward=replaceExact(forward,e.before,e.after,role+" forward "+e.role);
    need(forward===after,role+" entire module exact forward");
    let inverse=after;for(const e of [...d.literal_replacements].reverse())inverse=replaceExact(inverse,e.after,e.before,role+" inverse "+e.role);
    need(inverse===before,role+" entire module exact inverse");
    const a=defs(before),b=defs(after);functions[role]=b;
    need(equal(Object.keys(a),Object.keys(b))&&Object.keys(a).length===(role==="controller"?15:8),role+" complete definition population retained");
    need(equal(d.unchanged_definitions.map(x=>x.name),Object.keys(a)),role+" complete definition inventory");
    for(const name of Object.keys(a)){need(a[name]===b[name],role+" complete definition unchanged "+name);need(equal(d.unchanged_definitions.find(x=>x.name===name).identity,H.identity(a[name])),role+" unchanged definition full identity "+name);}
    need(d.all_complete_top_level_definitions_equal===true,role+" exact preservation assertion");
    need(assignment(after,"SOURCE_PROFILE")===QI.profile,role+" true source profile binding");
    need(equal(assignment(after,"COLD"),PINS.Q)&&equal(assignment(after,"COLD_INPUT"),PINS.QI),role+" actual Q and whole input constants");
    need(assignment(after,"EXECUTION_STEP_MINUTES")===211&&assignment(after,"JOB_MINUTES")===249,role+" explicit root budget constants");
    need(assignment(after,"PREFIX")==="continuation/main64_final_source_cold_v1/outer-source-adapter-v1/"&&assignment(after,"SCHEMA")===W.schema,role+" canonical actual prefix/schema");
    need(equal(assignment(after,"PHASE_SECONDS"),{run:11524,read:600})&&assignment(after,"CONTROLLER_SECONDS")===12424,role+" original frozen phase/controller code");
    need(equal(assignment(after,"ORIGINAL_WORKFLOW_INPUT"),PINS.old_W),role+" exact original W source");
    need(!/^SOURCE_PROFILE = None$/m.test(after)&&!/^COLD(?:_INPUT)? = None$/m.test(after),role+" no unbound authority role");
  }
  need(assignment(raw.controller,"STATUS")==="PASS_ACTUAL_FINAL_MAIN64_OBSERVING_SOURCE_AND_TWO_COLD_BUILD_ONLY","controller final successful SOURCE/cold-only status");
  need(assignment(raw.controller,"JOB")===W.job&&W.job==="main4396-source-cold","original real job remains");
  need(assignment(raw.controller,"CURRENT")===".main4396-source-cold-current"&&assignment(raw.controller,"RETAINED")===".main4396-source-cold-retained","original actual checkout roots remain");
  need(equal(QI.program,PINS.Q)&&equal(W.programs.cold,PINS.Q)&&equal(W.inputs.cold,PINS.QI),"all actual cold pins are the same whole authority");
  need(QI.profile===W.profile&&W.profile===D.profile,"complete actual profile equality");
  need(equal(W.programs.workflow,PINS.controller)&&equal(W.programs.preflight,PINS.preflight),"actual self and preflight roles");
  need(equal(Object.keys(W.programs).sort(),Object.keys(old.programs).sort())&&equal(Object.keys(W.inputs).sort(),Object.keys(old.inputs).sort()),"no hidden new program or input role");
  for(const k of Object.keys(old.programs))if(!["cold","workflow","preflight"].includes(k))need(equal(W.programs[k],old.programs[k]),"whole original execution program "+k);
  for(const k of Object.keys(old.inputs))if(k!=="cold")need(equal(W.inputs[k],old.inputs[k]),"whole original source input "+k);
  need(equal(W.programs.utilities,PINS.utilities)&&equal(W.programs.supervisor,PINS.supervisor)&&equal(W.programs.parent_supervisor,PINS.parent_supervisor)&&equal(W.programs.emitter,PINS.emitter),"unchanged complete original utility/supervisor/emitter bodies read");
  const previous={previous_observing_workflow:assignment(raw.controller,"ORIGINAL_WORKFLOW"),previous_observing_preflight:assignment(raw.controller,"ORIGINAL_PREFLIGHT"),previous_observing_workflow_input:PINS.old_W};
  need(equal(previous,D.complete_input_derivation.added_fields.reduce((o,k)=>(o[k]=W[k],o),{})),"three exact explicit predecessor fields");
  const expected=cp(old);
  Object.assign(expected,{schema:"heptatorch.main64-final-observing-two-cold.workflow-input.v1",profile:QI.profile,phase_seconds:{run:11524,read:600},controller_seconds:12424,execution_step_minutes:211,job_minutes:249,budget:cp(QI.budget),build_scope:cp(QI.build_scope),source_provider:cp(QI.final_source_ready),source_runtime:cp(QI.build_scope.runtime)});
  expected.programs.cold=cp(PINS.Q);expected.programs.workflow=cp(PINS.controller);expected.programs.preflight=cp(PINS.preflight);expected.inputs.cold=cp(PINS.QI);
  expected.emission_roles=cp(old.emission_roles.concat(plan.added_emission_roles));
  expected.priority_roles=cp(old.priority_roles.concat(plan.added_priority_roles));
  expected.required_success_whole_roles=cp(old.required_success_whole_roles.concat(plan.added_required_success_whole_roles));
  expected.role_count=expected.emission_roles.length;
  Object.assign(expected,cp(previous));
  const union=new Map();let descriptorOccurrences=0;
  function addPin(pin,label){exactPin(pin,label);const prior=union.get(pin.path);need(!prior||equal(prior,pin),label+" exact duplicate identity or unique path");union.set(pin.path,pin);descriptorOccurrences++;}
  for(const [n,pin] of old.files.entries())addPin(pin,"original W descriptor #"+n);
  for(const [n,pin] of QI.files.entries())addPin(pin,"actual Q descriptor #"+n);
  for(const pin of [...Object.values(previous),...Object.values(expected.programs),PINS.QI])addPin(pin,"explicit complete role "+pin.path);
  expected.files=[...union.keys()].sort().map(k=>cp(union.get(k)));
  expected.file_count=expected.files.length;
  expected.python_count=expected.files.filter(p=>p.path.endsWith(".py")).length;
  expected.full_file_bytes=expected.files.reduce((n,p)=>n+p.bytes,0);
  need(enc(expected)===raw.W,"whole W independently derived exact UTF8 including key order/newline");
  need(W.file_count===872&&W.python_count===137&&W.full_file_bytes===99664293,"exact full runtime descriptor census872/137/99664293");
  need(W.files.length===872&&new Set(W.files.map(p=>p.path)).size===872&&equal(W.files.map(p=>p.path),W.files.map(p=>p.path).sort()),"complete unique ASCII-sorted runtime paths");
  need(!union.has(PINS.W.path),"no W self-hash cycle");
  for(const [n,p] of W.files.entries())need(p.bytes<=(32<<20),"runtime descriptor32MiB gate #"+n);
  const maximum=Math.max(...W.files.map(p=>p.bytes));
  need(maximum===1175802&&maximum===D.runtime_descriptors.maximum_declared_runtime_file_bytes,"maximum declared runtime file remains under32MiB");
  need(PINS.W.bytes<=(1<<20),"complete W within original1MiB preflight input limit");
  const changed=Object.keys(old).filter(k=>!equal(old[k],W[k]));
  const added=Object.keys(W).filter(k=>!Object.prototype.hasOwnProperty.call(old,k));
  const unchanged=Object.keys(old).filter(k=>equal(old[k],W[k]));
  const namedChanges=["budget","build_scope","controller_seconds","emission_roles","execution_step_minutes","file_count","files","full_file_bytes","inputs","job_minutes","phase_seconds","priority_roles","profile","programs","python_count","required_success_whole_roles","role_count","schema","source_provider","source_runtime"];
  need(equal(changed,namedChanges)&&equal(changed,D.complete_input_derivation.changed_existing_fields),"exact20 existing W field replacements");
  need(equal(added,Object.keys(previous))&&equal(added,D.complete_input_derivation.added_fields),"exact3 new W fields");
  need(equal(unchanged,D.complete_input_derivation.unchanged_fields)&&unchanged.length===10,"all10 other complete fields unchanged");
  need(D.complete_input_derivation.before_utf8===raw.old_W&&D.complete_input_derivation.after_utf8===raw.W,"D whole before/after input bodies");
  let forward=cp(old);for(const k of changed)forward[k]=cp(W[k]);for(const k of added)forward[k]=cp(W[k]);
  need(enc(forward)===raw.W,"complete input recorded-field forward exact");
  let inverse=cp(W);for(const k of changed)inverse[k]=cp(old[k]);for(const k of added)delete inverse[k];
  need(enc(inverse)===raw.old_W,"complete input recorded-field inverse exact");
  need(equal(W.retained_files,old.retained_files)&&equal(W.retained_files,QI.retained_files)&&W.retained_files.length===68,"complete original68 retained descriptors");
  need(W.retained_commit===old.retained_commit&&W.retained_tree===old.retained_tree&&W.retained_commit===QI.retained_commit&&W.retained_tree===QI.retained_tree,"same complete retained checkout authority");
  need(equal(W.emission_roles.slice(0,508),old.emission_roles)&&equal(W.priority_roles.slice(0,181),old.priority_roles)&&equal(W.required_success_whole_roles.slice(0,23),old.required_success_whole_roles),"original508/181/23 exact ordered role prefixes");
  need(W.emission_roles.length===534&&W.priority_roles.length===207&&W.required_success_whole_roles.length===25&&W.role_count===534,"exact534/207/25 final role populations");
  const roleNames=W.emission_roles.map(p=>p.role);
  need(new Set(roleNames).size===534&&new Set(W.emission_roles.map(p=>p.path)).size===534,"whole role names and physical paths unique");
  for(const r of W.priority_roles)need(roleNames.includes(r),"priority has actual emission role "+r);
  for(const r of W.required_success_whole_roles)need(roleNames.includes(r),"required has actual emission role "+r);
  need(equal(plan.added_required_success_whole_roles,["build-source-batch-runner-json","build-source-batch-read-runner-json"]),"two actual batch supervision receipts newly required");
  need(equal(W.console_bytes,old.console_bytes)&&W.console_bytes===(2<<20),"original shared2MiB console limit unchanged");
  const budget=W.budget,oldBudget=old.budget;
  need(equal(budget,QI.budget)&&equal(budget,D.budget),"entire W/QI/D budget object equal");
  const exactBudget={phase_count:16,run_phase_cap_sum_seconds:10500,new_run_process_envelope_seconds:11524,independent_complete_reader_seconds:600,new_combined_parent_envelope_seconds:12424,inner_run_and_read_caps_sum_seconds:12124,controller_margin_seconds:300,explicit_supervisor_wait_seconds_per_phase_conservative:31,explicit_supervisor_wait_seconds_all_phases_conservative:496,remaining_run_validation_io_margin_after_explicit_waits_seconds:528,run_envelope_margin_seconds:1024,outer_shell_timeout_seconds:12514,outer_shell_kill_after_seconds:30,execution_step_margin_seconds:236,total_step_minutes:247,job_minutes:249};
  for(const [name,value] of Object.entries(exactBudget))need(budget[name]===value,"fixed actual budget "+name);
  need(equal(budget.step_minutes,[10,10,1,5,211,5,5])&&budget.step_minutes.reduce((a,b)=>a+b,0)===247,"complete seven-step minute sum247");
  need(10500+16*31+528===11524&&11524+600+300===12424,"explicit inner phase/cleanup/validation arithmetic");
  need(12424+(oldBudget.outer_shell_timeout_seconds-old.controller_seconds)===12514&&211*60-12424===236&&249-247===2,"unchanged shell and at-least-original step/job margins");
  need(249<=360&&236>=oldBudget.execution_step_margin_seconds&&249-247>=old.job_minutes-oldBudget.total_step_minutes,"original margin floors and360-minute upper bound");
  need(budget.actual_runtime_pending===true&&budget.actual_duration_pending===true&&D.budget_arithmetic.observed_actual_duration===null,"no arithmetic is presented as an observed time bound");
  const fixedBudget=["builder_seconds_each","tool_seconds_each","controller_margin_seconds","new_main_source_recovery_seconds","original_SOURCE_run_seconds","original_SOURCE_read_seconds","original_archive_restore_seconds","original_retained_child_seconds","original_retained_driver_seconds","outer_shell_kill_after_seconds","preflight_and_emission_kill_after_seconds","preflight_shell_seconds","emission_shell_seconds","explicit_supervisor_wait_seconds_per_phase_conservative"];
  for(const name of fixedBudget)need(budget[name]===oldBudget[name],"complete unchanged original stage limit "+name);
  need(budget.builder_seconds_each===330&&budget.tool_seconds_each===120&&budget.original_retained_driver_seconds===2040,"original cold/tool/retained caps");
  need(equal(W.build_scope,QI.build_scope)&&equal(W.source_provider,QI.final_source_ready)&&equal(W.source_runtime,QI.build_scope.runtime),"complete outer source/build authority comes from actual QI");
  const final={program:QI.final_source_program,input:QI.final_source_input,derivation:QI.final_source_derivation,ready:QI.final_source_ready};
  need(equal(final,MI.final_source)&&equal(final.input,PINS.FI)&&equal(final.derivation,PINS.FD)&&equal(final.ready,PINS.FR),"entire final SOURCE authority shared by QI and M");
  need(equal(QI.materializer,PINS.M)&&equal(QI.materializer_input,PINS.MI)&&equal(MI.program,PINS.M),"actual M/MI pins and self role");
  need(equal(QI.source_batch_program,PINS.Batch)&&equal(QI.source_batch_input,PINS.BI)&&equal(BI.program,PINS.Batch)&&equal(MI.batch,{program:PINS.Batch,input:PINS.BI}),"actual fixed batch program/input shared by M and QI");
  need(FI.profile===FD.profile&&FD.profile===FR.profile&&FR.profile===MI.source_profile&&MI.source_profile===W.profile,"whole final SOURCE four-layer profile");
  need(equal(FI.program,final.program)&&equal(FD.program,final.program)&&equal(FR.program,final.program)&&equal(FI.derivation,final.derivation)&&equal(FR.input,final.input)&&equal(FR.derivation,final.derivation),"final program/input/D/READY complete internal bindings");
  need(equal(FI.source82,FD.source82_after)&&equal(FI.source82,MI.source82_before)&&Object.keys(FI.source82).length===82,"complete final source82 declared map");
  need(equal(FI.client14,MI.client14)&&Object.keys(FI.client14).length===14,"complete unchanged final14 client map");
  need(equal(FI.source_runtime,FD.after_runtime)&&equal(FI.source_runtime,FR.after_runtime)&&equal(FI.source_runtime,W.source_runtime),"entire final aggregate identity");
  need(equal(FI.original14_limits,QI.limits)&&equal(FI.original14_limits,FD.original14_limits)&&equal(FI.original14_limits,FR.original14_limits)&&equal(FI.original14_limits,MI.original14_limits)&&Object.keys(QI.limits).length===14,"entire original14 limits equal at all bound stages");
  const counts={};
  need(equal(Object.keys(MI.final_census_paths).sort(),["blocks","external_calls","functions","instructions","units"]),"all five explicit final count locations");
  for(const [name,route] of Object.entries(MI.final_census_paths)){
    need(Array.isArray(route)&&route.length>0&&route.every(k=>typeof k==="string"&&k.length>0),"real final census path "+name);
    let value=FD;for(const key of route){need(value&&typeof value==="object"&&!Array.isArray(value)&&Object.prototype.hasOwnProperty.call(value,key),"complete final count key "+name+"."+key);value=value[key];}
    need(Number.isSafeInteger(value)&&value>0,"exact typed final count "+name);counts[name]=value;
  }
  need(equal(counts,{functions:4396,blocks:44739,instructions:208818,units:64,external_calls:24218})&&equal(counts,MI.final_census),"authoritative final descriptor census4396/44739/208818/64/24218");
  for(const name of Object.keys(counts))need(W.build_scope[name]===counts[name],"outer final build scope "+name);
  need(W.build_scope.original_whole_unit_objects===Object.keys(QI.unchanged_original_objects).length&&Object.keys(QI.unchanged_original_objects).length===23,"actual final23 original-object descriptor domain");
  need(W.build_scope.products_per_build===68&&W.build_scope.tool_processes_per_build===65,"original68 products and65 tool processes");
  need(FI.qualification_transferred===false,"no final SOURCE qualification transfer");
  for(const [key,expectedPin] of Object.entries({MATERIALIZER:PINS.M,MATERIALIZER_INPUT:PINS.MI,SOURCE_BATCH:PINS.Batch,SOURCE_BATCH_INPUT:PINS.BI,FINAL_SOURCE_PROGRAM:final.program,FINAL_SOURCE_INPUT:final.input,FINAL_SOURCE_DERIVATION:final.derivation,FINAL_SOURCE_READY:final.ready}))need(equal(assignment(raw.Q,key),expectedPin),"actual Q complete fixed authority "+key);
  for(const [key,value] of Object.entries({PROFILE:W.profile,PHASE_COUNT:16,RUN_PHASE_SECONDS:10500,RUN_SECONDS:11524,READ_SECONDS:600,CONTROLLER_SECONDS:12424}))need(assignment(raw.Q,key)===value,"actual Q constant "+key);
  for(const role of ["controller","preflight"]){const keys=[...raw[role].matchAll(/\bW\["([^"]+)"\]/g)].map(m=>m[1]);for(const key of [...new Set(keys)].sort())need(Object.prototype.hasOwnProperty.call(W,key),role+" literal W field exists "+key);}
  const C=functions.controller,PF=functions.preflight,U=defs(raw.utilities),N=defs(raw.Q),M=defs(raw.M),B=defs(raw.Batch),E=defs(raw.emitter);
  function contains(body,part,label){need(body.includes(part),label);}
  contains(C.setup,'sys.flags.no_site == 1',"controller actual no-site flag preserved");
  contains(C.setup,'context = {key: os.environ[key] for key in FIELDS}',"controller reads original real job fields");
  contains(C.setup,'custody.read(repository / ".git/HEAD")',"actual detached current checkout checked");
  contains(C.setup,'custody.read(retained / ".git/HEAD")',"actual detached retained checkout checked");
  contains(C.setup,'compile(body, str(target), "exec", dont_inherit=True, optimize=0)',"whole runtime Python compile retained");
  contains(C.child_command,'[interpreter, "-I", "-S", "-B"',"Q child retains genuine isolated no-site execution");
  contains(C.run_workflow,'for phase in ("run", "read"):',"independent original Q run then read");
  contains(C.run_workflow,'W["phase_seconds"][phase]',"actual phase timeout selected from exact W");
  contains(C.run_workflow,'{0,1}, False)',"original supervised normal failure exit allowed for retention");
  contains(C.run_workflow,'reports.append(complete_result(state, phase))',"complete result read after each stopped child");
  contains(C.run_workflow,'require(P.same(reports[0], reports[1])',"entire run/read equality unchanged");
  contains(C.supervise_workflow,'O.execute(argv, directory, CONTROLLER_SECONDS',"outer supervisor receives actual12424 constant");
  contains(C.supervise_workflow,'argv, CONTROLLER_SECONDS,',"stopped verifier receives identical actual12424 constant");
  contains(C.emit_workflow,'saved["argv"], CONTROLLER_SECONDS,',"emission rechecks same complete stop timeout");
  contains(C.emit_workflow,'modes.get(role) == "complete"',"required INDEX/MISSING continues to fail");
  contains(C.emit_workflow,'if stop_error is not None:\n        raise stop_error',"emission never hides original stop failure");
  contains(C.complete_result,'PASS_COMPLETE_STOPPED_FINAL_MAIN64_OBSERVING_TWO_COLD_READBACK',"current Q stdout status contract");
  contains(C.complete_result,'admission["report"]["fact"]["identity"]',"M report nested identity explicitly consumed");
  contains(C.complete_result,'P.same(custody.files[str(admission_path)], admission["report"]["fact"])',"M full physical fact compared");
  contains(C.complete_result,'row["report"]["path"]',"Q flat report pin explicitly consumed");
  contains(C.complete_result,'object_admission["physical_source82_whole_read"] is True',"actual source82 object admission required");
  contains(C.complete_result,'object_admission["physical_unit64_whole_read"] is True',"actual all64 unit admission required");
  contains(C.complete_result,'helper_invoked_on_observing_root=False',"O authority not replaced by observing tree");
  contains(C.complete_result,'value["all68_products_equal"] is True',"all68 complete cold products equality retained");
  contains(C.complete_result,'value["actual_external_relocations_per_build"] == counts["external_calls"]',"actual final RELA gate remains authoritative");
  contains(C.complete_result,'value["linked_HIA_image_executed"] is False',"linked native image remains unexecuted");
  contains(C.complete_result,'value["Torch_executed"] is False',"no Torch or population expansion");
  contains(PF.main,'read_complete(input_path, 1 << 20)',"original1MiB workflow input gate unchanged");
  contains(PF.main,'0 <= pin["bytes"] <= 32 << 20',"original32MiB runtime descriptor gate unchanged");
  contains(PF.save,'len(raw) <= 2 << 20',"original2MiB preflight report gate unchanged");
  contains(U.Custody,'def read(self, path, expected=None, limit=32 << 20):',"Custody default complete read is32MiB");
  contains(U.put,'check.read(path, identity(raw)) == raw',"P.put write/read default32MiB retained");
  contains(U.put_report,'len(raw) <= REPORT_LIMIT',"P.put_report prewrite64MiB remains");
  contains(U.put_report,'check.read(path, identity(raw), REPORT_LIMIT) == raw',"P.put_report explicit complete64MiB readback remains");
  contains(raw.utilities,'REPORT_LIMIT = 64 << 20',"original64MiB report constant");
  contains(M.run_source,'P.put(output / REPORT, P.encode(value))',"M admission uses original32MiB effective put");
  contains(M.run_source,'P.put(output / "FAILURE.json", P.encode(failure))',"M failure uses original32MiB effective put");
  contains(C.seal_common_report,'P.put(scope / "complete-cold-report.json.gz", body)',"common gzip write retains default32MiB gate");
  contains(C.seal_common_report,'gzip.decompress(actual) == raw',"complete gzip inverse required");
  contains(raw.emitter,'LIMIT=2*1024*1024',"original single2MiB emitter limit");
  contains(E.whole_file_packets,'len(raw) <= LIMIT',"each emitter complete uncompressed body within2MiB buffer");
  contains(C.emit_workflow,'E.LIMIT == W["console_bytes"] == 2 << 20',"complete output uses same2MiB console cap");
  contains(raw.gzip_decoder,'expected.bytes<=(64<<20)',"original64MiB complete decoder expanded bound");
  contains(U.stopped,'value["stdout_EOF"] is True and value["stderr_EOF"] is True',"both stream EOF gates preserved");
  contains(U.stopped,'value["running_descendants_after_cleanup"] == []',"all original exact descendants stopped");
  contains(U.stopped,'value["termination_method"] == "exact-PID-starttime-and-pidfd-signals"',"same original PID/incarnation termination mechanism");
  contains(raw.Q,'admitted = M.run_source(*binding, output, output / "observing-source")',"first cold requires complete actual M run");
  contains(raw.Q,'independently_read = M.read_source(*binding, output, output / "observing-source")',"first cold requires independent actual M read");
  contains(raw.Q,'admission = M.read_source(*binding, output, output / "observing-source")',"later stopped Q read uses legal complete M reader");
  contains(raw.M,'independent_batch_report_recomputed',"M requires independent batch complete read");
  contains(raw.Batch,'def read_source(bound, scope, output):',"batch independent reader public API");
  need(equal(D.capacity,plan.capacity)&&D.capacity.M_P_put_write_then_default_read_bytes===(32<<20)&&D.capacity.Q_and_outer_P_put_report_bytes===(64<<20)&&D.capacity.total_console_bytes===(2<<20)&&D.capacity.fit_proven===false&&D.capacity.final_actual_report_lengths===null,"complete unchanged capacities with unknown actual lengths");
  need(Object.values(D.qualification).every(v=>v===false),"all actual execution/qualification/ref statements remain false");
  need(D.runtime_descriptors.complete_runtime_bodies_read_here===false&&D.runtime_descriptors.branch_path_lease_performed_here===false,"descriptor closure not overstated as whole physical lease");
  const actualSmallBytes=wholes.reduce((n,x)=>n+x.pin.bytes,0);
  need(wholes.length===23&&new Set(wholes.map(x=>x.pin.blob_sha)).size===23&&actualSmallBytes===4355654,"complete23 small unique input census");
  need(D.runtime_descriptors.file_count===872&&D.runtime_descriptors.python_count===137&&D.runtime_descriptors.full_file_bytes===99664293&&D.runtime_descriptors.original_file_count===442&&D.runtime_descriptors.cold_file_count===849,"D complete runtime descriptor claims match exact union");
  need(D.role_contract.final.emission===534&&D.role_contract.final.priority===207&&D.role_contract.final.required===25,"D complete role claims match actual W");
  const definitionIdentities={};for(const [role,table] of Object.entries(functions))definitionIdentities[role]=Object.fromEntries(Object.entries(table).map(([name,body])=>[name,H.identity(body)]));
  return {
    schema:"heptatorch.main64-final-observing-outer.complete-bound-interface-review.v1",
    status:"PASS_COMPLETE_SMALL_STATIC_BINDING_REVIEW_ONLY",
    role:"author-static-review",
    assertions:checks.length,
    whole_small_inputs:wholes.length,
    whole_small_unique:new Set(wholes.map(x=>x.pin.blob_sha)).size,
    whole_small_bytes:actualSmallBytes,
    whole_inputs:wholes,
    actual:{controller:PINS.controller,preflight:PINS.preflight,input:PINS.W,derivation:PINS.derivation},
    programs:{controller_literal_replacements:6,preflight_literal_replacements:6,controller_unchanged_definitions:15,preflight_unchanged_definitions:8,entire_forward_and_inverse_equal:true,complete_definition_identities:definitionIdentities},
    input:{changed_existing_fields:changed,added_fields:added,unchanged_fields:unchanged,entire_forward_and_inverse_equal:true,independently_derived_full_UTF8_equal:true},
    runtime:{files:872,python:137,bytes:99664293,descriptor_occurrences:descriptorOccurrences,old442_all_preserved:true,actualQI849_all_preserved:true,retained68_descriptors_unchanged:true,maximum_declared_file_bytes:maximum,runtime_bodies_reread:false,retained_bodies_reread:false,branch_path_lease_performed:false},
    roles:{old:[508,181,23],added:[26,26,2],final:[534,207,25],all_original_ordered_prefixes_equal:true},
    authority:{source_profile:W.profile,final_source:final,counts,original_object_equality_gate_count:23,physical_original_object_admission_performed_here:false,physical_source82_and_unit64_remain_mandatory:true},
    budget:cp(budget),
    capacity:cp(D.capacity),
    WI_authority:D.WI_authority,
    API:{controller_cli_modes:["run","supervise","emit"],controller_cli_flags:["--repository","--input","--input-sha256","--scope"],preflight_positional:["repository","input_path","input_sha256","scope"],actual_interpreter:"CPython3.12 -I -S -B",actual_job:"main4396-source-cold",Q_child_environment:"unchanged original supervisor BASE3",first_cold_requires_complete_M_run_and_independent_read:true},
    boundaries:{old_unbound_entry_rerun:false,ancestor_SOURCE_entry_rerun:false,large_SOURCE_or_aggregate_read:false,CPython_executed:false,compiler_executed:false,linker_executed:false,native_image_executed:false,Torch_executed:false,new_case_population:false,workflow_YAML_created:false,Actions_dispatched:false,Actions_logs_or_artifacts_read:false,ref_written:false,actual_report_lengths_known:false,actual_runtime_fit_proven:false,qualification_transferred:false},
    checks
  };
}
