function generateStep64_3884SourcePublication(input,identity) {
  const checks=[],need=(x,m)=>{checks.push({check:m,pass:!!x});if(!x)throw Error(m);},pin=r=>({bytes:r.bytes,sha256:r.sha256}),same=(a,b)=>JSON.stringify(a)===JSON.stringify(b),json=o=>JSON.stringify(o,null,2)+"\n";
  const N="tools/current_runtime/main3884_step64_source_v1",P="tools/current_runtime/main3884_step64_preflight_v1",W=".github/workflows/hia-main3884-step64-source-preflight.yml";
  const facts=input.actual_source_counts,source=facts.source,originals=input.original_preflight;
  need(facts.functions===3884&&facts.units===63&&facts.defined_functions===3912&&facts.exports===3895&&facts.imports===6040&&facts.calls===43559&&facts.external_calls===40265&&facts.old_global_prediction_accepted===false,"exact completed source counts; strict old global refusal");
  for(const[name,row]of Object.entries(originals))need(same(identity(row.raw),row.identity),"whole original preflight "+name);
  const beforeManifest=JSON.parse(originals["input-pins.json"].raw),beforeWorkflow=JSON.parse(originals["workflow.json"].raw);
  const base=input.base_production,byPath=Object.fromEntries(base.map(r=>[r.path,r]));
  need(base.length===110&&Object.keys(byPath).length===110&&base.every(r=>r.path.startsWith(N+"/")&&/^[0-9a-f]{40}$/.test(r.blob_sha)),"complete110 frozen production rows");
  need(base.filter(r=>r.path.includes("/units/")).length===63,"all63 frozen source modules");
  const files={},derived=[],add=(path,raw)=>{need(!(path in files),"unique generated path");files[path]=raw;};
  const originalCases={};
  for(const name of ["f32","f64"]){
    const row=input.boundary_cases[name],value=JSON.parse(row.raw);
    need(same(identity(row.raw),row.identity),"whole original "+name+"16 case object");
    need(value.cases.length===16&&value.expected_case_count===16&&value.expected_cycle_count===128&&value.expected_snapshot_count===3168&&value.public_tensor_fields.length===12&&value.original_tensor_fields.length===14,"original "+name+" population and full fields");
    need(value.comparison.f32_tolerance===0&&value.comparison.f64_tolerance===0&&value.comparison.signed_zero_exact===true,"original zero tolerances and signed zero");
    originalCases[name]={source:row.identity,case_count:16,cycles:128,snapshots:3168,public_fields:value.public_tensor_fields,archived_fields:value.original_tensor_fields,original_options_wire:value.options_wire,whole_case_objects_changed:false,reference_report_received:false,new_native_execution:false,new_native_image:null};
  }
  const oracle=JSON.parse(input.oracle_original_report.raw);
  need(same(identity(input.oracle_original_report.raw),input.oracle_original_report.identity)&&oracle.status==="PASS_SOURCE_REFERENCE_ONLY"&&oracle.named_fixture_cases.length===60,"root independent60 manual word fixtures preserved");
  const scope={schema:"heptatorch.main3884-step64.fixed-source-fixtures.v1",source,source_namespace:N,donor_publication:input.donor_publication,original_boundary_cases:originalCases,root_independent_reference:{ready:input.oracle_ready,complete_review:input.oracle_original_report.identity,source_model_only:true,manual_cases:60,outer_original_state_admission_evaluated:false},parent3870_fixtures:base.filter(r=>r.path.includes("/fixtures/parent3870/")).map(r=>({path:r.path,...pin(r),blob_sha:r.blob_sha,whole_original_bytes:true})),new_protocol:"HTOPT067",legacy_protocols_64_65_66_unchanged:true,old_Adam16_gate_changed:false,old48_8_cases_changed:false,old_four_platform_ULP_differences_changed:false,new_F32_harness_magic_requires_explicit_adapter:true,new_F64_harness_source_and_image_binding_pending:true,Python_executed:false,HIA_executed:false,native_executed:false,Torch_executed:false,qualification:"HOLD"};
  add(N+"/fixtures/source-scope.json",json(scope));
  add(N+"/README.md","# Current3884 floating step-word source\n\nThis independent source extends fixed3870 a7f0b9c2bb670dd1cf950f880b58a8c6c8d1d1b0df16637b41a1f19a6289635d using fourteen complete HTOPT067 donor bodies from b9fce978e015a616e846d98bddafaba52b2df14b. Only entry and frame_valid change; their complete old bodies survive under explicit aliases. The other3868 bodies and every original ABI are unchanged. Protocols064/065/066 remain intact.\n\nThe whole source is12706504 bytes/d6dd286c47414d25e48b042fd69e1fe8ffcb1806d72fe0a1640e119c21b842d6:3884 core functions,61 core units plus original RNG/Owner,3912 scoped definitions,3895 exports,6040 imports,43559 calls and40265 external calls. All63 units were fully read back and reparsed once. The original65/3600/1000 packing,64-object/256-signature and1MiB source/object bounds remain. The strict old40265<32768 prediction is false. Actual object size, stack and ELF checks still require a new native build; no current native image or numerical qualification exists.\n\nOwner26483/09274 and RNG23515/7c329 are unchanged, including all21 Owner imports. Raw facts.json and sorted JSON identities are separate. The actual increment is F32 add-one then exact widening, or F64 add-one, before updated-word validation. No unsigned-integer conversion truncates the step. Stagnation and ties-even at2^24/2^53 remain actual floating behavior; the normal subsequent write retains the original version increment. Helper acceptance of old negative zero after+1 is separate from outer admission; -1 updates to zero and is refused. Fractional, negative, NaN and infinity domains remain explicit. Existing log/exp powers and four historical1ULP differences retain their limitations.\n\nRun CPython3.12 with -I -S -B:\n\n    python3.12 -I -S -B tools/current_runtime/main3884_step64_source_v1/prepare.py --producer-root \"$GITHUB_WORKSPACE\" --output \"$RUNNER_TEMP/main3884-source\"\n\nThis validates the complete closed package and five-part3870 parent, replays full donor/dispatcher edits and both inverses, checks complete structural/SSA/call ABI and facts, reproduces63 frozen units, and invokes the unchanged original portable builder with --check-only. No compiler/linker/HIA/native child starts. Original full reports and ordered lossless UTF8 parts<=900000B remain; complete input and unit custody is checked again. Failures inside the fresh output scope retain their traceback. Argument/package failures before output creation are not falsely described as saved runtime evidence.\n\nThe original F32-step16 and F64-step16 case objects are copied intact:each128 cycles/3168 planned snapshots,12 public fields,14 archived reference fields,zero tolerances and exact signed zero. These are plans, not current observations. F32 metadata still records HTOPT065; a future HTOPT067 adapter must explicitly bind that change. Parent3870 fixtures preserve original48/8 and426 option/domain material plus fixed Torch source and four historical differences. Root's60-word exact BigInt model is source-reference evidence, not actual Torch/outer admission. Historical image/reference identities are not current3884 qualification.\n\nThe independent source-preflight workflow grants source-only status. New native, Torch, application and object/stack results remain unknown. Existing c55d/3870 qualifications are not transferred.\n");
  const productionWithoutLock=[...base.map(r=>({path:r.path,...pin(r)})),...Object.entries(files).map(([path,raw])=>({path,...identity(raw)}))].sort((a,b)=>a.path.localeCompare(b.path));
  const lock={schema:"heptatorch.main3884-step64.source-lock.v1",parent:input.parent,source,functions:3884,units:63,Owner_source:input.Owner_source,RNG_source:input.RNG_source,donor_publication:input.donor_publication,parent_publication:input.parent_publication,complete_original_case_objects_unchanged:true,files:Object.fromEntries(productionWithoutLock.map(r=>[r.path.slice(N.length+1),pin(r)])),current_facts_raw:input.current_facts_raw,current_facts_canonical:input.current_facts_canonical,old_global_prediction_accepted:false,original_native_limits:facts.limits,original_packing_limits:facts.packing_limits,Python_executed:false,native_executed:false,Torch_executed:false,native_image:null,qualification:"HOLD"};
  add(N+"/source-lock.json",json(lock));
  const sourceRows=[...productionWithoutLock,{path:N+"/source-lock.json",...identity(files[N+"/source-lock.json"])}],parents=input.parent_parts.map(r=>({path:r.path,...pin(r)}));
  const inputs=Object.fromEntries([...sourceRows,...parents].map(r=>[r.path,pin(r)])),count=Object.keys(inputs).length,bytes=Object.values(inputs).reduce((s,r)=>s+r.bytes,0);
  need(count===sourceRows.length+parents.length&&parents.length===5,"exact source and five parent inputs");
  const manifest={...beforeManifest,schema:"heptatorch.main3884-step64.source-preflight.inputs.v1",parent_publication:input.parent_publication,source,functions:3884,source_namespace:N,inputs,complete_inputs:count,input_bytes:bytes,Python_source_count:Object.keys(inputs).filter(x=>x.endsWith(".py")).length,source_prediction_external_calls:40265,current_facts_raw:input.current_facts_raw,current_facts_canonical:input.current_facts_canonical};
  need(manifest.source_publication===null&&manifest.actual_native_image===null&&manifest.native_executed===false&&same(manifest.limits,beforeManifest.limits),"no unexecuted qualification or transport-limit change");
  add(P+"/input-pins.json",json(manifest));

  let verify=originals["verify.py"].raw;const editRows=[];
  function edit(a,b,count){
    need(a!==b&&verify.split(a).length-1===count,"exact source edit population "+editRows.length);
    const before=verify,positions=[];for(let p=verify.indexOf(a);p>=0;p=verify.indexOf(a,p+a.length))positions.push(p);
    verify=verify.split(a).join(b);need(verify.split(b).join(a)===before,"whole preflight global inverse");
    const aps=positions.map((p,i)=>p+i*(b.length-a.length));let out="",cur=0;
    for(const p of aps){need(verify.slice(p,p+b.length)===b,"exact inverse range");out+=verify.slice(cur,p)+a;cur=p+b.length;}out+=verify.slice(cur);
    need(out===before,"whole preflight coordinate inverse");
    editRows.push({ordinal:editRows.length,before:a,after:b,count,before_offsets:positions,after_offsets:aps,before_source:identity(before),after_source:identity(verify),global_inverse:true,coordinate_inverse:true});
  }
  edit(verify.split("\n").find(x=>x.startsWith("MANIFEST_PIN = ")),"MANIFEST_PIN = "+JSON.stringify(identity(files[P+"/input-pins.json"])),1);
  for(const[a,b,n]of[
    ["main3870_wide_adam_preflight_v1","main3884_step64_preflight_v1",1],
    ["main3870_wide_adam_source_v1","main3884_step64_source_v1",1],
    ['manifest["complete_inputs"] == 107','manifest["complete_inputs"] == '+count,1],
    ['manifest["input_bytes"] == 51207501','manifest["input_bytes"] == '+bytes,1],
    ["PASS_WIDE_ADAM3870_CPYTHON_SOURCE_AND63_CHECK_ONLY","PASS_STEP_WORD3884_CPYTHON_SOURCE_AND63_CHECK_ONLY",1],
    ["PASS_COMPLETE_3870_WIDE_ADAM_CPYTHON_SOURCE_ONLY","PASS_COMPLETE_3884_STEP64_CPYTHON_SOURCE_ONLY",1],
    ['admission["parent_functions"] == 3777 and admission["unchanged_parent_functions"] == 3757','admission["parent_functions"] == 3870 and admission["unchanged_parent_functions"] == 3868',1],
    ['len(admission["changed_parent_functions"]) == 20 and len(admission["added_functions"]) == 93','admission["changed_parent_functions"] == ["entry", "frame_valid"] and len(admission["added_functions"]) == 14\n         and admission["complete_current_facts_recomputed"] is True\n         and admission["current_facts_raw"] == manifest["current_facts_raw"]\n         and admission["current_facts_canonical"] == manifest["current_facts_canonical"]',1],
    ['len(admission["complete_original_source_and_SSA_checks"]) == 3898','len(admission["complete_original_source_and_SSA_checks"]) == 3912',1],
    ['len(admission["complete_scoped_calls"]) == 3898','len(admission["complete_scoped_calls"]) == 3912',1],
    ['sum(row["calls"] for row in admission["complete_scoped_calls"]) == 43366','sum(row["calls"] for row in admission["complete_scoped_calls"]) == 43559',1],
    ['len(composition["stages"]) == 6','len(composition["stages"]) == 1\n         and composition["complete_body_derivations"] == admission["complete_original_donor_derivations"]\n         and len(composition["complete_body_derivations"]) == 16',1],
    ['report["blocks"] == 42163','report["blocks"] == 42368',1],
    ['report["instructions"] == 177871','report["instructions"] == 178708',1],
    ['report["global_exports"] == 3881','report["global_exports"] == 3895',1],
    ['partition["complete_source_call_sites"] == 43366','partition["complete_source_call_sites"] == 43559',1],
    ['partition["predicted_external_source_call_sites"] == 39504','partition["predicted_external_source_call_sites"] == 40265',1],
    ['complete_fixed_inputs=107','complete_fixed_inputs='+count,1],
    ["actual_six_stage_composition_executed","actual_step_word_composition_executed",1],
    ["actual six-stage3870 body population","actual two-dispatcher fourteen-addition body population",1],
    ["all six actual complete forward and inverse transactions","the complete actual forward and inverse transaction",1]
  ])edit(a,b,n);
  for(const[a,b]of[
    ["main3870-wide-adam-source-preflight","main3884-step64-source-preflight"],
    ["source-only main3870 preflight","source-only main3884 preflight"],
    ["main3870 source preflight:","main3884 source preflight:"],
    ["heptatorch.main3870.","heptatorch.main3884."],["MAIN3870","MAIN3884"],
    ['["functions"] == 3870','["functions"] == 3884'],
    ["functions=3870","functions=3884"],
    ['["complete_core_bodies_matched"] == 3870','["complete_core_bodies_matched"] == 3884']
  ]){const n=verify.split(a).length-1;need(n>0,"required replacement "+a);edit(a,b,n);}
  add(P+"/verify.py",verify);
  let inv=verify;for(const r of editRows.slice().reverse())inv=inv.split(r.after).join(r.before);need(inv===originals["verify.py"].raw,"whole original verify inverse");
  derived.push({path:P+"/verify.py",complete_before:originals["verify.py"].raw,complete_after:verify,before:identity(originals["verify.py"].raw),after:identity(verify),edits:editRows,whole_inverse:true});

  const wf=JSON.parse(originals["workflow.json"].raw),job=wf.jobs.source_preflight,steps=job.steps,beforeSteps=JSON.parse(JSON.stringify(steps));
  need(steps.length===7&&job["timeout-minutes"]===30&&wf.permissions.contents==="read","exact original seven-step workflow and deadline");
  wf.name="HIA current3884 floating step-word complete CPython source preflight";
  wf.on.push.paths=[N+"/**",P+"/**",W];
  steps[0].name="Checkout exact current3884 source and original3870 five-part parent";
  steps[0].with["sparse-checkout"]=[...Object.keys(inputs),P+"/verify.py",P+"/input-pins.json"].map(p=>"/"+p).join("\n");
  steps[1].name="Verify exact source preflight controller and all"+count+" complete inputs";
  const oldExpected=steps[1].run.split("\n").find(x=>x.startsWith("expected = "));
  steps[1].run=steps[1].run.replace(oldExpected,"expected = "+JSON.stringify({[P+"/verify.py"]:identity(verify),[P+"/input-pins.json"]:identity(files[P+"/input-pins.json"])}));
  steps[2].name="Execute complete scalar67 composition63-unit partition and original check-only";
  for(const step of steps)if(typeof step.run==="string")step.run=step.run.replaceAll("main3870_wide_adam_preflight_v1","main3884_step64_preflight_v1").replaceAll("main3870_wide_adam_source_v1","main3884_step64_source_v1").replaceAll("hia-main3870-wide-adam-source-preflight","hia-main3884-step64-source-preflight").replaceAll("MAIN3870","MAIN3884");
  const expression=key=>String.fromCharCode(36)+"{{ "+key+" }}";
  steps[5].with.name="step-word3884-source-preflight-"+expression("github.run_id")+"-"+expression("github.run_attempt");
  steps[5].with.path=expression("runner.temp")+"/hia-main3884-step64-source-preflight/";
  for(let i=0;i<steps.length;i++){
    need(steps[i].if===beforeSteps[i].if&&steps[i].uses===beforeSteps[i].uses&&steps[i].shell===beforeSteps[i].shell,"original step condition action shell "+i);
    if(i===0)need(steps[i].with["persist-credentials"]===false&&steps[i].with.ref===beforeSteps[i].with.ref&&steps[i].with["fetch-depth"]===1,"original checkout trust boundary");
  }
  need(same(steps[6].env,beforeSteps[6].env)&&!job.env,"artifact environment remains step scoped");
  need(steps[5].with["include-hidden-files"]===true&&steps[5].with["if-no-files-found"]==="error"&&steps[5].if===beforeSteps[5].if,"whole always artifact and failures retained");
  need(!JSON.stringify(wf).includes("main3870_wide_adam_preflight_v1")&&!JSON.stringify(wf).includes("native_build.py"),"new source-only CLI no native controller");
  add(W,json(wf));
  derived.push({path:W,complete_before:originals["workflow.json"].raw,complete_after:files[W],before:identity(originals["workflow.json"].raw),after:identity(files[W]),steps:steps.map((step,i)=>({ordinal:i,complete_before:beforeSteps[i],complete_after:step})),complete_original_workflow_value:beforeWorkflow,complete_current_workflow_value:wf});
  need(same(JSON.parse(files[P+"/input-pins.json"]).limits,beforeManifest.limits),"all original report byte and encoded limits unchanged");
  return{schema:"heptatorch.main3884-step64.source-publication-generation.v1",status:"PASS_COMPLETE_SOURCE_PUBLICATION_GENERATION_ONLY",files,complete_derivations:derived,complete_source_lock:lock,complete_input_manifest:manifest,source_production_count:sourceRows.length,all_input_count:count,all_input_bytes:bytes,Python_sources:manifest.Python_source_count,checks,check_count:checks.length,Python_executed:false,native_executed:false,Torch_executed:false,current_native_image:null,qualification:"HOLD"};
}