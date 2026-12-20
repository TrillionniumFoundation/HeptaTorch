function createMain3908Original48ApplicationSourceReview(U,P,T,K,fixed){
"use strict";
const C=K.C,G=K.G,{need,same}=K,L=fixed.application_derivation,OLD=fixed.parent_app_contract,SUB=fixed.original16_contract;
const pkeys=["comparison","public_fields","archived_reference_fields","original_resource_limits","effective_resource_child_timeout_seconds","outer_phase_timeout_seconds","original_wire_request_response_timeout_seconds","original_wire_finish_timeout_seconds","original_comparator_negative_controls","profiles","historical_inputs","historical_git_blobs","historical_sparse_paths","historical_reference"];
const skeys=["reference_observed_files","fixed_reference","fixed_case_source","original_reference_source_commit","original_reference_files","historical_reference_only","original_private_environment_reopened","actual_Torch_reexecuted","original_observer","original_strict_reader","original_wire","original_resource_runner","staged_source_map","comparison","original_resource_limits","original_observer_outer_timeout_seconds","original_public_command_timeout_seconds","original_public_EOF_timeout_seconds","current_controller_outer_phase_timeout_seconds","planned_per_image","planned_images","planned_native_case_processes","planned_actual_reference_processes","actual_native_case_processes","actual_comparison_reports","original_profile_publication","original_profile_contract","original_c55d_failure_reclassified"];
const requiredLabels=["explicit candidate source admission","no parent image or runtime result substituted","fixed complete original source namespace and publication","all52 original complete files","complete exact source derivation"];
need(L.schema==="heptatorch.main3908.original48.complete-source-derivation.v1","complete fixed original application derivation");
same(L.parent_contract,C.parent_application.contract,"entire parent contract identity");same(L.parent_source,OLD.source,"complete original parent source");same(L.source,C.source,"current source identity");
same(OLD.local_inputs,C.parent_application.files,"all52 original parent source pins");
const covered=new Set();
function edited(row){
 need(typeof row.complete_before==="string"&&typeof row.complete_after==="string"&&Array.isArray(row.edits),"all complete original source edits");
 need(!/[\uD800-\uDFFF]/.test(row.complete_before+row.complete_after),"original source positions have no ambiguous surrogate coordinates");
 same(U.identity(row.complete_before),row.before_identity,"whole original source before");same(U.identity(row.complete_after),row.after_identity,"whole original source after");
 let text=row.complete_before;
 for(const e of row.edits){
  same(U.identity(text),e.whole_before,"original full before each source edit");
  let at=0,positions=[];while((at=text.indexOf(e.before,at))>=0){positions.push(at);at+=e.before.length;}
  need(e.before.length>0,"nonempty original source edit");same(positions,e.positions,"all original exact source coordinates");need(positions.length===e.occurrences,"whole source occurrence count");
  text=text.split(e.before).join(e.after);same(U.identity(text),e.whole_after,"original full after each source edit");
 }
 need(text===row.complete_after,"entire source forward equals recorded original");
 for(const e of row.edits.slice().reverse()){
  same(U.identity(text),e.whole_after,"whole source reverse input");const delta=e.after.length-e.before.length;
  for(let i=e.positions.length-1;i>=0;i--){const at=e.positions[i]+i*delta;need(text.slice(at,at+e.after.length)===e.after,"original exact inverse source coordinate");text=text.slice(0,at)+e.before+text.slice(at+e.after.length);}
  same(U.identity(text),e.whole_before,"whole source reverse output");
 }
 need(text===row.complete_before,"entire original source inverse");return true;
}
for(const row of L.complete_derived_sources){
 need(!covered.has(row.name),"one full source derivation per original");covered.add(row.name);edited(row);
 same(row.before_identity,C.parent_application.files[row.name],"source-owned whole parent pin");same(row.after_identity,C.local_inputs[row.name],"source-owned whole current pin");
 requiredLabels.push("unique derivation "+row.name,"entire before/after "+row.name,"whole forward and coordinate reverse "+row.name);
}
const unchanged=L.complete_unchanged_sources;
need(Array.isArray(unchanged)&&new Set(unchanged).size===unchanged.length&&unchanged.every(n=>!covered.has(n)),"entire disjoint unchanged source list");
same([...covered,...unchanged].sort(),Object.keys(C.parent_application.files).filter(n=>n!=="check_source.py").sort(),"all original51 preserved or explicitly derived files");
same(L.complete_candidate_source_wrapper,C.local_inputs["check_source.py"],"complete independent current source wrapper");
const fields={...C};delete fields.local_inputs;delete fields.source_derivation;same(fields,L.complete_candidate_contract_fields,"every original candidate contract field");
requiredLabels.push("disjoint complete derived and unchanged original source coverage","complete separately derived source wrapper");
for(const n of unchanged){same(C.local_inputs[n],C.parent_application.files[n],"unchanged whole source "+n);requiredLabels.push("unchanged full source "+n);}
requiredLabels.push("every candidate contract field bound","all53 candidate files and complete derivation");
same(Object.keys(C.local_inputs).sort(),Object.keys(C.parent_application.files).concat(["forwarder-source-derivation.json"]).sort(),"all53 source-owned current files");
same(C.source_derivation,C.local_inputs["forwarder-source-derivation.json"],"complete original derivation pin");
for(const p of ["f32step16","f64step16","original16"])requiredLabels.push("entire original16 cases "+p,"entire original native numerical observer "+p);
for(const p of ["f32step16","f64step16"]){
 for(const n of ["reader.py","public_wire.py","compare_component.py","historical-source-lock.json"])requiredLabels.push("entire original reader/wire/comparator "+p+"/"+n);
 requiredLabels.push("complete six-file profile lock "+p);
 const raw=L.complete_derived_sources.find(r=>r.name===p+"/source-lock.json").complete_after,lock=P.parse(raw).value;
 need(lock.files.length===6,"six original profile lock entries");
 for(const r of lock.files){same({bytes:r.bytes,sha256:r.sha256},C.local_inputs[p+"/"+r.path],"complete original profile source pin");requiredLabels.push("whole profile lock "+p+"/"+r.path);}
}
requiredLabels.push(...Array(3).fill("one exact current build-lineage comparator row"),"entire original comparator recovered; every numeric, saved-frame and resource predicate unchanged");
for(const n of ["original16/public_wire.py","original16/run_native.py","basis-resource.py","basis-supervisor.py","original16/basis-resource.py","original16/basis-supervisor.py"])requiredLabels.push("entire original numerical/resource gate "+n);
for(const k of pkeys){same(C[k],OLD[k],"original mathematical/resource/reference field "+k);requiredLabels.push("original mathematical/resource/reference field "+k);}
requiredLabels.push("complete activated native source contract and actual source-only qualification","complete original16 current source and native pins without an inherited image","all23 complete original16 inputs");
const oldSub=P.parse(L.complete_derived_sources.find(r=>r.name==="original16/contract.json").complete_before).value;
for(const [n,p]of Object.entries(SUB.files)){same(p,C.local_inputs["original16/"+n],"complete original16 current source pin");requiredLabels.push("whole original16 input "+n);}
for(const k of skeys){same(SUB[k],oldSub[k],"every original16 reference/math/resource field "+k);requiredLabels.push("entire original16 reference/math/resource field "+k);}
requiredLabels.push("outer and subcontroller bind the complete same original16 profile");
for(const k of ["per_image","both_images","independent_native_case_processes","separate_fresh_linker_children"]){same(C.expected_populations[k],OLD.expected_populations[k],"all original32 populations");requiredLabels.push("original32 mathematical population "+k);}
requiredLabels.push("unchanged budgets and distinct current strict source call population","unchanged96 behavior processes and separate130+8 build children","entire unchanged original source gate ran in this CPython process");
function review(v,parent){
 K.status(v,"heptatorch.main3908.original48.complete-application-source-admission.v1","PASS_COMPLETE_MAIN3908_ORIGINAL48_APPLICATION_SOURCE_ONLY");
 same(v.source,C.source,"whole actual application source");same(v.contract,fixed.app_contract_identity,"whole actual application contract");
 same(v.complete_derivation,C.source_derivation,"whole original application derivation");
 same(v.checks,requiredLabels.map(label=>({label,ok:true})),"complete exact original source-check order and every successful predicate");
 need(v.check_count===requiredLabels.length,"entire original source-check count");
 K.flags(v,{Python_source_compilation_only:true,native_executed:false,compiler_executed:false,linker_executed:false,Torch_executed:false,all_original_cases_unchanged:true,all_original_numeric_and_resource_predicates_unchanged:true,runtime_qualified:false});
 need(v.qualification==="SOURCE_ONLY"&&!K.own(v,"complete_failure"),"actual original source scope and no hidden failure");
 same(v.complete_original_parent_report,parent,"complete separately received original parent report");
 same(v.original_parent_report,K.local(K.A+"/source-admission/complete-original-parent/report.json"),"whole parent original report identity");
 same(v.original_parent_invocation,{same_process:true,argv_restored:true,returncode:0},"complete original parent in-process invocation");
 K.status(parent,"heptatorch.step3884.complete-application-source-admission.v1","PASS_COMPLETE_STEP32_AND_ORIGINAL_ADAM16_APPLICATION_SOURCE_ONLY");
 same(parent.source,OLD.source,"actual original parent source");same(parent.contract,C.parent_application.contract,"actual original parent contract");
 same(parent.profiles,["f32step16","f64step16"],"both original parent profiles");
 K.flags(parent,{compiler_executed:false,linker_executed:false,native_executed:false,Torch_executed:false,original_case_objects_unchanged:true,original_native_observe_bodies_unchanged:true,original_complete_pure_readers_and_comparators_unchanged:true,old14_and35_qualification_inherited:false,new_runtime_qualification:false});
 need(parent.current_image===null&&parent.qualification==="SOURCE_ONLY"&&!K.own(parent,"complete_failure"),"parent source cannot transfer a runtime qualification");
 need(Array.isArray(parent.checks)&&parent.checks.length===parent.check_count&&parent.checks.length>0,"all original parent source checks retained");
 for(const r of parent.checks){T.keys(r,["label","ok"],"complete original parent check");need(typeof r.label==="string"&&r.label.length>0&&r.ok===true,"every complete original parent source predicate passed");}
 const o=parent.complete_original16_source_admission;
 need(o.status==="PASS_ORIGINAL_ADAM16_SOURCE_ONLY","complete original16 source subgate");
 K.flags(o,{cases_preserved:true,original_comparator_preserved:true,native_executed:false,Torch_executed:false,application_qualified:false});
 same(o.contract,OLD.local_inputs["original16/contract.json"],"complete original parent16 contract");same(o.historical_reference,SUB.fixed_reference,"same original16 historical reference");
 return {status:"PASS_COMPLETE_CURRENT3908_AND_ORIGINAL_PARENT_APPLICATION_SOURCE_REPORTS_ONLY",whole_current_source_report:K.local(K.A+"/source-admission/report.json"),whole_parent_source_report:v.original_parent_report,complete_current_checks:v.checks,complete_original_parent_checks:parent.checks,complete_current_input_census:K.inputMap(v.complete_inputs),complete_parent_input_census:K.inputMap(parent.complete_inputs),complete_parent_invocation:v.original_parent_invocation,complete_original16_source_admission:o,source:C.source,contract:v.contract,original_source_checks_reexecuted_by_host:false,CPython_compile_executed_here:false,application_numeric_qualification:false,global_qualification:"HOLD"};
}
return Object.freeze({review,expectedChecks:()=>requiredLabels.slice(),sourceOnlyConstruction:true});
}
