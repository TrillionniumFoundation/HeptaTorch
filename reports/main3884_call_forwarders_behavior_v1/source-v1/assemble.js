function assembleMain3908Original48Behavior(I,U){
"use strict";
const clone=x=>JSON.parse(JSON.stringify(x)),id=s=>U.identity(s);
const canonical=x=>x===null||typeof x!=="object"?JSON.stringify(x):Array.isArray(x)?"["+x.map(canonical).join(",")+"]":"{"+Object.keys(x).sort().map(k=>JSON.stringify(k)+":"+canonical(x[k])).join(",")+"}";
const same=(a,b)=>canonical(a)===canonical(b),raw=x=>JSON.stringify(x,null,2)+"\n";
const checks=[];function need(x,m){if(!x)throw Error(m);}function check(x,m){need(x,m);checks.push({label:m,ok:true});}
const parentInput=I.complete_stage1_input,stage1=new Function("return ("+I.complete_stage1_program+");")()(parentInput,U);
check(same(id(raw(stage1)),I.expected_stage1_result),"exact complete frozen first source derivation");
const files=clone(stage1.files),edits=clone(stage1.edits);
const old=JSON.parse(parentInput.complete_parent_contract),native=JSON.parse(I.complete_current_native_contract),qualification=JSON.parse(I.complete_current_native_qualification);
const NS="tests/main3884_call_forwarders_public48_v1",nNS="tools/current_runtime/main3884_call_forwarders_native_v1";
const source={bytes:12839315,sha256:"b43c58aa8cda154755ad5843a3e66b0d113c68cb842ab9eff4ac794350910165"};
check(I.parent_publication===parentInput.parent_publication&&I.parent_publication==="63604ff2e5a83049eeb6e2fe926c87cf20ffac59","fixed original48 production parent");
check(I.native_publication==="70104e04014a1e7523b84389d7058629495dc709"
 &&same(id(I.complete_current_native_contract),{bytes:180629,sha256:"311c6082e025d74f4678661954ead455a9c98e0f997ed1b78b2328ee6f1ca206"}),"whole independently published current native contract");
check(native.namespace===nNS&&native.functions===3908&&native.units===64&&same(native.candidate,source)
 &&native.native_execution_enabled===true&&same(native.source_preflight_actual_receipt,qualification),"exact active native source and complete actual source-only receipt");
check(qualification.publication==="b2ac0930680356438c8eaa0cf238e76cf04da0da"
 &&qualification.actual_CPython_source_report_qualification===true&&qualification.run_id===50535865227
 &&same(qualification.source,source)&&qualification.actual_ELF_relocation_rows_received===false
 &&qualification.actual_stack_checked===false&&qualification.actual_performance_compared===false,"actual source receipt grants no inherited native, ELF, stack or performance pass");
check(same(id(I.complete_corrected_native_workflow),{bytes:85166,sha256:"a3b90ae93cc23f80a173988d98529d71e0faf981b5114fdb43bf51f23431f85a"})
 &&I.complete_corrected_native_workflow.includes("--contract-sha256 "+id(I.complete_current_native_contract).sha256)
 &&!I.complete_corrected_native_workflow.includes("690f17b33b6c662a0c3e2be204182393003acda185c2bc0b00259f24d761fdb9"),"whole corrected native workflow and archive contract pin");
check(native.source_publication_commit==="3d0a00ea6dab5a34c67dcb9399724001f7681098"
 &&native.source_preparation_publication_commit===native.source_publication_commit,"fixed exact source publication");
for(const[name,body]of Object.entries(parentInput.complete_native_files)){
 check(same(id(body),native.local_inputs[name]),"complete native interface unchanged by activation "+name);
}
check(same(old.native_original_limits,native.limits)&&same(old.source_partition_limits,native.source_partition_limits)
 &&same(old.source_packing_limits,native.source_packing_limits),"all original source/object/stack/packing numeric limits unchanged");
function change(name,before,after){
 const text=files[name];need(typeof text==="string"&&before.length>0&&before!==after,"valid source edit "+name);
 const positions=[];let at=0;while((at=text.indexOf(before,at))!==-1){positions.push(at);at+=before.length;}
 need(positions.length===1,"one whole source edit "+name);
 const output=text.replace(before,after),p=positions[0];
 need(output.slice(0,p)+before+output.slice(p+after.length)===text,"exact inverse "+name);
 edits[name].push({before,after,occurrences:1,positions,whole_before:id(text),whole_after:id(output)});files[name]=output;
}
change("README.md",files["README.md"],I.complete_readme);
change("original16/README.md",files["original16/README.md"],I.complete_original16_readme);
change("original16/compare.py","current_build['runtime_compiler_linker_children']==128","current_build['runtime_compiler_linker_children']==130");
change("original16/compare.py","len(current_build['compared_files'])==130","len(current_build['compared_files'])==132");
change("original16/compare.py","paired_units=63,paired_products=130,compiler_link_processes=128","paired_units=64,paired_products=132,compiler_link_processes=130");
const oldSub=JSON.parse(files["original16/contract.json"]),sub=clone(oldSub);
sub.namespace=NS+"/original16";sub.native_namespace=nNS;sub.source=clone(source);
sub.Owner_source=clone(native.Owner_source);
sub.source_publication=native.source_publication_commit;
sub.source_preflight_publication=qualification.publication;
sub.native_contract=id(I.complete_current_native_contract);
sub.execution_enabled=true;sub.actual_source_preflight=clone(qualification);
sub.actual_runtime_image=null;
sub.native_producer_files=Object.fromEntries(Object.entries(native.local_inputs).map(([name,pin])=>[nNS+"/"+name,clone(pin)]));
sub.native_producer_files[nNS+"/contract.json"]=id(I.complete_current_native_contract);
for(const name of Object.keys(sub.files))sub.files[name]=id(files["original16/"+name]);
sub.qualification="ORIGINAL16_SOURCE_READY_NEW_CURRENT3908_OBSERVATIONS_PENDING";
sub.workflow_path=native.workflow_path;
change("original16/contract.json",files["original16/contract.json"],raw(sub));
const sourceTemplate=I.complete_source_wrapper_template;
check(JSON.parse(I.complete_source_wrapper_derivation).complete_after===sourceTemplate
 &&JSON.parse(I.complete_source_wrapper_derivation).complete_before===parentInput.complete_source_gate_template,"whole source wrapper derivation endpoints");
check(sourceTemplate.split("@@COMMON_SHA@@").length===2,"one explicit common pin in complete new source wrapper");
files["check_source.py"]=sourceTemplate.replace("@@COMMON_SHA@@",id(files["common.py"]).sha256);
const c=clone(old);
c.schema="heptatorch.main3908.forwarders.original48.application-contract.v1";
c.namespace=NS;c.source=clone(source);c.Owner_source=clone(native.Owner_source);
c.execution_enabled=true;c.source_preflight_actual_receipt=clone(qualification);
c.current_runtime_image=null;c.current_runtime_ELF=null;c.current_runtime_stack=null;
c.native_producer={namespace:nNS,publication:I.native_publication,contract:id(I.complete_current_native_contract),
 source_publication:native.source_publication_commit,original_parent_producer_publication:old.native_producer.original_parent_producer_publication};
c.workflow_path=native.workflow_path;
c.workflow_derivation_parent={publication:I.native_publication,path:native.workflow_path,identity:id(I.complete_corrected_native_workflow)};
c.native_original_limits=clone(native.limits);c.source_partition_limits=clone(native.source_partition_limits);
c.source_packing_limits=clone(native.source_packing_limits);
c.preserved_parent_global_source_prediction=clone(old.original_global_source_prediction);
c.original_global_source_prediction=clone(native.original_global_source_prediction);
c.source_call_prediction=clone(native.source_call_prediction);
c.source_contract=id(I.complete_current_native_contract);
c.expected_populations.runtime_compiler_linker_children=130;
c.combined_expected_populations.runtime_compiler_linker_children=130;
c.original_adam16_replay.namespace=sub.namespace;
c.original_adam16_replay.contract=id(files["original16/contract.json"]);
c.scope="EXACT_ALL_ORIGINAL48_CASES_PENDING_ON_BOTH_NEW3908_COLD_IMAGES";
c.parent_application={publication:I.parent_publication,namespace:old.namespace,
 contract:id(parentInput.complete_parent_contract),files:clone(old.local_inputs)};
c.application_execution_boundary={
 same_workspace:true,normal_native_phases:7,required_before_original_custody_phase:true,
 current_native_compiler_linker_children:130,separate_fresh_linker_children:8,
 independently_built_runtime_objects:128,complete_paired_runtime_products:132,
 current_original_ELF_relocation_rows_per_side:32732,strict_global_limit:32768,
 complete_original_machine_stack_audits_revalidated:true,
 new_native_or_Torch_processes_executed_during_source_preparation:false,
 current_workflow_application_step_installed:false,performance_comparison_executed:false
};
const preservedMain=["comparison","public_fields","archived_reference_fields","original_resource_limits",
 "effective_resource_child_timeout_seconds","outer_phase_timeout_seconds","original_wire_request_response_timeout_seconds",
 "original_wire_finish_timeout_seconds","original_comparator_negative_controls","profiles","historical_inputs",
 "historical_git_blobs","historical_sparse_paths","historical_reference","original_package_gates",
 "preserved_original_3870_and_Adam16_gates","preserved_source_fixtures","option_domain_426"];
for(const key of preservedMain)check(same(c[key],old[key]),"complete original mathematical/resource/reference main field "+key);
for(const key of Object.keys(oldSub)){
 if(["namespace","native_namespace","source","Owner_source","source_publication","source_preflight_publication","native_contract",
 "execution_enabled","actual_source_preflight","actual_runtime_image","native_producer_files","files","qualification","workflow_path"].includes(key))continue;
 check(same(sub[key],oldSub[key]),"complete preserved original16 field "+key);
}
for(const profile of ["f32step16","f64step16","original16"]){
 check(files[profile+"/cases.json"]===parentInput.complete_parent_files[profile+"/cases.json"],"entire original16 cases "+profile);
 function observer(t){const start=t.indexOf("def observe("),end=t.indexOf("\ndef main(",start);need(start>=0&&end>start&&t.split("def observe(").length===2,"entire one observer");return t.slice(start,end);}
 check(observer(files[profile+"/native.py"])===observer(parentInput.complete_parent_files[profile+"/native.py"]),"entire original numeric observer "+profile);
}
const completeDerived=[],completeUnchanged=[];
for(const name of Object.keys(old.local_inputs)){
 if(name==="check_source.py")continue;
 const before=parentInput.complete_parent_files[name],after=files[name];
 if(before===after){check(edits[name].length===0,"unchanged has no derived edits "+name);completeUnchanged.push(name);continue;}
 let text=before;
 for(const row of edits[name]){
  check(same(id(text),row.whole_before),"whole forward input "+name);
  const positions=[];let at=0;while((at=text.indexOf(row.before,at))!==-1){positions.push(at);at+=row.before.length;}
  check(same(positions,row.positions)&&positions.length===row.occurrences,"all exact forward coordinates "+name);
  text=text.split(row.before).join(row.after);check(same(id(text),row.whole_after),"whole forward output "+name);
 }
 check(text===after,"all edits reconstruct whole source "+name);
 for(const row of [...edits[name]].reverse()){
  check(same(id(text),row.whole_after),"whole reverse input "+name);
  const delta=row.after.length-row.before.length;
  for(let n=row.positions.length-1;n>=0;n--){const at=row.positions[n]+n*delta;check(text.slice(at,at+row.after.length)===row.after,"exact coordinate inverse "+name);text=text.slice(0,at)+row.before+text.slice(at+row.after.length);}
  check(same(id(text),row.whole_before),"whole reverse output "+name);
 }
 check(text===before,"whole original source recovered "+name);
 completeDerived.push({name,before_identity:id(before),after_identity:id(after),complete_before:before,complete_after:after,edits:clone(edits[name])});
}
check(completeDerived.length+completeUnchanged.length===51,"all51 non-wrapper original files covered once");
const contractFields=Object.fromEntries(Object.entries(c).filter(([k])=>!["local_inputs","source_derivation"].includes(k)));
const derivation={schema:"heptatorch.main3908.original48.complete-source-derivation.v1",parent_contract:id(parentInput.complete_parent_contract),
 parent_source:clone(old.source),source:clone(source),complete_candidate_contract_fields:contractFields,
 complete_derived_sources:completeDerived,complete_unchanged_sources:completeUnchanged,
 complete_candidate_source_wrapper:id(files["check_source.py"]),
 original_source_wrapper:id(parentInput.complete_parent_files["check_source.py"]),
 source_wrapper_derivation:id(I.complete_source_wrapper_derivation),
 complete_original_stage1_result:I.expected_stage1_result,
 no_application_or_native_or_Torch_execution:true};
files["forwarder-source-derivation.json"]=raw(derivation);
c.local_inputs=Object.fromEntries(Object.entries(files).map(([name,body])=>[name,id(body)]));
c.source_derivation=id(files["forwarder-source-derivation.json"]);
check(Object.keys(c.local_inputs).length===53&&Object.keys(sub.files).length===23,"all53 current complete files and23 complete original16 sources");
check(same(c.combined_expected_populations,{per_image:{cases:48,cycles:384,snapshots:9440,fields:113280,frames:37984},
 both_images:{cases:96,cycles:768,snapshots:18880,fields:226560,frames:75968},
 independent_native_case_processes:96,runtime_compiler_linker_children:130,separate_fresh_linker_children:8}),"exact original48 per-side population");
check(same(sub.native_contract,c.native_producer.contract)&&same(sub.source,c.source)&&same(sub.Owner_source,c.Owner_source)
 &&same(sub.actual_source_preflight,c.source_preflight_actual_receipt),"all current source/Owner/native/actual-source full interfaces agree");
check(c.current_runtime_image===null&&c.current_runtime_ELF===null&&c.current_runtime_stack===null
 &&c.runtime_qualified===false&&c.application_executed===false&&c.Torch_executed===false&&c.compiler_executed===false
 &&c.linker_executed===false&&c.old_image_qualification_inherited===false,"no source-only claim upgraded to runtime");
const production={...files,"contract.json":raw(c)};
return {schema:"heptatorch.main3908.complete-original48.behavior-source-production.v1",
 status:"PASS_COMPLETE_SOURCE_DERIVATION_ONLY",namespace:NS,complete_files:production,
 complete_file_identities:Object.fromEntries(Object.entries(production).map(([n,s])=>[n,id(s)])),
 complete_source_wrapper_template:id(sourceTemplate),complete_source_wrapper_derivation:id(I.complete_source_wrapper_derivation),
 complete_parent_contract_identity:id(parentInput.complete_parent_contract),native_publication:I.native_publication,
 native_contract:id(I.complete_current_native_contract),source:clone(source),Owner_source:clone(native.Owner_source),
 complete_derivation_identity:id(files["forwarder-source-derivation.json"]),
 preserved_parent_source_wrapper:parentInput.complete_parent_files["check_source.py"],
 source_checks:checks,source_check_count:checks.length,original_stage1_check_count:stage1.checks.length,
 original_cases:48,planned_native_case_processes:96,normal_build_phases:7,original16_comparator_build_lineage_rows_adapted:3,
 full_source_inputs_retained:true,application_executed:false,native_executed:false,Python_executed:false,
 Torch_executed:false,performance_measured:false,qualification:"SOURCE_ONLY_ORIGINAL48_BEHAVIOR_PENDING"};
}