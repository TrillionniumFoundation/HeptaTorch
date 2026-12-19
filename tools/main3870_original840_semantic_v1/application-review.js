function createWide840ApplicationReview(U,P,T,K,fixed){
"use strict";
const C=K.C,G=K.G,{need,same,has,own,pin}=K;
const profileKeys=["name","spec","initial","cycles","held_gradients","held_states_after_optimizer_release","snapshots","default_dtype_trace"];
function population(value,profile,fields=false,withFrames=true){
 const p=C.profiles[profile],want={cases:p.case_count,cycles:p.cycle_count,snapshots:p.snapshot_count};if(withFrames)want.frames=p.frame_count;if(fields)want.fields=12*p.snapshot_count;
 for(const[k,v]of Object.entries(want))need(value[k]===v,"all complete original "+profile+" "+k,{actual:value[k],expected:v});return want;
}
function referenceMeta(profile,m,rowCount){
 const p=C.profiles[profile],plan=fixed.plans[profile];need(m.status===p.reference_status,"whole original fixed reference status");population(m,profile,false,false);need(rowCount===p.case_count,"all complete original reference rows");
 same(m.case_source,p.cases,"entire reference case source");same(m.original_tensor_fields,C.archived_reference_fields,"all fourteen original reference fields");
 need(m.inputs_unchanged===true&&m.rng_unchanged===true&&m.audit.process_attempts===0&&m.original_audit.process_attempts===0,"original unchanged reference and process audit");
 return {profile,complete_original_file:K.local(K.A+"/historical-reference/complete-originals/"+p.reference_path),complete_original_metadata:m,complete_row_count:rowCount,current_Torch_executed:false,private_Torch_custody_reconstructed:false};
}
function nativeMeta(side,profile,m,rowCount,images){
 K.status(m,"heptatorch.wide3870.current-image-complete-public-observations.v1",C.profiles[profile].native_success_status);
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
function sourceAdmission(v){
 K.status(v,"heptatorch.wide3870.complete-application-source-admission.v1","PASS_COMPLETE_WIDE3870_APPLICATION_SOURCE_ONLY");same(v.source,C.source,"full application source identity");same(v.contract,fixed.app_contract_identity,"whole activated application contract");
 const inputCensus=K.inputMap(v.complete_source_inputs,"facts",K.requiredApp());
 same(v.complete_profile_inverses,fixed.source_derivation.expected_profile_inverses,"complete source derivation and both original inverses");
 const wanted={};for(const [profile,p]of Object.entries(C.profiles))wanted[profile]={case_source:p.cases,cases:p.case_count,cycles:p.cycle_count,snapshots:p.snapshot_count,frames:p.frame_count,public_fields:12,archived_fields:14,comparison:C.comparison};
 same(v.complete_original_profiles,wanted,"all source-only original plan declarations");
 K.flags(v,{all_original_case_objects_unchanged:true,native_observer_functions_unchanged:true,complete_resource_main_inverse:true,entire_original_resource_and_supervisor_unchanged:true,historical_archive_received:false,option_fixture426_executed_on_current_image:false,existing_Adam16_gate_unchanged:true,native_executed:false,Torch_executed:false});
 need(v.current_runtime_image===null&&v.Python_children===0&&v.qualification==="HOLD","source-only actual stage cannot become runtime proof");
 same(v.four_prior_ULP_differences_preserved,C.historical_four_ULP_differences,"whole original four platform differences preserved without tolerance exception");
 return {status:"PASS_COMPLETE_ORIGINAL_APPLICATION_SOURCE_ASSOCIATION_ONLY",source:v.source,contract:v.contract,complete_profile_inverses:v.complete_profile_inverses,complete_source_input_census:inputCensus,complete_original_profiles:v.complete_original_profiles,option_fixture426_executed_on_current_image:false,four_prior_ULP_differences_preserved:v.four_prior_ULP_differences_preserved,whole_HIA_reparsed_here:false};
}
function referenceRestoration(v,referenceMetaByProfile){
 K.status(v,"heptatorch.wide3870.complete-historical48-8-reference-receipt.v1","PASS_COMPLETE_HISTORICAL_REFERENCE_BYTES_AND_SOURCE_ONLY");same(v.source,C.source,"historical restoration associated current source");same(v.contract,fixed.app_contract_identity,"restoration complete application contract");
 const h=C.historical_reference;need(v.historical_publication_commit===h.commit&&v.historical_full_custody_commit===h.original_fixed_Torch_full_custody_commit,"fixed original historical source commits");
 same(v.whole_publication,h.publication,"whole historical publication");same(v.whole_transport_index,h.transport,"whole historical transport index");
 const a=v.complete_original_archive_receipt;need(a.status==="PASS_COMPLETE_ARCHIVE_AND_SELECTED_RESTORATION"&&a.verified_files===1630&&a.verified_file_bytes===263679133&&a.all_complete_members_and_modes_verified===true,"complete original historical archive producer claim");
 same(a.archive,h.archive,"whole historical XZ identity");same(a.index,h.index,"whole historical index identity");
 const selected=v.complete_selected_file_bindings;
 for(const name of ["inputs/fixed48-reference.json","inputs/fixed65-wide8-reference.json","public48-v2/run_native.py","public48-v2/compare_component.py","legacy65-wide8-package-v1/run_native.py","legacy65-wide8-package-v1/compare_component.py"])need(own(selected,name),"all required original reference/harness entry paths");
 need(Array.isArray(a.selected)&&a.selected.length===Object.keys(selected).length,"entire historical selection relation");
 for(const row of a.selected){need(row.original===row.destination&&own(selected,row.original),"exact preserved historical member name");const binding=selected[row.original],want={bytes:row.bytes,sha256:row.sha256};same(binding.identity,want,"whole original historical selected member identity");need(binding.original_mode===row.mode,"original selected file mode");K.appFact(binding.current_file,K.roots().output+"/historical-reference/complete-originals/"+row.destination,want);}
 T.keys(v.complete_references,["public48","wide8"],"both whole historical reference profiles");
 for(const profile of ["public48","wide8"]){
  const p=C.profiles[profile],r=v.complete_references[profile],meta=referenceMetaByProfile[profile];need(meta,"whole reference profile independently read");
  same(r.identity,p.reference,"fixed whole reference identity");need(r.path===K.roots().output+"/historical-reference/complete-originals/"+p.reference_path,"exact historical restored reference path");population(r,profile,false,false);
  K.appFact(r.current_file,r.path,p.reference);same(r.complete_original_reference_metadata,meta.complete_original_metadata,"entire nested reference metadata equals full received reference");
  same(r.original_tensor_fields,C.archived_reference_fields,"entire archived fourteen-field scope");K.flags(r,{historical_physical_records_preserved:true,current_private_custody_reconstructed:false});
 }
 K.flags(v,{all_inputs_unchanged:true,original48_and8_case_objects_unchanged:true,existing_Adam16_gate_unchanged:true,all_historical_full_reports_retained:true,current_numeric_qualification:false,original_archived_reference_qualified_for_new_image:false,current_native_executed:false,Torch_executed:false,archived_code_executed:false,full_current_private_custody:false});
 need(v.reference_original_fields_archived===14&&v.public_fields_to_be_compared===12&&v.current_native_image===null,"exact archived14/current public12 split");
 same(v.original_four_platform_ULP_differences,C.historical_four_ULP_differences,"whole original ULP evidence");
 return {status:"PASS_COMPLETE_RECEIVED_HISTORICAL_REFERENCE_CONTEXT_ONLY",complete_references:v.complete_references,complete_original_archive_receipt_identity:K.id(a),complete_selected_count:a.selected.length,complete_input_census:K.inputMap(v.complete_inputs),whole_historical_archive_read_by_this_review:false,archived_harness_executed_here:false,new_Torch_execution:false,current_private_Torch_custody_reconstructed:false};
}
function qualificationMeta(side,profile,m,independent,observedArrays){
 const wanted=C.profiles[profile],schema=profile==="public48"?"heptatorch.wide3870.public48-exact-component.v1":"heptatorch.scalar65.wide8-exact-component.v1";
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
function resource(side,profile,v,images){
 K.status(v,"heptatorch.wide3870.public48-wide8-native-resource.v1","PASS_RESOURCE_OBSERVED_PUBLIC_NATIVE_ONLY");need(v.side===side&&v.profile===profile,"whole original resource profile locator");
 population(v,profile);same(v.source,C.source,"original observed current source");same(v.native,images[side].identity,"actual resource observed image");same(v.contract,fixed.app_contract_identity,"whole current resource contract");
 const originalNative=K.local(K.A+"/"+side+"/"+profile+"/observed/native/report.json");same(v.native_report,originalNative,"whole actual observed native report");
 need(v.actual_observer_status===C.profiles[profile].native_success_status&&v.actual_native_case_processes===C.profiles[profile].case_count&&v.native_case_processes_actual===C.profiles[profile].case_count,"all actual observed native processes");same(v.actual_failed_cases,[],"original wrapper has no omitted failed case");
 const here=K.roots().producer+"/"+C.namespace,out=K.roots().output+"/"+side+"/"+profile+"/observed",python=K.py(v.process.argv);
 const argv=[python,"-I","-S","-B",here+"/run_native.py","--profile",profile,"--side",side,"--binding",K.roots().output+"/image-admission/report.json","--binding-sha256",K.local(K.A+"/image-admission/report.json").sha256,"--output",out+"/native"];
 const terminal=K.supervised(v.process,argv,1200,{stdout:K.original(K.A+"/"+side+"/"+profile+"/observed/control/runner.stdout"),stderr:K.original(K.A+"/"+side+"/"+profile+"/observed/control/runner.stderr")});
 for(const key of ["timed_out","error","execution_error","resource_violation","forced_cleanup","cleanup_errors","terminated_process_groups","running_descendants_after_cleanup"])need(!K.truth(v.process[key]),"original unchanged nested process/resource refusal "+key);
 K.flags(v,{all_inputs_unchanged:true,original_resource_limits_unchanged:true,whole_original_supervisor_preserved:true,only_public_protocol_used:true,process_memory_accessed:false,HIA_native_executed:true,Torch_executed:false,independent_reference_join:false,whole_PyTorch_rewrite_complete:false});
 need(Number.isSafeInteger(v.sample_count)&&v.sample_count>0,"original resource sampling claim retained");
 const resourcePath=K.A+"/"+side+"/"+profile+"/observed/control/resource-report.json";same(v.resource_report,K.original(resourcePath),"whole original resource sampler report identity in full archive roster");
 return {status:"PASS_RECEIVED_RESOURCE_WRAPPER_AND_TERMINAL_FACTS_ONLY",side,profile,complete_original_wrapper:K.local(K.A+"/"+side+"/"+profile+"/observed/report.json"),complete_original_nested_terminal:terminal,complete_input_census:K.inputMap(v.inputs,"pins"),original_resource_limits:C.original_resource_limits,effective_nested_timeout_seconds:1200,outer_phase_timeout_seconds:1800,descriptive_resource_timeout_seconds:3600,reported_sample_count:v.sample_count,original_resource_report:{path:resourcePath,identity:v.resource_report,raw_body_independently_received:false},nested_control_stdout_raw_independently_received:false,original_sample_resource_gate_reexecuted_by_host:false,all_original_wrapper_gate_assertions_retained:true};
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
function master(v,imageSummary,outer,profileResults,phaseTerminals){
 K.status(v,"heptatorch.wide3870.actual-double-cold-public48-wide8.v1","PASS_CURRENT3870_ORIGINAL48_AND8_ON_BOTH_COLD_IMAGES");same(v.source,C.source,"whole actual application source");same(v.contract,fixed.app_contract_identity,"whole exact active contract");same(v.images,imageSummary.images,"entire same current two image facts");
 same(v.complete_image_binding,K.local(K.A+"/image-admission/report.json"),"whole current image admission report");same(v.complete_reference_restoration,K.local(K.A+"/historical-reference/report.json"),"whole reference restoration report");
 same(v.expected_populations,C.expected_populations,"entire original declared populations");same(v.actual_outer_context,outer.context,"full actual outer context");same(v.actual_outer_context,imageSummary.context,"same original build/application context");
 need(outer.schema==="heptatorch.wide3870.application-outer-context.v1"&&!own(outer,"status"),"original context is data without an invented outcome");K.checkContext(outer.context);
 for(const key of ["actual_total_native_case_processes","actual_cycles","actual_snapshots","actual_public_fields","actual_frames"]){const t={actual_total_native_case_processes:"cases",actual_cycles:"cycles",actual_snapshots:"snapshots",actual_public_fields:"fields",actual_frames:"frames"};need(v[key]===C.expected_populations.both_images[t[key]],"whole actual combined population "+key);}
 T.keys(v.profiles,["a","b"],"both original image profiles");for(const side of ["a","b"]){T.keys(v.profiles[side],["public48","wide8"],"both complete original suites");for(const profile of ["public48","wide8"])same(v.profiles[side][profile],profileResults[side+"/"+profile],"whole original per-profile result embedded in master");}
 const labels=["source","reference-restoration","image-admission","a/public48/native","a/public48/pure","a/wide8/native","a/wide8/pure","b/public48/native","b/public48/pure","b/wide8/native","b/wide8/pure"];
 need(Array.isArray(v.phases)&&v.phases.length===11,"all11 actual application phases");same(v.phases.map(r=>r.label),labels,"entire original application phase order");
 const phases=[];for(const row of v.phases){
  need(row.status==="PASS"&&row.complete_failure===null&&row.cwd===K.roots().producer&&row.timeout_seconds===1800,"complete original controller phase");
  const terminal=phaseTerminals[row.label];need(terminal,"whole actual runner JSON received");same(terminal,row.terminal,"whole runner JSON equals master terminal");
  const python=K.py(row.argv),argv=K.applicationArgv(row.label,python,K.local(K.A+"/image-admission/report.json"));same(row.argv,argv,"entire original controller command");
  phases.push({label:row.label,terminal:K.supervised(terminal,argv,1800,{stdout:K.local(K.A+"/processes/"+row.label+"/runner.stdout"),stderr:K.local(K.A+"/processes/"+row.label+"/runner.stderr")})});
 }
 K.flags(v,{historical_reference_reexecuted:false,Torch_executed:false,compiler_or_linker_executed_here:false,original_Adam16_gate_unchanged:true,old_image_qualification_inherited:false,original14_qualified:false,all_inputs_unchanged:true});need(v.qualification==="EXACT_ORIGINAL_PUBLIC12_FIELDS_WITH_ARCHIVED14","original exact public12 conclusion");
 return {status:"PASS_COMPLETE_ORIGINAL_MASTER_AND_ALL11_PROCESS_BINDINGS_ONLY",whole_master:K.local(K.A+"/report.json"),source:v.source,images:v.images,complete_actual_population:C.expected_populations.both_images,actual_native_case_processes:112,complete_actual_outer_context:v.actual_outer_context,complete_application_phase_terminals:phases,complete_final_native_source_input_census:K.inputMap(v.complete_final_source_inputs),complete_application_input_census:K.inputMap(v.complete_application_inputs),original14_qualified:false};
}
return Object.freeze({referenceMeta,nativeMeta,sourceAdmission,referenceRestoration,qualificationMeta,resource,result,master,population,profileKeys});
}
