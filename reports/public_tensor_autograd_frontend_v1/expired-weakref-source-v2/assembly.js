function buildMatmulCompleteAssembly(I,U){
 const T="tools/public_tensor_autograd_frontend_v1/",A="tests/public_tensor_autograd_frontend_v1/",R="tests/public_tensor_autograd_reference_v1/",W=".github/workflows/hia-public-tensor-autograd-frontend.yml";
 const parent=I.complete_parent_sources,files={...I.complete_staged_files},checks=[],sourceChanges=[];
 const same=(a,b)=>JSON.stringify(a)===JSON.stringify(b);
 function need(x,label){if(!x)throw Error(label);checks.push(label);}
 function delta(before,after,label){let a=0;while(a<before.length&&a<after.length&&before[a]===after[a])a++;let n=0;while(n<before.length-a&&n<after.length-a&&before[before.length-1-n]===after[after.length-1-n])n++;return{label,offset:a,before:before.slice(a,before.length-n),after:after.slice(a,after.length-n)};}
 function apply(raw,edits,inverse){for(const e of inverse?[...edits].reverse():edits){const before=inverse?e.after:e.before,after=inverse?e.before:e.after;need(raw.slice(e.offset,e.offset+before.length)===before,"exact coordinate "+e.label);raw=raw.slice(0,e.offset)+after+raw.slice(e.offset+before.length);}return raw;}
 const runtime=T+"package/heptatorch/tensors.py",profile=T+"package/heptatorch/profiles/tensor_f32_autograd_main3777_v1.json";
 const fixture=JSON.parse(files[A+"autograd-fixtures.json"]),oldFixture=JSON.parse(parent[A+"autograd-fixtures.json"]),n=I.counts;
 need(fixture.cases.length===n.cases&&fixture.cases.reduce((z,c)=>z+c.actions.length,0)===n.actions&&fixture.host_rejections.length===n.host_rejections,"entire fixture census from actual objects");
 need(same(fixture.cases.slice(0,oldFixture.cases.length),oldFixture.cases)&&same(fixture.host_rejections.slice(0,oldFixture.host_rejections.length),oldFixture.host_rejections),"all complete prior cases and boundaries exact");
 need(files[A+"autograd-fixtures.json"]===files[R+"fixtures.json"],"entire native/reference fixture identical");
 need(apply(parent[runtime],I.complete_Runtime_edits,false)===files[runtime]&&apply(files[runtime],I.complete_Runtime_edits,true)===parent[runtime],"whole current Runtime forward and reverse");
 const d=JSON.parse(parent[T+"source-derivations.json"]);
 for(const [path,row]of Object.entries(d.complete_file_derivations)){
  need(row.complete_current===parent[path]&&same(U.identity(row.complete_current),row.current_identity),"original complete derivation current matches parent "+path);
  if(files[path]!==row.complete_current){const added=path===runtime?I.complete_Runtime_edits:[delta(row.complete_current,files[path],"append exact matmul source "+path)];row.complete_edits.push(...added);row.complete_current=files[path];row.current_identity=U.identity(files[path]);}
  need(apply(row.complete_parent,row.complete_edits,false)===row.complete_current&&apply(row.complete_current,row.complete_edits,true)===row.complete_parent,"full inherited parent inverse "+path);
 }
 const helper=A+"ownership_controls.py";
 d.complete_file_derivations[helper]={complete_parent:"",complete_current:files[helper],complete_edits:[{label:"explicit non-native ownership/error-path fixture",offset:0,before:"",after:files[helper]}],parent_identity:U.identity(""),current_identity:U.identity(files[helper]),whole_inverse_equal:true};
 d.complete_current_profile=files[profile];
 const j=d.complete_journal_composition;
 for(const [name,b]of Object.entries(j.complete_runtime_branches)){
  need(apply(b.complete_parent,b.complete_edits,false)===parent[runtime],"journal branch reaches same published parent "+name);
  b.complete_edits.push(...I.complete_Runtime_edits);
  need(apply(b.complete_parent,b.complete_edits,false)===files[runtime]&&apply(files[runtime],b.complete_edits,true)===b.complete_parent,"both Runtime orders whole forward/reverse "+name);
 }
 for(const [name,rows]of Object.entries(j.complete_profile_branches)){
  need(rows.at(-1).after===parent[profile],"profile branch published parent "+name);
  rows.push({ordinal:rows.length,label:"add selected matmul ownership to same original profile",character_offset:0,before_byte_offset:0,before:parent[profile],after:files[profile],input:U.identity(parent[profile]),output:U.identity(files[profile])});
  let f=rows[0].before;for(const e of rows){need(f.slice(e.character_offset,e.character_offset+e.before.length)===e.before,"full profile forward "+name);f=f.slice(0,e.character_offset)+e.after+f.slice(e.character_offset+e.before.length);}need(f===files[profile],"profile branches reach current "+name);
  for(const e of [...rows].reverse()){need(f.slice(e.character_offset,e.character_offset+e.after.length)===e.after,"full profile inverse "+name);f=f.slice(0,e.character_offset)+e.before+f.slice(e.character_offset+e.after.length);}need(f===rows[0].before,"full original profile recovered "+name);
 }
 j.current_runtime=U.identity(files[runtime]);j.current_profile=U.identity(files[profile]);
 d.matmul_ownership_extension={schema:"heptatorch.public-tensor-selected-matmul-ownership-extension.v1",parent_runtime_publication:"ccec4745d5f0c92babe668187ea67cf3355d8475",complete_parent_runtime:parent[runtime],parent_runtime_identity:U.identity(parent[runtime]),complete_parent_fixture:parent[A+"autograd-fixtures.json"],parent_fixture_identity:U.identity(parent[A+"autograd-fixtures.json"]),complete_added_cases:I.complete_added_cases,complete_added_host_boundaries:I.complete_added_host_boundaries,complete_historical_case:fixture.matmul_extension.complete_historical_case,current_complete_ABI:U.identity(files[T+"current-ABI.json"]),complete_current_canonical_and_selected_paths_bound:true,original_HIA_and_Owner_unchanged:true,actual_runtime_execution:false};
 files[T+"source-derivations.json"]=JSON.stringify(d,null,2)+"\n";
 const c=JSON.parse(parent[T+"contract.json"]);
 const originalRuntimePlan=JSON.stringify(c.planned_complete_execution),originalLimits=JSON.stringify([c.unchanged_native_limits,c.unchanged_public_frame_limits,c.qualification_seconds,c.cleanup_seconds,c.environment,c.process_owner,c.native,c.source,c.Owner]);
 c.production_files[helper]=U.identity(files[helper]);
 for(const path of Object.keys(c.production_files))c.production_files[path]=U.identity(files[path]);
 for(const name of Object.keys(c.installed_package))c.installed_package[name]=U.identity(files[T+"package/"+name]);
 c.autograd_fixture=U.identity(files[A+"autograd-fixtures.json"]);c.reference_contract=U.identity(files[R+"source-contract.json"]);c.source_derivations=U.identity(files[T+"source-derivations.json"]);
 Object.assign(c.planned_finite_application,{autograd_cases_per_side:n.cases,fixture_actions_per_side:n.actions,public_captures_per_side:n.captures,native_validation_refusals_per_side:n.native_refusals,host_only_rejections_per_side:n.host_rejections,source_scope:"CPU F32 rank0..4 creation/add/sum/mul/relu and source-owned tracked public32 matmul, original public57/91/92/93; canonical and selected return contracts retained",appended_cases_per_side:n.cases-16,additional_matmul_wrong_seed_Owner_rollback_required:true,selected_same_handle_acquires_balanced_per_side:11,explicit_non_native_ownership_controls_per_side:10});
 Object.assign(c.planned_reference,{complete_cases:n.cases,complete_actions:n.actions,complete_captures:n.captures,actual_exception_classes:n.native_refusals.map(()=>"RuntimeError"),reference_contract:c.reference_contract});
 Object.assign(c.canonical_publication_scope,{normal_public1_add_sum_mul_relu_only:false,selected_matmul_DAG_getter_not_admitted:false,created_node_operations:[0,1,3,5,7,25],selected_matmul_operand_provenance:"created public1 leaves or prior tracked public32 results",selected_existing_wrapper_acquire_balanced_by_one_public41:true,canonical_existing_wrapper_never_balanced:true});
 c.matmul_ownership_extension={source_only:true,unchanged_parent_runtime_publication:"ccec4745d5f0c92babe668187ea67cf3355d8475",signed_zero_parent_publication:I.parent_publication,signed_zero_parent_ready:I.signed_zero_ready,complete_original_28_cases_preserved:true,additional_cases:4,additional_actions:113,additional_captures:62,additional_host_boundaries:6,selected_balancing_frames_per_side:11,native_commands:{matmul:32,retain_grad:93,grad:91,clear:92,balance_extra_acquire:41},held_gradients_survive_binding_clear:true,balanced_drop_does_not_unregister_live_wrapper:true,native_public_generation_verified:true,Runtime_close_uses_original_release_and_Owner_close:true,original_HIA_Owner_Session_and_journal_unchanged:true,explicit_non_native_ownership_fixture:{path:helper,identity:U.identity(files[helper]),cases:10,Runtime_or_Session_constructed:false,HIA_executed:false,native_executed:false,numerical_qualification:false},actual_native_or_Torch_execution:false};
 need(JSON.stringify(c.planned_complete_execution)===originalRuntimePlan&&JSON.stringify([c.unchanged_native_limits,c.unchanged_public_frame_limits,c.qualification_seconds,c.cleanup_seconds,c.environment,c.process_owner,c.native,c.source,c.Owner])===originalLimits,"all original process counts, source, image, Owner, limits unchanged");
 files[T+"contract.json"]=JSON.stringify(c,null,2)+"\n";
 const marker="      - name: Bind every autograd source",oldW=parent[W],at=oldW.indexOf(marker);need(at>=0&&oldW.indexOf(marker,at+1)<0,"one original autograd source step");
 const stepTail=oldW.slice(at+1),next=stepTail.search(/^      -(?: |$)/m);need(next>=0,"complete source step end");
 const oldStep=oldW.slice(at,at+1+next),lines=oldStep.split("\n"),lineIndex=lines.findIndex(s=>s.startsWith("          pins = "));
 need(lineIndex>=0&&lines.filter(s=>s.startsWith("          pins = ")).length===1,"one complete source pin map");
 const pins=JSON.parse(lines[lineIndex].slice("          pins = ".length));
 for(const [path,pin]of Object.entries(pins))need(same(U.identity(parent[path]),pin),"old actual workflow pin "+path);
 for(const path of Object.keys(pins))pins[path]=U.identity(files[path]);
 pins[helper]=U.identity(files[helper]);lines[lineIndex]="          pins = "+JSON.stringify(pins);
 const newStep=lines.join("\n");files[W]=oldW.slice(0,at)+newStep+oldW.slice(at+oldStep.length);
 const oldSteps=oldW.slice(oldW.indexOf("    steps:\n")).split(/(?=^      -(?: |$))/m),newSteps=files[W].slice(files[W].indexOf("    steps:\n")).split(/(?=^      -(?: |$))/m);
 need(oldSteps.length===58&&newSteps.length===58,"all original fifty-seven actual workflow steps");
 const changed=[];for(let k=0;k<oldSteps.length;k++)if(oldSteps[k]!==newSteps[k])changed.push(k);
 need(same(changed,[14]),"only original step14 source identities changed");
 for(const path of Object.keys(files)){const before=parent[path]??"",after=files[path];if(before!==after){const e=delta(before,after,"whole final production "+path);need(apply(before,[e],false)===after&&apply(after,[e],true)===before,"all final production forward/inverse "+path);sourceChanges.push({path,parent_identity:U.identity(before),current_identity:U.identity(after),complete_edit:e});}}
 return{schema:"heptatorch.public-tensor-matmul.complete-production-assembly.v1",parent_publication:I.parent_publication,complete_files:files,complete_changes:sourceChanges,counts:n,checks,source_only:true,Python_executed:false,HIA_executed:false,native_executed:false,Torch_executed:false,canonical_default_changed:false,global_coverage_counts_changed:false};
}