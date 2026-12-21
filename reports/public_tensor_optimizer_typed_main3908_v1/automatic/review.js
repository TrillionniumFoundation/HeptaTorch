"use strict";
async function reviewTypedAutomatic(I,read,U,G){
 const checks=[],need=(v,m)=>{if(!v)throw Error(m);checks.push({label:m,passed:true,scope:"SOURCE_ONLY"});};
 async function whole(pin){const raw=await read(pin);need(typeof raw==="string"&&G(raw,U)===pin.blob_sha&&U.identity(raw).bytes===pin.bytes&&U.identity(raw).sha256===pin.sha256,"whole "+pin.path);return raw;}
 const sources=JSON.parse(await whole(I.sources)),tools=JSON.parse(await whole(I.toolchain)),contract=JSON.parse(await whole(I.contract)),workflow=JSON.parse(await whole(I.workflow));
 const spec=JSON.parse(contract.after.complete_utf8),pub=JSON.parse(tools.whole_interface_after),wf=workflow.after.complete_utf8;
 const output=new Map(sources.rows.map(r=>[r.path,r.after]));for(const p of tools.production)output.set(p.path,p);
 output.set(I.workflow_program.path,I.workflow_program);
 for(const[pname,p]of Object.entries(spec.local_inputs)){const generated=output.get(p.path);need(generated&&["blob_sha","bytes","sha256"].every(k=>p[k]===generated[k]),"entire local binding "+pname);}
 for(const[pname,p]of Object.entries(spec.dependencies)){
  const generated=output.get(p.path)||pub.production_files[p.path];
  if(generated)need(["blob_sha","bytes","sha256"].every(k=>p[k]===generated[k]),"complete generated dependency "+pname);
 }
 const hia=await whole(I.hia_checker),native=await whole(I.native_build),prepare=await whole(I.native_prepare),publicCheck=await whole(I.public_checker);
 const reports=sources.output.reports,common=sources.output.common,entry=sources.output.entry,controls=sources.output.controls;
 for(const name of ["complete_reused_adam27","complete_typed_state_body","official_Torch_policy"])need(hia.includes(name)&&reports.includes('source["'+name+'"]'),"all real typed HIA inputs "+name);
 const schemas=[
  [hia,reports,"heptatorch.optimizer3924.typed-state-actual-python-source.v1"],
  [native,common,"heptatorch.optimizer3924.typed-state.actual-source-qualification.v1"],
  [prepare,reports,"heptatorch.optimizer3924.typed-state.native-source-preparation.v1"],
  [publicCheck,reports,"heptatorch.optimizer3924.typed-state.public-native-source-interface.v1"]];
 for(const[a,b,s]of schemas)need(a.includes(s)&&b.includes(s),"complete actual schema "+s);
 need(pub.actual_gate.shared_reference_cases===30&&pub.actual_gate.exact_comparisons===60&&pub.actual_gate.original_Owners_per_native_worker===4,"complete actual30x2/4 Owners scope");
 need(spec.immutable_limits.complete_reference_cases===30&&spec.immutable_limits.complete_native_comparisons===60&&spec.immutable_limits.actual_source_external_calls===32639&&spec.immutable_limits.Owner_probe_external_calls===32646,"same typed image exact census");
 need(spec.source_definition_publication==="c0a21ea2249bb1f91dcaa244420a752621e8e4b4","real typed SOURCE publication");
 need(spec.source.sha256===pub.candidate_source.sha256&&common.includes(spec.source.sha256),"same complete source across admission and public");
 const source=JSON.parse(await whole(I.source_contract));
 need(source.source.sha256===spec.source.sha256&&source.complete_counts.external_calls===32639,"source contract own image");
 const tool=JSON.parse(tools.whole_contract_after);
 need(tool.candidate_source.sha256===spec.source.sha256&&tool.fresh_runtime_input_copies===427&&tool.upstream_support_sources===413,"fresh original toolchain admits own typed source");
 need(pub.actual_gate.fresh_toolchain.contract.sha256===tools.production.find(p=>p.path.endsWith("/toolchain-contract.json")).sha256,"exact interface toolchain successor");
 const controller=tools.output[tool.controller.path];
 need(controller.includes(pub.production_files["tools/current_runtime/main3908_optimizer_typed_native_v1/common.py"].sha256),"toolchain imports actual typed common");
 for(const phrase of ["ctx[\"run_attempt\"]","ctx[\"commit\"]","EXACT_UNIQUE_SAME_ATTEMPT_JOBS","NATIVE_HAS_NOT_RUN_BEFORE_ADMISSION","SOURCE_JOB_MUST_SUCCEED","ONLY_THREE_ACTIVATION_FIELDS"])need(common.includes(phrase),"same-run source predicate retained "+phrase);
 for(const phrase of ["ALL_ORIGINAL_SOURCE_ADMISSION_PREDICATES_BEFORE_ACTIVATION","WHOLE_ACTIVE_NATIVE_CONTRACT_READBACK","PACKAGE_SOURCE_TEMPLATE_REMAINS_UNCHANGED","exact_artifact_population(snap, spec)"])need(entry.includes(phrase),"actual entry original predicate "+phrase);
 need(controls.includes("EXACT_ORIGINAL15_AND_TYPED30_REFERENCE_POPULATIONS")&&controls.includes('invoke(original, truncated, original_interface)')&&controls.includes('selected(new, "all30 exact-reference training/state cases actually completed")'),"old15 reproducer and typed30 strict actual guard");
 need(wf.includes(spec.workflow.split("/").pop())&&wf.includes(spec.source_kind)&&wf.includes(contract.after.sha256),"whole workflow exact activation binding");
 need(workflow.original_dtype_steps_whole_unchanged===32&&workflow.populations.native===42&&workflow.populations.source===3&&workflow.max_run_characters<=21000,"original32/42/3 and GitHub run limit");
 need(wf.includes("needs.source_admission.result == 'success'")&&!wf.includes("    if: false"),"automatic gate is connected");
 need(wf.includes("source_receipts_v3/export.py")&&wf.includes("--phase consume"),"complete receipt and same-run consume are connected");
 return{schema:"heptatorch.optimizer3924.typed-automatic-interface-review.v1",status:"PASS_COMPLETE_SOURCE_INTERFACE",complete_checks:checks,checks:checks.length,actual_CPython:false,actual_native:false,actual_Torch:false,actual_compiler:false,qualification:false};
}
