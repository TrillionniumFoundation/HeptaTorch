function createMain3908Original48ApplicationReview(U,P,T,K,fixed){
"use strict";
const C=K.C,G=K.G,{need,same,has,own,pin}=K;
const profileKeys=["name","spec","initial","cycles","held_gradients","held_states_after_optimizer_release","snapshots","default_dtype_trace"];
function population(value,profile,fields=false,withFrames=true){
 const p=C.profiles[profile],want={cases:p.case_count,cycles:p.cycle_count,snapshots:p.snapshot_count};if(withFrames)want.frames=p.frame_count;if(fields)want.fields=12*p.snapshot_count;
 for(const[k,v]of Object.entries(want))need(value[k]===v,"all complete original "+profile+" "+k,{actual:value[k],expected:v});return want;
}
function nativeMeta(side,profile,m,rowCount,images){
 K.status(m,"heptatorch.step3884.current-image-complete-public-observations.v1",C.profiles[profile].native_success_status);
 same(m.source,C.source,"current complete native observation source");same(m.native,images[side].identity,"same newly built current image");same(m.plan,C.profiles[profile].cases,"entire original native fixture");same(m.binding,K.local(K.A+"/image-admission/report.json"),"complete current image binding");need(m.binding_path===K.roots().output+"/image-admission/report.json","exact original image binding path");
 need(m.side===side&&m.profile===profile&&rowCount===C.profiles[profile].case_count&&m.expected_case_count===rowCount&&m.native_case_processes_actual===rowCount,"one actual native process for each original case");
 population(m,profile);same(m.failed_cases,[],"every original native case completed");
 K.flags(m,{only_public_protocol_used:true,process_memory_accessed:false,Torch_executed:false,original14_qualified:false,host_expected_numeric_values_computed:false,all_inputs_unchanged:true});
 need(Array.isArray(m.attempts)&&m.attempts.length===rowCount,"all actual original attempts");
 const pids=new Set();m.attempts.forEach((r,i)=>{need(r.ordinal===i&&r.name===fixed.plans[profile].cases[i].name&&r.status==="RETURNED"&&Number.isSafeInteger(r.actual_pid)&&r.actual_pid>0&&!pids.has(r.actual_pid),"complete unique original case attempt",{side,profile,index:i});pids.add(r.actual_pid);});
 const inputs=K.inputMap(m.complete_input_physical_facts);same(m.inputs,Object.fromEntries(Object.entries(m.complete_input_physical_facts).map(([p,f])=>[p,f.identity])),"entire observer logical/physical input mapping");
 const image=m.complete_image_before_after;T.keys(image,["before","after"],"whole original current-image before/after facts");same(image.before,image.after,"whole original image file unchanged across every original case");
 K.appFact(image.before,images[side].path,images[side].identity);same(image.before.physical,images[side].physical,"entire image-admission and observation physical record");
 return {status:"PASS_COMPLETE_ORIGINAL_NATIVE_PROFILE_CONTEXT_ONLY",side,profile,whole_original_aggregate:K.local(K.A+"/"+side+"/"+profile+"/observed/native/report.json"),complete_population:population(m,profile),actual_native_case_processes:m.native_case_processes_actual,complete_original_attempts:m.attempts,complete_input_census:inputs,complete_image_before_after:image,source:m.source,native:m.native,whole_original_binding:m.binding,original_private_Owner_memory_received:false};
}
function qualificationMeta(side,profile,m,independent,observedArrays){
 const wanted=C.profiles[profile],schema=profile==="f32step16"?"heptatorch.scalar65.f32-step-boundary-exact-component.v1":"heptatorch.scalar67.step-word-exact-component.v1";
 K.status(m,schema,"PASS_EXACT_FROZEN_PUBLIC12_FIELDS");population(m,profile,true);
 same(m.reference,wanted.reference,"whole historical reference in original comparison");same(m.native,K.local(K.A+"/"+side+"/"+profile+"/observed/native/report.json"),"whole original aggregate comparison input");
 need(m.difference_count===0,"original complete zero difference count");same(m.differences,[],"all original difference rows");same(m.negative_controls,C.original_comparator_negative_controls,"all three original comparator controls retained");same(m.audit,{process_attempts:0,Torch_import_attempts:0},"original pure reader creates no process and imports no Torch");
 K.flags(m,{all_inputs_unchanged:true,is_view_and_storage_hex_qualification:false,original14_qualified:false,original35_qualified:false,full_pytorch_rewrite_complete:false});
 same(m.words,independent.words,"all actual floating word counts independently recomputed");
 need(independent.cases===wanted.case_count&&independent.cycles===wanted.cycle_count&&independent.frames===wanted.frame_count&&independent.snapshots===wanted.snapshot_count&&independent.fields===12*wanted.snapshot_count,"complete independent profile census");
 need(independent.failed_cases.length===0&&independent.difference_count===0,"all independent saved-wire and exact-field cases passed",{failed_cases:independent.failed_cases,difference_count:independent.difference_count});
 same(observedArrays.snapshot_checks,independent.original_snapshot_checks,"whole ordered original per-snapshot check sequence reproduced");same(observedArrays.complete_replays,independent.original_complete_replays,"whole ordered original per-case replay sequence reproduced");
 return {status:"PASS_INDEPENDENT_COMPLETE_PROFILE_AND_ORIGINAL_QUALIFICATION_JOIN",side,profile,complete_original_report:K.local(K.A+"/"+side+"/"+profile+"/qualification/report.json"),population:population(m,profile,true),words:m.words,complete_original_snapshot_checks:observedArrays.snapshot_checks,complete_original_replays:observedArrays.complete_replays,complete_original_negative_controls:m.negative_controls,original_controls_executed_by_this_review:false,complete_input_census:K.inputMap(m.inputs,"pins"),exact_public_fields:12,archived_fields:14,original14_qualified:false};
}
function result(side,profile,v){
 need(v.status==="PASS_COMPLETE_CURRENT_IMAGE_PUBLIC_SCOPE"&&v.image_side===side&&v.profile===profile,"complete actual side/profile result");
 K.flags(v,{native_wrapper_attempted:true,pure_comparison_attempted:true});
 const prefix=K.A+"/"+side+"/"+profile;
 same(v.native_resource_report,K.local(prefix+"/observed/report.json"),"whole resource wrapper result");same(v.complete_native_report,K.local(prefix+"/observed/native/report.json"),"whole native aggregate result");same(v.complete_comparison,K.local(prefix+"/qualification/report.json"),"whole original qualification result");
 need(v.actual_native_resource_status==="PASS_RESOURCE_OBSERVED_PUBLIC_NATIVE_ONLY"&&v.actual_native_status===C.profiles[profile].native_success_status&&v.actual_comparison_status==="PASS_EXACT_FROZEN_PUBLIC12_FIELDS"&&v.actual_native_case_processes===C.profiles[profile].case_count,"all original complete child outcomes");
 same(v.actual_native_failed_cases,[],"original profile has no native failure");same(v.actual_differences,[],"original profile has no compared difference");population(v.actual_counts,profile,true);need(v.qualification==="EXACT_ORIGINAL_PUBLIC12_FIELDS_WITH_ARCHIVED14","original public-only qualification");
 return {status:"PASS_COMPLETE_ORIGINAL_PROFILE_RESULT_CONTEXT_ONLY",side,profile,whole_original_result:K.local(prefix+"/result.json"),actual_counts:v.actual_counts,original_qualification:v.qualification};
}
function master(v,image,outer,profileResults,phaseRecords,extension,original16Review){
 K.status(v,"heptatorch.main3908.actual-double-cold-original48.v1","PASS_CURRENT3908_ORIGINAL32_AND_ORIGINAL_ADAM16_ON_BOTH_COLD_IMAGES");
 need(image.native_source_and_image_report_binding_complete===true&&image.global_qualification==="HOLD","whole independently reviewed actual image/source/ELF context");
 need(original16Review.status==="PASS_COMPLETE_ORIGINAL16_BOTH_IMAGE_CONTROLLER_AND_OWNER_REPORTS_ONLY"&&original16Review.global_qualification==="HOLD","whole independently reviewed original16 context");
 same(v.source,C.source,"whole actual current application source");same(v.contract,fixed.app_contract_identity,"entire active current application contract");same(v.images,image.images,"same full actual cold image facts");
 same(v.complete_image_binding,K.local(K.A+"/image-admission/report.json"),"whole image admission report");same(v.complete_reference_restoration,K.local(K.A+"/historical-reference/report.json"),"whole original reference restoration report");
 same(v.expected_original_step32_populations,C.expected_populations,"complete original32 planned population");same(v.actual_original_step32_populations,C.expected_populations.both_images,"all original32 actual population");
 same(v.expected_populations,C.combined_expected_populations,"entire original96 declared populations");
 need(outer.schema==="heptatorch.step3884.application-outer-context.v1"&&!own(outer,"status"),"original outer context remains data without invented status");K.checkContext(outer.context);
 same(v.actual_outer_context,outer.context,"all original outer application context fields");same(v.actual_outer_context,image.context,"same original build/application actual context");
 const names={actual_total_native_case_processes:"cases",actual_cycles:"cycles",actual_snapshots:"snapshots",actual_public_fields:"fields",actual_frames:"frames"};
 for(const [k,n]of Object.entries(names))need(v[k]===C.combined_expected_populations.both_images[n],"whole original actual combined population "+k);
 T.keys(v.profiles,["a","b"],"both complete original current sides");
 const stepTotals={cases:0,cycles:0,snapshots:0,fields:0,frames:0};
 for(const side of ["a","b"]){T.keys(v.profiles[side],["f32step16","f64step16"],"both complete original step suites");
  for(const p of ["f32step16","f64step16"]){const x=profileResults[side+"/"+p];need(x,"complete separately read original step result");same(v.profiles[side][p],x,"entire original per-profile master result");for(const k of Object.keys(stepTotals))stepTotals[k]+=x.actual_counts[k];}
 }
 same(stepTotals,C.expected_populations.both_images,"all four original step results add exactly");
 same(v.original_adam16,extension,"entire separately received original16 extension");
 same(extension.actual_counts,C.original_adam16_replay.expected_both_images,"entire original16 extension population");
 same(Object.fromEntries(Object.keys(stepTotals).map(k=>[k,stepTotals[k]+extension.actual_counts[k]])),C.combined_expected_populations.both_images,"complete96 cases and every original frame/snapshot/field");
 const labels=["source","reference-restoration","image-admission","a/f32step16/native","a/f32step16/pure","a/f64step16/native","a/f64step16/pure","b/f32step16/native","b/f32step16/pure","b/f64step16/native","b/f64step16/pure"];
 need(Array.isArray(v.phases)&&v.phases.length===11,"all eleven original application phases");same(v.phases.map(r=>r.label),labels,"whole original application phase order");
 const phases=[];
 for(const row of v.phases){
  need(row.status==="PASS"&&row.complete_failure===null&&row.cwd===K.roots().producer&&row.timeout_seconds===1800,"all original controller phase predicates and budgets");
  const r=phaseRecords[row.label];need(r,"complete separately received original phase runner");same(r.runner,row.terminal,"entire original runner equals master phase");
  const argv=K.applicationArgv(row.label,K.py(row.argv),K.local(K.A+"/image-admission/report.json"));same(row.argv,argv,"whole unchanged original controller command");
  phases.push({label:row.label,complete_terminal:K.supervised(r.runner,argv,1800,{stdout:r.stdout.identity,stderr:r.stderr.identity}),whole_runner:K.local(K.A+"/processes/"+row.label+"/runner.json")});
 }
 K.flags(v,{historical_reference_reexecuted:false,Torch_executed:false,compiler_or_linker_executed_here:false,original_Adam16_gate_unchanged:true,old_image_qualification_inherited:false,original14_qualified:false,all_inputs_unchanged:true});
 need(v.qualification==="EXACT_ORIGINAL_PUBLIC12_FIELDS_WITH_ARCHIVED14"&&!own(v,"complete_failure"),"original exact public12 scope without hidden failure");
 return {status:"PASS_COMPLETE_ORIGINAL96_MASTER_AND_ALL15_PROCESS_REPORT_BINDINGS_ONLY",whole_master:K.local(K.A+"/report.json"),source:v.source,images:v.images,complete_actual_population:C.combined_expected_populations.both_images,actual_native_case_processes:96,complete_actual_outer_context:v.actual_outer_context,complete_application_phase_terminals:phases,complete_original16_phase_terminals:original16Review.complete_original_phase_processes,complete_final_native_source_input_census:K.inputMap(v.complete_final_source_inputs),complete_application_input_census:K.inputMap(v.complete_application_inputs),original14_qualified:false,actual_native_execution_here:false,global_qualification:"HOLD"};
}
return Object.freeze({population,nativeMeta,qualificationMeta,result,master,profileKeys});
}
