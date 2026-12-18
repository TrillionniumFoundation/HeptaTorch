function reviewRetainedNativeApplication(subject, completeParents, completeCurrent, retainedInputRaw, identity) {
  const checks=[], equal=(a,b)=>JSON.stringify(a)===JSON.stringify(b), ev=s=>new Function("return ("+s+"\n);")();
  function need(ok,label,details){if(!ok)throw Error("retained application review: "+label);checks.push({label,pass:true,...(details===undefined?{}:{details})});}
  function pin(raw,expected,label){need(typeof raw==="string"&&equal(identity(raw),{bytes:expected.bytes,sha256:expected.sha256}),label,{identity:expected});}
  const prefix="tests/rankn_explicit_retain_native3424_v1/",oldPrefix="tests/rankn_f32_dag22_native3424_v1/",wfPath=".github/workflows/hia-rankn-explicit-retain-native3424.yml";
  const parents={},current={};
  for(const row of subject.complete_parent_input_roster){
    const raw=completeParents[row.path];pin(raw,row,"complete immutable original input "+row.path);
    if(row.path.startsWith(oldPrefix)&&!["contract.json","source-provenance.json"].includes(row.path.slice(oldPrefix.length)))parents[row.path.slice(oldPrefix.length)]=raw;
  }
  for(const row of subject.complete_production_roster){pin(completeCurrent[row.path],row,"complete candidate input "+row.path);if(row.path.startsWith(prefix))current[row.path.slice(prefix.length)]=completeCurrent[row.path];}
  need(Object.keys(completeCurrent).length===24&&subject.complete_production_roster.length===24,"exact entire24 production population");
  need(Object.keys(parents).length===22,"entire original22 namespace inputs");
  pin(retainedInputRaw,subject.original_retained_input,"whole original retained input203392");
  need(current["retained-source-input.json"]===retainedInputRaw,"entire original retained execution input is copied verbatim");
  const parentProvenanceRaw=completeParents[oldPrefix+"source-provenance.json"],parentContractRaw=completeParents[oldPrefix+"contract.json"];
  const parentWF=subject.complete_parent_input_roster.find(r=>r.path.startsWith(".github/")).path,parentWorkflowRaw=completeParents[parentWF];
  const input={parents,parentPins:subject.complete_parent_pins,parentProvenanceRaw,parentContractRaw,parentWorkflowRaw,retainedInputRaw,code:subject.complete_generator_code,authored:subject.complete_authored_sources};
  const build=ev(subject.complete_application_builder)(input,identity);
  need(equal(Object.keys(build.complete_files).sort(),Object.keys(completeCurrent).sort()),"complete generator output path set");
  const generated=[];
  for(const path of Object.keys(completeCurrent)){
    need(build.complete_files[path]===completeCurrent[path],"complete generator output bytes "+path);
    generated.push({path,identity:identity(completeCurrent[path]),whole_bytes_equal:true});
  }
  const knownCore={
    "observer.py":{bytes:237456,sha256:"c2a26772eef000055bec6658ecd6b2c31b9c0617babf223ebddea912aa34a2e6"},
    "fixtures.json":{bytes:253274,sha256:"2025d1fea889dc08ada30f25c8a6d3427c4690a451def800f7ce562a956f28b5"},
    "cases.py":{bytes:28814,sha256:"f0da2802c9431232df4bd7cacd61a5eb9d12c711119a39cb7b8eb85353033178"},
    "torch_case.py":{bytes:18981,sha256:"aebbdc374eb5030fb687e5342000021ef3de0b350eddd74d112214746c5a5ffd"},
    "plan.py":{bytes:115130,sha256:"026e239c5d8d3009a16e511b97892ff27e1133e4ec837cde1d2ecaa852eb2bbf"}
  };
  for(const[name,id]of Object.entries(knownCore))pin(current[name],id,"whole published4756 core unchanged "+name);
  const prov=JSON.parse(current["source-provenance.json"]),contract=JSON.parse(current["contract.json"]),oldContract=JSON.parse(parentContractRaw);
  const wf=JSON.parse(completeCurrent[wfPath]),oldWF=JSON.parse(parentWorkflowRaw),source=JSON.parse(retainedInputRaw),fixture=JSON.parse(current["fixtures.json"]);
  need(equal(contract.source,{bytes:11231517,sha256:"a0eb42f72a0534fd5b64c8a8adc5b3618e5b21db13a100de6f03d66e9a121d94"})&&equal(contract.source,fixture.source)&&equal(contract.source,prov.source)&&equal(contract.source,source.source),"entire fixed a0eb source identity across all inputs");
  need(contract.native_gate.publication_commit==="cbf60a2142ccf4df53cd70bb7b18c9e419b4ffa0"&&contract.native_gate.source_publication_commit==="c5bc57e7899fb8042b5326f9e1acfa76d446209e"&&contract.native_gate.whole_source_publication_commit==="8ffa529d852dc652e76a7d6beb70858eb715bf0c","exact source/sourcegate/nativegate publications");
  for(const field of["native_gate","original69_ABI","reference","supervision_seconds","source_gate_timeout_seconds","archive","original_stage_inputs","producer_inputs"])need(equal(contract[field],oldContract[field]),"entire original fixed contract section unchanged "+field);
  need(Object.keys(contract.original_stage_inputs).length===17&&Object.keys(contract.producer_inputs).length===12,"all17 reference transport inputs and all12 native producer inputs");
  need(Object.keys(contract.local_inputs).length===22&&equal(Object.keys(contract.local_inputs).sort(),Object.keys(current).filter(n=>n!=="contract.json").sort()),"complete receiving22 input namespace plus contract");
  for(const[name,id]of Object.entries(contract.local_inputs))pin(current[name],id,"whole contract local input "+name);
  need(equal(contract.source_provenance,identity(current["source-provenance.json"])),"complete source provenance pin");
  function inverse(row,actual,label){
    let value=row.complete_original;const ledger=row.ledger;
    need(equal(identity(value),ledger.original),label+" original whole identity");
    for(const e of ledger.edits){
      need(typeof e.before==="string"&&e.before.length>0&&typeof e.after==="string"&&e.after.length>0&&value.indexOf(e.before)===e.at&&value.indexOf(e.before,e.at+1)===-1&&equal(identity(value),e.original),label+" complete forward context "+e.at);
      value=value.slice(0,e.at)+e.after+value.slice(e.at+e.before.length);
      need(equal(identity(value),e.current),label+" complete intermediate forward identity "+e.at);
    }
    need(value===actual&&equal(identity(value),ledger.current),label+" entire forward result");
    let global=value,position=value;
    for(const e of [...ledger.edits].reverse()){
      const at=global.indexOf(e.after);
      need(at>=0&&global.indexOf(e.after,at+1)===-1&&position.slice(e.at,e.at+e.after.length)===e.after,label+" independent inverse contexts "+e.at);
      global=global.slice(0,at)+e.before+global.slice(at+e.after.length);
      position=position.slice(0,e.at)+e.before+position.slice(e.at+e.after.length);
      need(equal(identity(global),e.original)&&equal(identity(position),e.original),label+" both complete inverse identities "+e.at);
    }
    need(global===position&&global===row.complete_original,label+" full global and coordinate inverse equality");
    return{label,file:row.file,original:ledger.original,current:ledger.current,edits:ledger.edits.length,whole_forward:true,whole_global_inverse:true,whole_coordinate_inverse:true};
  }
  const inverseProofs=[];
  need(prov.whole_source_derivations.length===16,"all16 whole final namespace derivations");
  for(const row of prov.whole_source_derivations){need(row.complete_original===parents[row.file],"derivation original equals entire published parent "+row.file);inverseProofs.push(inverse(row,current[row.file],"final production "+row.file));}
  for(const row of build.complete_common_pin_derivations)inverseProofs.push(inverse(row,row.current,"common pin "+row.file));
  for(const row of build.complete_linkage_derivations)inverseProofs.push(inverse(row,row.current,"source linkage "+row.file));
  inverseProofs.push(inverse(build.complete_contract_derivation,current["contract.json"],"complete contract"));
  inverseProofs.push(inverse(build.complete_workflow_derivation,completeCurrent[wfPath],"complete workflow"));
  need(inverseProofs.length===30,"all30 final/common/source-linkage/contract/workflow complete inverse transactions");
  function definitions(raw){
    const lines=raw.split("\n"),stack=[],out={};
    for(let i=0;i<lines.length;i++){
      const m=/^( *)(def|class) ([A-Za-z_]\w*)[(:]/.exec(lines[i]);if(!m)continue;
      const indentation=m[1].length;while(stack.length&&stack[stack.length-1].indent>=indentation)stack.pop();
      const name=stack.map(x=>x.name).concat(m[3]).join(".");
      let end=i+1;while(end<lines.length){const s=lines[end];if(s.trim()&&!s.trimStart().startsWith("#")&&s.match(/^ */)[0].length<=indentation)break;end++;}
      const body=lines.slice(i,end).join("\n").replace(/\s+$/,"");
      need(!Object.hasOwn(out,name),"unique complete textual Python definition "+name);
      out[name]={body,start_line:i+1,end_line:end};stack.push({name:m[3],indent:indentation});
    }return out;
  }
  const protectedProofs=[];
  for(const row of prov.protected_original_definitions){
    const old=definitions(parents[row.original_file]),fresh=definitions(current[row.file]);
    for(const name of row.names){
      need(old[name]&&fresh[name]&&old[name].body===fresh[name].body,"complete original definition unchanged "+row.file+":"+name);
      protectedProofs.push({file:row.file,name,identity:identity(old[name].body),original_start_line:old[name].start_line,current_start_line:fresh[name].start_line,whole_definition_bytes_equal:true});
    }
  }
  need(protectedProofs.length===85,"all85 complete original definitions retained");
  for(const name of["failure.py","archive.py","complete-cold-reader.py","cold-reader-edits.json"])need(current[name]===parents[name],"entire original file unchanged "+name);
  need(equal(prov.unchanged_entire_original_files,["failure.py","archive.py","complete-cold-reader.py","cold-reader-edits.json"]),"exact4 whole-file unchanged census");
  need(current["observer.py"].startsWith(parents["observer.py"]),"entire original Memory/source-ABI file prefix unchanged");
  need(equal(prov.complete_original69_ABI,JSON.parse(parentProvenanceRaw).complete_original69_ABI),"entire original69 ABI body map unchanged");
  const item=fixture.cases[0],original=source.complete_fixtures.cases[0],plan=item.plan;
  need(fixture.cases.length===1&&equal(fixture.runnable_fixture_indices,[0])&&equal(fixture.defined_original_fixture_indices,[0,1])&&equal(source.runnable_fixture_indices,[0]),"exact one runnable retained fixture, original rank2 stays excluded");
  need(equal(item.recipe,original.case)&&equal(item.reference,original.reference)&&equal(item.expected_gradient_cycles,original.expected_gradient_cycles),"all original complete literal input, math and3cycle expectations unchanged");
  need(equal(fixture.excluded_original_fixture.case,source.complete_fixtures.cases[1].case),"complete blocked original case retained unchanged");
  const events=plan.complete_noninitial_event_templates,observations=plan.complete_tensor_observation_templates,releases=plan.complete_public_release_templates;
  need(events.length===349&&events.every((e,i)=>e.ordinal===i&&e.complete_words.length===8),"all349 ordered exact8word event templates");
  need(observations.length===157&&observations.every((e,i)=>e.ordinal===i),"all157 ordered complete observation templates");
  need(events.filter(e=>e.expected_status!==0).length===28&&observations.filter(e=>e.kind==="public").length===96&&observations.filter(e=>e.kind==="direct").length===61,"complete28 refusals96public61direct observations");
  need(releases.length===27&&new Set(releases.map(e=>e.role)).size===26&&releases.filter(e=>e.remaining_references>0).length===1,"27 original releases26 handles and one duplicate acquisition");
  need(equal(item.recipe.expected_backward_retention,[1,1,0])&&equal(item.recipe.retain_nonleaf_names,["m","y","third"]),"3 exact backward retention rounds and3 nonleaf setters");
  const per={public_frames:350,public_commands:349,refusals:28,owner_observations:406,tensors:157};
  need(equal(contract.planned_population.per_cold,per)&&Object.entries(per).every(([k,v])=>plan[k]===v),"complete per-cold populations and349+initialize+2each refusal Owner accounting");
  need(contract.planned_population.native_processes===2&&contract.planned_population.reference_trajectories===1&&contract.planned_population.reference_supervised_numerical_processes===1&&contract.planned_population.public_frames===700&&contract.planned_population.whole_owner_reads===812&&contract.planned_population.complete_tensor_comparisons===314,"2 native processes1 Torch process and700/812/314 complete populations");
  need(contract.planned_population.actual_refusals_if_all_cases_pass===56&&contract.planned_population.native_stale_handle_protocol_refusals===52&&contract.planned_population.semantic_reference_exceptions===2,"all52 native stale-handle events and2 semantic Torch errors retained");
  need(plan.native_growth_retry_count_not_assumed===true&&contract.scope.actual_growth_transitions_recorded_without_VM_count_gate===true,"actual growth is observed without assuming VM retries");
  const native=current["native.py"],pure=current["replay.py"],cold=current["cold_binding.py"],check=current["check.py"],lineage=current["fixture_lineage.py"],run=current["run.py"],qualify=current["qualify.py"],reference=current["reference.py"],cases=current["cases.py"],torch=current["torch_case.py"];
  const actualModuleNames=["cases.py","fixture_lineage.py","observer.py","failure.py"];
  for(const name of actualModuleNames)need(native.includes('G.local("'+name+'")')&&pure.includes('G.local("'+name+'")'),"native/pure load complete actual pinned module "+name);
  for(const[name,raw]of[["native.py",native],["replay.py",pure],["cold_binding.py",cold]]){
    need(raw.includes("lineage.validate_retained_protocol_source(")&&!raw.includes("validate_legacy_protocol_source")&&!raw.includes("validate_created_leaf_protocol_source")&&!raw.includes("cases.validate_retained_protocol_source"),"no dangling old/new cases source API "+name);
  }
  need(native.includes("lineage=lineage_code")&&pure.includes("lineage=lineage_code")&&cold.includes("complete_retained_lineage_code=lineage_code"),"actual whole lineage CodeType custody in producer/reader/binding");
  need(check.includes("evidence = lineage.source_input(evidence_raw)")&&check.includes("lineage.retained_codec_controls(memory.Memory)")&&check.includes("lineage.verify(fixture_raw, fixture, provenance, plan, evidence)"),"all source-only lineage APIs correctly loaded before use");
  need(check.includes("== (4, 7, 6, 6)")&&check.includes("bounded_controls = controls(qualify)"),"new exact count/flag controls alongside original transport14field controls");
  need(lineage.includes('len(matches) == 1 and matches[0].group() == body and matches[0].start() == row["offset"]')&&lineage.includes("identity(source) == SOURCE")&&lineage.includes("len(result) == 9"),"future whole native-source validator preserves complete9 body offsets and whole identity");
  const countBodies=source.complete_public_count_original_functions.map(row=>{pin(row.body,row.identity,"complete fixed original count contract "+row.name);return{name:row.name,offset:row.offset,identity:row.identity,complete_callees:row.callees};});
  need(countBodies.length===9&&new Set(countBodies.map(r=>r.name)).size===9,"all9 original count/getter/publish contracts, without claiming fresh whole-HIA execution");
  need(native.includes('record["owner_observations"] == trajectory["public_frames"] + 2 * trajectory["rollback_frames"]')&&native.includes('sum(row["frames"] for row in result["cases"]) == 700')&&native.includes('sum(row["owner_observations"] for row in result["cases"]) == 812'),"actual process counts derived from every executed public/rollback read");
  need(pure.includes("observed = cases.execute(replay, item)")&&pure.includes("replay.finish()")&&pure.includes("expected_retained")&&pure.includes('report["complete_retained_original_contract_source"] == expected_retained'),"entire raw replay and all retained source receipts consumed");
  need(qualify.includes('pure["trajectories"][1 + index]')&&qualify.includes("tensors == 314 and frames == 700 and refusals == 56 and len(states) == 406")&&qualify.includes("before == after and G.identity(before)"),"all paired complete native Owner bytes and314 tensor comparisons");
  need(reference.includes('len(result["trajectories"]) == 1')&&reference.includes("== 157")&&reference.includes("actual_semantic == 2 and actual_wire == 0"),"actual reference has one trajectory157 observations and2 recorded semantic exceptions");
  need(cases.includes("retained_capture")&&!cases.includes("run.observe(")&&torch.includes("actual_all_target_gradients_before=before, actual_all_target_gradients_after=after")&&torch.includes("actual_all_target_bindings_unchanged=before == after"),"special retained capture and all6 actual Torch failure side effects retained");
  need(torch.includes('event["actual_all_target_bindings_unchanged"]')||torch.includes('actual["actual_all_target_bindings_unchanged"]')||torch.includes('row["actual_all_target_bindings_unchanged"]'),"strict Torch failure binding equality is consumed, never cleaned up to force a pass");
  need(run.includes("reference_execution, 300, G.ROOT, reads.bind")&&run.includes('str(output / "native")], 1800)')&&run.includes('str(output / "pure")], 900)')&&run.includes('str(output / "qualification")], 900)'),"original300/1800/900/900 actual process limits");
  need(run.includes("helper.supervise(supervisor, argv")&&run.includes("private_after = environment_inventory(private")&&run.includes('result["actual_process_receipts"]'),"whole private-wheel process custody and failed stage receipts retained");
  for(const[name,raw]of Object.entries(current))if(name.endsWith(".py")&&raw.includes("COMMON_SHA = "))need(raw.includes('COMMON_SHA = "'+identity(current["common.py"]).sha256+'"'),"whole common pin "+name);
  const steps=wf.jobs.native.steps,oldSteps=oldWF.jobs.native.steps,preserved=[1,2,4,8,9,10,11,12,14,15,16,17];
  need(steps.length===21&&wf.jobs.native["timeout-minutes"]===360&&equal(wf.permissions,oldWF.permissions)&&wf.permissions.contents==="read"&&wf.concurrency["cancel-in-progress"]===false,"original21 workflow steps360min/read-only permissions/no cancellation change");
  for(const i of preserved)need(equal(steps[i],oldSteps[i]),"whole original native producer/custody step "+i,{name:steps[i].name});
  need(steps[3].with.ref===oldSteps[3].with.ref&&steps[3].with["sparse-checkout"]===oldSteps[3].with["sparse-checkout"],"all17 fixed reference checkout sources unchanged");
  const pinLine=steps[5].run.match(/^expected = (.+)$/m);need(pinLine!==null,"whole receiving expected input table");
  const receiving=JSON.parse(pinLine[1]),expectedReceiving={};
  for(const[name,raw]of Object.entries(current))expectedReceiving[prefix+name]=identity(raw);
  expectedReceiving["tools/current_runtime/current_f32_small_reduce_validation_v1/common.py"]={bytes:9237,sha256:"ba93d9bf7b6fb2699dd38bc47403186ea6221f7a33d23a5f424e2d2069fd2188"};
  need(equal(receiving,expectedReceiving)&&Object.keys(receiving).length===24,"all23 application whole files plus original custody source bound by workflow");
  need(steps[6].run.includes(prefix+"stage.py")&&(steps[7].run.includes('here = staged / "tests/rankn_explicit_retain_native3424_v1"')&&steps[7].run.includes('str(here / "check.py")'))&&steps[13].run.includes(prefix+"run.py")&&steps[18].run.includes(prefix+"archive.py"),"exact new stage/source/application/archive executable paths");
  need(steps[7].run.includes('"timeout_seconds":900')||steps[7].run.includes(", 900")||steps[7].run.includes(",900"),"original900-second supervised source admission");
  need(steps[18].if===oldSteps[18].if&&steps[19].if===oldSteps[19].if&&steps[20].if===oldSteps[20].if,"all always-attempt failure archival and official artifact custody conditions");
  need(equal(wf.on.push.paths,[prefix+"**",wfPath]),"new explicit retained namespace-only push trigger");
  need(contract.candidate_native===null&&contract.actual_native_run===null&&contract.actual_reference_run===null&&contract.qualification==="HOLD"&&contract.runtime_qualified===false&&contract.current_execution.native_application_executed===false&&contract.current_execution.Torch_executed===false,"all actual native/reference identities remain unset and qualification HOLD");
  return{schema:"heptatorch3424.explicit-retain-native-complete-source-review.v1",status:"PASS_COMPLETE_SOURCE_CONSTRUCTION_AND_APPLICATION_WIRING",source:contract.source,production_files:generated,whole_production_file_bytes:generated.reduce((n,r)=>n+r.identity.bytes,0),complete_checks:checks,complete_whole_inverse_proofs:inverseProofs,complete_original_definition_proofs:protectedProofs,complete_original_count_contracts:countBodies,complete_preserved_producer_steps:preserved.map(i=>({index:i,name:steps[i].name,whole_step_unchanged:true})),complete_workflow_receiving_pins:receiving,complete_event_plan:plan,complete_declared_population:contract.planned_population,complete_original_budget_sections:{native_gate:contract.native_gate,supervision_seconds:contract.supervision_seconds,source_gate_timeout_seconds:contract.source_gate_timeout_seconds},complete_review_scope:{whole_generator_replayed:true,all24_candidate_bytes_equal:true,all30_inverse_ledgers_replayed:true,complete_original_definitions_textually_equal:85,Python_AST_and_compilation_pending_original_CI:true,HIA_whole_source_not_reloaded_for_this_application_review:true,old69ABI_and9_contract_source_bytes_bound_with_future_full_cold_validation:true,ordinary_native22_files_untouched:true,five_published_core_files_unchanged:true,actual_own_child_protocol_and_full_Owner_only:true,source_model_success_not_transferred:true},Python_executed:false,HIA_VM_executed:false,compiler_executed:false,native_executed:false,Torch_executed:false,qualification:"HOLD"};
}