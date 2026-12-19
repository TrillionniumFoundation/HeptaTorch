async function replayAdamNative16Ready(ready,fetchRaw,U){
 const cache=new Map(),received=[],checks=[],id=s=>U.identity(s),eq=(a,b)=>JSON.stringify(a)===JSON.stringify(b),need=(v,m)=>{if(!v)throw new Error(m);checks.push({label:m,pass:true});};
 async function get(row){
  const sha=row.blob_sha||row.blob;need(typeof sha==="string"&&/^[0-9a-f]{40}$/.test(sha),"exact immutable blob locator");
  if(cache.has(sha)){const raw=cache.get(sha);need(id(raw).bytes===row.bytes&&id(raw).sha256===row.sha256,"reused whole input identity "+sha);return raw;}
  const raw=await fetchRaw(sha);need(typeof raw==="string","whole UTF8 source read "+sha);
  const got=id(raw);need(got.bytes===row.bytes&&got.sha256===row.sha256,"whole immutable input "+sha);
  cache.set(sha,raw);received.push({blob_sha:sha,...got});return raw;
 }
 function run(code,name,input){return new Function(code+"\nreturn "+name+";")()(input,U);}
 const P=JSON.parse(await get(ready.inputs.plan_input)),pg=await get(ready.inputs.plan_generator);
 const plan=run(pg,"buildAdamSuccessorNativePlan",P);
 need(eq(plan.report,JSON.parse(await get(ready.inputs.plan_report))),"complete original133 plan review equals frozen report");
 const ns=JSON.parse(await get(ready.inputs.native_stage1));
 need(ns.complete_identity_source===ready.complete_identity_source,"same complete original identity helper");
 const native=run(ns.complete_generator,"buildAdamNativeController",ns.complete_input);
 need(eq(native,ns.complete_candidate),"all seventeen complete native files and full derivations equal stage1");
 for(const[p,s]of Object.entries(plan.complete_files))need(ns.complete_input.plan_files[p]===s,"full plan-to-native source "+p);
 const stage=JSON.parse(await get(ready.inputs.application_stage2));
 const oldCore=run(stage.complete_core_generator,"buildAdamApplicationCore",stage.complete_core_input);
 need(eq(oldCore,stage.complete_publication_input.core),"entire original frozen core replay");
 const oldPub=run(stage.complete_publication_generator,"buildAdamApplicationPublication",stage.complete_publication_input);
 for(const[p,s]of Object.entries(oldPub.files))need(eq(id(s),stage.complete_production_identities[p]),"whole retained original stage2 file "+p);
 const change=JSON.parse(await get(ready.inputs.reference_shape_correction));
 let fragment=change.complete_original_reference_block;
 for(const e of change.complete_static_defect.complete_edits){
  need(fragment.split(e.before).length===2&&fragment.indexOf(e.before)===e.at&&eq(id(fragment),e.original),"exact historical-source correction forward");
  fragment=fragment.replace(e.before,e.after);need(eq(id(fragment),e.current),"whole historical-source correction intermediate");
 }
 need(fragment===change.complete_current_reference_block,"full current historical reference block");
 let inverse=fragment;for(const e of change.complete_static_defect.complete_edits.slice().reverse()){need(inverse.split(e.after).length===2,"exact historical correction inverse");inverse=inverse.replace(e.after,e.before);}
 need(inverse===change.complete_original_reference_block,"whole original historical-source correction inverse");
 const newCoreInput={...stage.complete_core_input,new_reference_block:fragment};
 const core=run(stage.complete_core_generator,"buildAdamApplicationCore",newCoreInput);
 need(core.files["compare.py"]===change.complete_current_compare,"complete corrected pure reader");
 const pubInput={...stage.complete_publication_input,core,native_files:native.files};
 const app=run(stage.complete_publication_generator,"buildAdamApplicationPublication",pubInput);
 need(app.files["tests/main3777_adam_order_public16_v1/contract.json"]===change.complete_current_contract,"complete corrected application contract");
 for(const[p,s]of Object.entries(app.files))if(!p.endsWith("/compare.py")&&!p.endsWith("/contract.json"))need(s===oldPub.files[p],"all22 other app files unchanged "+p);
 const ws=JSON.parse(await get(ready.inputs.workflow_stage3)),wd=JSON.parse(await get(ready.inputs.workflow_pin_correction));
 need(wd.original_generator===ws.complete_generator&&wd.original_generator.split(wd.complete_edit.before).length===2
      &&wd.original_generator.replace(wd.complete_edit.before,wd.complete_edit.after)===wd.current_generator
      &&wd.current_generator.split(wd.complete_edit.after).length===2
      &&wd.current_generator.replace(wd.complete_edit.after,wd.complete_edit.before)===wd.original_generator,"whole single workflow-generator correction two directions");
 const wInput={baseline_workflow:ws.complete_original_workflow,native_files:native.files,app_files:app.files};
 const oldW=run(ws.complete_generator,"buildAdamNative16Workflow",wInput);
 need(eq(oldW,ws.complete_generated_workflow)&&oldW.complete_source===wd.complete_original_workflow,"whole pre-correction workflow retained");
 const wf=run(wd.current_generator,"buildAdamNative16Workflow",wInput);
 need(wf.complete_source===wd.complete_current_workflow,"whole corrected workflow equals fixed draft");
 const context=JSON.parse(await get(ready.inputs.review_context)),reviewSource=await get(ready.inputs.reviewer);
 const result=run(reviewSource,"reviewAdamNative16SourceBundle",{native,application:app,workflow:wf,baseline:ns.complete_input.baseline_files,originals:newCoreInput.originals,archive_core:context.archive_core,shape_failure:context.shape_failure});
 const resultRaw=JSON.stringify(result)+"\n";
 need(resultRaw===await get(ready.inputs.review_report),"complete917 source review byte-for-byte with specified compact serialization");
 const all={...native.files,...app.files,[wf.path]:wf.complete_source};
 need(Object.keys(all).length===ready.production_files.length&&ready.production_files.length===42,"all42 complete generated production files once");
 for(const row of ready.production_files)need(all[row.path]===await get(row),"entire independently remote-read generated production "+row.path);
 const ordered=received.slice().sort((a,b)=>a.blob_sha.localeCompare(b.blob_sha));
 return {schema:"heptatorch.main3777-adam-order.native16-ready-replay.v1",status:"PASS_SOURCE_DRAFT_ONLY",
  source:native.contract.candidate,checks:checks.length,complete_checks:checks,author_source_checks:result.checks,original_plan_checks:plan.report.checks,
  complete_author_report:id(resultRaw),complete_generated_files:ready.production_files.map(x=>({path:x.path,blob_sha:x.blob_sha,bytes:x.bytes,sha256:x.sha256})),
  complete_received_unique_inputs:ordered,total_unique_bytes:ordered.reduce((n,x)=>n+x.bytes,0),
  original_attempts_and_reviewer_failures_preserved:true,execution_disabled:true,actual_source_preflight_not_implicitly_admitted:true,
  successor_native_image:null,successor_Adam_actual_result:null,Python_executed:false,native_executed:false,Torch_executed:false,qualification:"HOLD"};
}