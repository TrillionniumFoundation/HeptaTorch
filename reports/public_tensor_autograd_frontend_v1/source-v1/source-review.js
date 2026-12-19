function reviewPublicTensorAutogradSource(input,result,U) {
  const checks=[];
  function need(ok,label){if(!ok)throw Error("autograd source review: "+label);checks.push(label);}
  const same=(a,b)=>JSON.stringify(a)===JSON.stringify(b);
  function eq(a,b,label){need(same(a,b),label);}
  const F=result.complete_files, T="tools/public_tensor_autograd_frontend_v1/", A="tests/public_tensor_autograd_frontend_v1/", R="tests/public_tensor_autograd_reference_v1/";
  const contract=JSON.parse(F[T+"contract.json"]), reference=JSON.parse(F[R+"source-contract.json"]);
  const parent=JSON.parse(input.complete_parent_contract), fixture=JSON.parse(F[A+"autograd-fixtures.json"]);
  const api=F[T+"package/heptatorch/tensors.py"], wire=F[A+"readback.py"], observe=F[A+"observe.py"];
  function includes(raw,words,label){for(const word of words)need(raw.includes(word),label+" / "+word);}
  function definition(raw,name){const re=new RegExp("^def "+name+"\\(","m"),m=re.exec(raw);need(!!m,"complete Python definition "+name);const rest=raw.slice(m.index),next=/\n(?:def |class )/.exec(rest);return next?rest.slice(0,next.index):rest;}
  need(result.status==="PASS_COMPLETE_FINITE_SOURCE_ASSEMBLY_ONLY","whole source-only assembly");
  need(Object.keys(F).length===31,"all31 complete production files");
  for(const [path,raw]of Object.entries(F)){need(typeof raw==="string"&&raw.endsWith("\n"),"whole EOF "+path);eq(U.identity(raw),result.complete_file_identities[path],"complete file identity "+path);}
  need(Object.keys(contract.production_files).length===29,"29 complete sources before contract/workflow");
  for(const[path,pin]of Object.entries(contract.production_files))eq(U.identity(F[path]),pin,"all contract source pins "+path);
  for(const[path,pin]of Object.entries(contract.installed_package))eq(U.identity(F[T+"package/"+path]),pin,"all installed package sources "+path);
  need(Object.keys(contract.installed_package).length===6,"six installed complete source inputs");
  const source={bytes:12194906,sha256:"038670f5dc55eb0e623c5c1b34f85ad7cb396b740d2927ddd9bce5388c828d42"};
  const native={bytes:13737984,sha256:"8492f4f85a287332f01fa81be95cf321a75894a6e1b0df86413668edde80e0cd"};
  const owner={bytes:26483,sha256:"09274f88c68676e369501fbd3883a1799bea857786e6a962dfb8dfb4b177cc19"};
  eq(contract.source,source,"current3777 exact source");eq(contract.native,native,"current3777 exact native");eq(contract.Owner,owner,"current3777 exact21-import Owner");
  for(const key of ["source","native","Owner","process_owner","environment","unchanged_native_limits","unchanged_public_frame_limits","complete_original_dtype_files","qualification_seconds","cleanup_seconds"])
    eq(contract[key],parent[key],"unchanged complete original field "+key);
  need(contract.actual_native_autograd_executed===false&&contract.actual_Torch_reference_executed===false
    &&contract.full_frontend_qualified===false&&contract.global_coverage_counts_changed===false&&contract.canonical_default_changed===false,"no inherited execution or public coverage qualification");
  const profile=JSON.parse(F[T+"package/heptatorch/profiles/tensor_f32_autograd_main3777_v1.json"]);
  eq(profile.source,source,"profile source");eq(profile.native,native,"profile native");eq(profile.Owner,owner,"profile Owner");
  need(profile.profile===contract.runtime_profile&&profile.profile==="main3777-f32-autograd-v1","source-owned new finite profile");
  eq(profile.domain.ranks,[0,1,2,3,4],"fixed low-rank population");eq(profile.domain.requires_grad,[false,true],"literal requires-grad domain");
  for(const[role,row]of Object.entries(profile.helper_sources)){
    const current=F[T+"package/heptatorch/"+row.path];
    eq(U.identity(current),row.identity,"complete unchanged helper "+role);
    const oldPath="tools/public_tensor_frontend_v1/package/heptatorch/"+row.path;
    need(current===input.complete_original_tensor_files[oldPath],"exact original helper bytes "+role);
  }
  need(!/(?:^|\n)\s*(?:import|from)\s+(?:numpy|torch)\b/.test(api),"no production numerical substitute import");
  includes(api,["current.verify_completed(SimpleNamespace(profile=selected, output=build))","self._wire.Session(self._executable","self._session.finish()","_values.load_dtype(dtype_runtime","(13, value._handle, 0)","(2, 1, left._handle, right._handle)","(4, 7, value._handle)","(57, value._handle, seed, int(retain_graph))","(91, value._handle)","(92, value._handle, 0)","(41, handle)","(39, value._handle, start, amount)","type(requires_grad) is not bool","type(retain_graph) is not bool"],"real source-owned runtime entry");
  includes(api,["existing = reference()","return existing","if handle == 0:","return None","self._drain_locked()","higher-order graph"],"canonical low-rank gradient publication");
  need(!api.includes("(13, 0, value._handle)"),"public13 handle precedes mode");
  includes(F[A+"check.py"],['b"(13, value._handle, 0)" in api',"complete_current_native_closure_reproved_here=False","Python_source_compiled_only=True"],"correct source checker and execution boundary");
  const ledger=JSON.parse(F[T+"source-derivations.json"]);
  let edits=0;
  for(const[path,row]of Object.entries(ledger.complete_file_derivations)){
    let forward=row.complete_parent;
    for(const e of row.complete_edits){need(forward.slice(e.offset,e.offset+e.before.length)===e.before,"exact complete forward edit "+path+" "+edits);forward=forward.slice(0,e.offset)+e.after+forward.slice(e.offset+e.before.length);edits++;}
    need(forward===row.complete_current&&forward===F[path],"whole forward production "+path);
    let inverse=forward;
    for(const e of [...row.complete_edits].reverse()){need(inverse.slice(e.offset,e.offset+e.after.length)===e.after,"exact complete inverse edit "+path+" "+e.offset);inverse=inverse.slice(0,e.offset)+e.before+inverse.slice(e.offset+e.after.length);}
    need(inverse===row.complete_parent,"whole original restored "+path);
    eq(U.identity(inverse),row.parent_identity,"complete parent source identity "+path);
    eq(U.identity(forward),row.current_identity,"complete candidate source identity "+path);
  }
  need(Object.keys(ledger.complete_file_derivations).length===9,"nine complete inherited source derivations");
  const oldFixture=JSON.parse(input.complete_original_tensor_files["tests/public_tensor_frontend_v1/fixtures.json"]);
  const baseFixture=JSON.parse(F[A+"baseline-fixtures.json"]);
  need(F[A+"original-first-fixtures.json"]===input.complete_original_tensor_files["tests/public_tensor_frontend_v1/fixtures.json"],"entire frozen first fixture retained");
  eq(baseFixture.cases,oldFixture.cases,"all8 original numerical case objects");
  eq(baseFixture.refusal,oldFixture.refusal,"entire original native add refusal");
  need(baseFixture.cases.length===8&&baseFixture.host_rejections.length===11,"original finite baseline population");
  const oldPure=input.complete_original_tensor_files["tests/public_tensor_frontend_v1/readback.py"];
  for(const name of ["helper","frames","response","number","f32","bits","request","process_receipt"])
    need(definition(wire,name)===definition(F[A+"baseline_readback.py"],name),"complete original wire helper retained "+name);
  need(fixture.cases.length===16&&fixture.host_rejections.length===6,"entire new finite fixture");
  let actions=0,captures=0;const refusals=[],roleSummary=[];
  for(const c of fixture.cases){
    const roles=new Set(),known=new Set();let seen=0;
    for(const a of c.actions){
      actions++;need(["create","add","sum","backward","grad","same_grad","clear","capture","close","forget","collect"].includes(a.op),"known entire fixture operation "+c.name+" "+seen);
      if(a.op==="create"){need(a.shape.length<=4&&a.shape.every(x=>Number.isInteger(x)&&x>=0)&&typeof a.requires_grad==="boolean","actual finite creation domain "+c.name+" "+seen);need(a.shape.reduce((p,x)=>p*x,1)===a.values.length,"whole constructor population "+c.name+" "+seen);roles.add(a.id);known.add(a.id);}
      if(a.op==="add"){need(roles.has(a.left)&&roles.has(a.right),"both original operands live "+c.name+" "+seen);roles.add(a.id);known.add(a.id);}
      if(a.op==="sum"){need(roles.has(a.input),"original sum operand live "+c.name+" "+seen);roles.add(a.id);known.add(a.id);}
      if(["grad","same_grad","clear","capture","forget"].includes(a.op))need(roles.has(a.target),"full target role exists "+c.name+" "+seen);
      if(a.op==="grad"&&a.expected!==null){if(a.native_new_generation_from)need(known.has(a.native_new_generation_from),"original retired token role "+c.name);roles.add(a.id);known.add(a.id);}
      if(a.op==="same_grad")need(roles.has(a.existing),"canonical wrapper remains held "+c.name);
      if(a.op==="backward"){need(roles.has(a.root)&&(a.seed===null||roles.has(a.seed))&&typeof a.retain_graph==="boolean","exact public57 operands "+c.name+" "+seen);if("native_status"in a){need(a.complete_Owner_rollback===true&&a.torch_exception==="RuntimeError","strict refusal and complete rollback plan "+c.name);refusals.push(a.native_status);}}
      if(a.expected){captures++;const e=a.expected;need(e.shape.reduce((p,x)=>p*x,1)===e.values.length&&typeof e.requires_grad==="boolean"&&e.values.every(Number.isFinite),"complete finite capture shape and values "+c.name+" "+seen);need(e.strides===null?e.values.length===0:e.strides.length===e.shape.length,"empty-only stride boundary "+c.name+" "+seen);}
      if(a.op==="close")for(const name of a.targets){need(roles.has(name),"complete released role "+c.name+" "+name);roles.delete(name);}
      if(a.op==="forget")roles.delete(a.target);
      seen++;
    }
    need(roles.size===0,"all case local roles released "+c.name);roleSummary.push({name:c.name,actions:seen});
  }
  need(actions===153&&captures===74,"153 actions and74 ordinary captures plus2 returned");
  eq(refusals,[5,2,5],"all three original native refusal codes");
  eq(fixture.native_final_audit.zero_live_kind_indices,[5,7,8,9],"scoped final live-kind census");
  need(fixture.native_final_audit.payload_bytes===96&&fixture.native_final_audit.storage_and_hold_counts_not_assumed_zero===true,"entire original stats without false Storage/Hold emptiness");
  need(F[A+"autograd-fixtures.json"]===F[R+"fixtures.json"],"same whole fixture in native and reference");
  includes(wire,["b\"HTOWNR01\"","b\"HTOWNS01\"","(13, handle, 0)","(57, roles[action[\"root\"]], seed, int(action[\"retain_graph\"]))","before == after","len(captures) == len(expected_raw_captures) == 76","every actual public token is released exactly once","only finite fixture-owned backward refusals","every actual frame has one complete fixture or lifetime interpretation"],"full original native transport and lifetime readback");
  includes(observe,["before == after","value = objects[action[\"target\"]].grad","result = root.backward(seed, retain_graph=action[\"retain_graph\"])","safe_collect_sent_one_frame","native_dtype_survives_Runtime"],"actual public API and lifecycle observer");
  const abi=JSON.parse(F[T+"current-ABI.json"]),oldABI=JSON.parse(input.complete_original_tensor_files["tools/public_tensor_frontend_v1/current-ABI.json"]);
  eq(abi.source,source,"ABI current source");eq(abi.Owner,owner,"ABI current Owner");
  need(abi.complete_selected_functions.length===92&&abi.complete_module_origins.length===29,"92 complete selected interfaces in29 modules");
  const functions=new Map(abi.complete_selected_functions.map(x=>[x.name,x]));
  need(functions.size===92,"unique complete native functions");
  for(const row of abi.complete_selected_functions){
    eq(U.identity(row.body),{bytes:row.bytes,sha256:row.sha256},"whole native body "+row.name);
    need(row.body.startsWith("fn "+row.name+"(")&&row.body.endsWith("end\n")&&!row.body.split("\n")[0].endsWith(" external()"),"complete native definition not external declaration "+row.name);
    const names=[...row.body.matchAll(/\{"function":"([A-Za-z0-9_]+)"\}/g)].map(x=>x[1]),first=[...new Set(names)];
    eq(first,row.callees,"all first-appearance callees "+row.name);
    const counts=first.map(n=>[n,names.filter(x=>x===n).length]);
    if(row.complete_callee_multiplicities)eq(counts,row.complete_callee_multiplicities,"all callee multiplicities "+row.name);
    need(abi.complete_module_origins.some(x=>x.path===row.module)&&Number.isInteger(row.offset)&&row.offset>=0,"fixed module and offset "+row.name);
  }
  for(const row of oldABI.complete_selected_functions){const newer=functions.get(row.name);need(newer&&newer.body===row.body&&newer.sha256===row.sha256&&newer.offset===row.offset&&newer.module===row.module,"entire original selected interface "+row.name);}
  eq(U.identity(abi.complete_support_module),owner,"complete current support module");
  need((abi.complete_support_module.match(/^fn [^\n]+ external\(\)$/gm)||[]).length===21,"all21 exact Owner imports");
  includes(functions.get("inspect_command").body,['g_eight:u64 = const() {"value":8}','g_arg:u64 = int.add.wrap(gc,g_eight)','m_sixteen:u64 = const() {"value":16}','m_at:u64 = int.add.wrap(mc,m_sixteen)'],"native original handle/mode field ordering");
  need(Object.keys(reference.complete_original_sources).length===8&&Object.keys(reference.complete_reference_files).length===5,"all exact original and new reference inputs");
  for(const[path,pin]of Object.entries(reference.complete_reference_files))eq(U.identity(F[path]),pin,"new complete reference source "+path);
  for(const[path,pin]of Object.entries(reference.complete_original_sources))eq(U.identity(input.complete_reference_source_inputs[path]),pin,"whole fixed original reference source "+path);
  eq(reference.fixture,U.identity(F[A+"autograd-fixtures.json"]),"same exact finite reference fixture");
  need(reference.allow_unverified_local===false&&reference.pinned_Torch.original_predicates===11&&reference.reference_execution.timeout_seconds===300&&reference.finite_population.captures===76,"unchanged full reference provenance and bounded process");
  const custody=input.complete_reference_source_inputs["tests/pinned_reference_custody.py"];
  includes(custody,["def supervise(supervisor,argv,directory,timeout,repository,bind):","def read(repository,directory,execution,report,bind,script_relative,allow=False):","intent['timeout_seconds']==300","process['stdout_EOF'] is True and process['stderr_EOF'] is True","if channel=='stderr':require(stream==b''","PurePosixPath(script_relative).with_name('run.py')","original_reference_script_bytes_verified=True"],"full original reference custody API");
  includes(F[R+"run.py"],["custodian.supervise(supervisor, argv, execution, 300, c.ROOT, reads.bind)","source = execution / \"runner.json\"","(execution / \"process.json\").open(\"xb\")","pure.read(actual, execution)","report[\"complete_supervisor_inputs\"] = reads.unchanged()"],"actual original parent supervision and complete readback");
  includes(F[R+"reference.py"],["helper.begin(C.ROOT, output, Path(__file__), False)","torch = scope[\"torch\"]","provenance = scope[\"PROVENANCE\"]","helper.finish_reference(state)","helper.finish_capture(state)","root.backward(gradient=seed, retain_graph=action[\"retain_graph\"])","before == after","objects[action[\"target\"]].grad = None"],"fixed reference actual math and lifecycle");
  includes(F[R+"read.py"],["custodian.read(c.ROOT, reference, execution, report, reads.bind,","len(qualification[\"original_checks\"]) == 11","report[\"captures\"] == original_captures","bytes(logical) == raw","data[\"physical_storage_identity\"]","complete_original_reference=report"],"independent full reference provenance and physical/logical observations");
  includes(F[A+"reference_stage.py"],["verifier.verify(prefix, args.wheel, args.copied_manifest)","while block := stream.read(1 << 20):","same_full_pip_report_copied_without_filtering_for_two_original_roles","\"build/pytorch-install.json\", \"build/pytorch-reference-support-install.json\"","native_executed=False, Torch_executed=False"],"same actual private wheel and full pip source stage");
  includes(F[A+"qualify.py"],["native_raw == reference_raw","actual[\"requires_grad\"] is wanted[\"requires_grad\"]","actual[\"strides\"] == wanted[\"strides\"]","received[\"complete_original_build_readback\"] == earlier[\"complete_original_build_readback\"]","c.decode(old_raw) == reference","original_reference_predicates=11","actual_native_sessions_received=12"],"complete actual source-owned native/reference join");
  const wf=result.complete_workflow_derivation,raw=F[".github/workflows/hia-public-tensor-autograd-frontend.yml"];
  need(raw===wf.complete_current&&wf.complete_new_step_count===57,"entire57-step workflow");
  need(wf.complete_original_steps.length===52&&wf.complete_unchanged_original_step_ordinals.length===46,"all52 originalsteps and46 exact whole steps");
  for(let i=0;i<52;i++){const a=wf.complete_original_steps[i],b=wf.complete_adapted_original_steps[i];need(a.ordinal===i+1&&b.ordinal===i+1,"ordered whole original workflow step "+(i+1));if(wf.complete_unchanged_original_step_ordinals.includes(i+1))need(a.raw===b.raw,"unchanged complete original compute step "+(i+1));}
  eq(wf.complete_unchanged_original_step_ordinals,Array.from({length:52},(_,i)=>i+1).filter(x=>![13,14,42,43,44,49].includes(x)),"only explicit source/install/baseline/archive derivations");
  need(Object.keys(wf.complete_source_pins).length===30,"30 complete workflow source pins");
  for(const[path,pin]of Object.entries(wf.complete_source_pins))eq(U.identity(F[path]),pin,"workflow whole source binding "+path);
  const header=raw.slice(0,raw.search(/^      -(?: name:|\n        name:)/m));
  need(!/\$\{\{\s*runner\./.test(header),"no invalid job-level runner context");
  includes(wf.complete_adapted_original_steps[12].raw,["ref: \u0024{{ github.sha }}","path: .tensor-source","/tests/public_tensor_autograd_reference_v1/"],"same exact source commit and reference checkout");
  includes(wf.complete_adapted_original_steps[13].raw,["/tests/pytorch_oracle.py","original_reference_pins =","public_tensor_autograd_frontend_v1/check.py"],"full original reference source admission");
  includes(raw,["--prefix \"\u0024RUNNER_TEMP/hia-dtype-properties-runtime/private-reference\"","-I -S -B","--reference-root","--reference \"\u0024RUNNER_TEMP/hia-public-tensor-autograd/reference\"","hia-public-tensor-autograd/reference-source"],"five real autograd/reference command stages");
  let inverse=raw;for(const e of [...wf.complete_edits].reverse()){need(inverse.slice(e.offset,e.offset+e.after.length)===e.after,"complete workflow inverse "+e.label);inverse=inverse.slice(0,e.offset)+e.before+inverse.slice(e.offset+e.after.length);}
  need(inverse===input.complete_parent_workflow,"whole original52-step workflow recovered");
  return {schema:"heptatorch.public.tensor-autograd-complete-source-review.v1",status:"PASS_FINITE_COMPLETE_SOURCE_INTERFACES_ONLY",
    checks:checks.length,complete_check_labels:checks,complete_production_identities:result.complete_file_identities,
    complete_native_interface_names:[...functions.keys()],complete_fixture_cases:roleSummary,
    complete_refusal_statuses:refusals,complete_source_derivation_count:Object.keys(ledger.complete_file_derivations).length,complete_coordinate_edits:edits,
    planned_native_sessions:12,planned_native_observer_processes:4,planned_reference_children:1,planned_workflow_steps:57,
    complete_unchanged_original_workflow_steps:wf.complete_unchanged_original_step_ordinals,
    whole_source_only:true,actual_Python_executed:false,actual_native_executed:false,actual_Torch_executed:false,
    actual_full_case_results_received:false,full_frontend_qualified:false,canonical_default_changed:false,global_coverage_counts_changed:false};
}
