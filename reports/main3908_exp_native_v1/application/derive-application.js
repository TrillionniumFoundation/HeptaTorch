function deriveExpApplication(input,U){
"use strict";
const clone=x=>JSON.parse(JSON.stringify(x)),encoded=x=>JSON.stringify(x,null,2)+"\n";
const stable=x=>Array.isArray(x)?x.map(stable):x&&typeof x==="object"?Object.fromEntries(Object.keys(x).sort().map(k=>[k,stable(x[k])])):x;
const same=(a,b)=>JSON.stringify(stable(a))===JSON.stringify(stable(b));
const checks=[];function need(v,label){if(!v)throw Error("Exp application SOURCE: "+label);checks.push({label,ok:true});}
const oldNS="tests/main3908_dptr_inline_public48_v1",NS="tests/main3908_exp_public48_v1";
const oldNative="tools/current_runtime/main3908_dptr_inline_native_v1",newNative="tools/current_runtime/main3908_exp_native_v1";
const old=JSON.parse(input.complete_original_contract),native=JSON.parse(input.complete_native_contract);
need(input.schema==="heptatorch.main3908.exp.application-derivation-input.v1","fixed input schema");
need(input.original_template_commit==="e40a5a28ec24898d6cdaec5b0925b8fc8e356282","complete original Dptr template");
need(old.namespace===oldNS&&native.namespace===newNative,"independent old/new namespaces");
need(old.execution_enabled===true&&native.native_execution_enabled===false,"old activation is not transferred");
need(native.candidate.bytes===12837451&&native.candidate.sha256==="71a61e77af2afcd6bfc3f229b9636fbd73a6ef876e4a92e5f0b6c861d01cc26b","exact new exp source");
need(native.units===64&&native.functions===3908&&native.source_call_prediction.external_calls===32729,"exact current builder census");
need(same(old.native_original_limits,native.limits)&&same(old.source_partition_limits,native.source_partition_limits)&&same(old.source_packing_limits,native.source_packing_limits),"all original build and packing limits");
const originals=input.complete_original_local_source_files,files={...originals},edits={};
const roster=new Map(input.complete_original_local_roster.map(p=>[p.path.slice(oldNS.length+1),p]));
need(roster.size===54&&same(Object.keys(old.local_inputs).sort(),[...roster.keys()].sort()),"complete54 original inputs");
for(const [name,pin] of roster)need(pin.path===oldNS+"/"+name&&same({bytes:pin.bytes,sha256:pin.sha256},old.local_inputs[name]),"whole original file pin "+name);
for(const [name,raw] of Object.entries(originals))need(roster.has(name)&&same(U.identity(raw),old.local_inputs[name]),"whole original SOURCE bytes "+name);
function replace(name,before,after,expected=null){
 if(before===after)return;
 const text=files[name];need(typeof text==="string"&&before.length>0,"complete edit input "+name);
 const positions=[];for(let at=0;(at=text.indexOf(before,at))>=0;at+=before.length)positions.push(at);
 need(positions.length>0&&(expected===null||positions.length===expected),"exact occurrences "+name+" "+before.slice(0,70));
 const changed=text.split(before).join(after);
 (edits[name]??=[]).push({before,after,positions,occurrences:positions.length,whole_before:U.identity(text),whole_after:U.identity(changed)});
 files[name]=changed;
}
function optional(name,before,after){if(files[name].includes(before))replace(name,before,after);}
const oldSource=old.source,newSource=native.candidate;
replace("common.py",String(oldSource.bytes),String(newSource.bytes),1);
replace("common.py",oldSource.sha256,newSource.sha256,1);
replace("common.py","heptatorch.main3908.dptr-inline.original48.application-contract.v1","heptatorch.main3908.exp.original48.application-contract.v1",1);
const oldCommon=old.local_inputs["common.py"],newCommon=U.identity(files["common.py"]);
for(const name of Object.keys(originals).filter(n=>n.endsWith(".py")&&n!=="common.py"&&n!=="check_source.py")){
 optional(name,"dict(bytes="+oldCommon.bytes+',sha256="'+oldCommon.sha256+'")',"dict(bytes="+newCommon.bytes+',sha256="'+newCommon.sha256+'")');
 optional(name,oldCommon.sha256,newCommon.sha256);
 optional(name,oldNS,NS);optional(name,oldNative,newNative);
 optional(name,"MAIN3908_DPTR_INLINE","MAIN3908_EXP");
 optional(name,"CURRENT3908_DPTR_INLINE","CURRENT3908_EXP");
 optional(name,"heptatorch.main3908.dptr-inline.","heptatorch.main3908.exp.");
 if(["f32step16/native.py","f64step16/native.py","original16/native.py","original16/build_admission.py"].includes(name)){
  replace(name,String(oldSource.bytes),String(newSource.bytes),1);
  replace(name,oldSource.sha256,newSource.sha256,1);
 }
 if(["build_admission.py","original16/build_admission.py"].includes(name))replace(name,"31671","32729",2);
}
const oldSubCommon='COMMON = {"bytes":6299,"sha256":"43cdffe1356f72a7f3faeb6422a18dc5ab135a517999f791d157bed1a784e3b8"}';
const nativeCommon=U.identity(input.complete_native_common);
need(same(nativeCommon,native.local_inputs["common.py"]),"whole new native common");
replace("original16/build_admission.py",oldSubCommon,"COMMON = "+JSON.stringify(nativeCommon),1);
const priorBinding=old.local_inputs["original16/build_admission.py"],newBinding=U.identity(files["original16/build_admission.py"]);
replace("original16/controller.py","BINDING="+JSON.stringify(priorBinding),"BINDING="+JSON.stringify(newBinding),1);
const wrap="check_source.py";
replace(wrap,oldCommon.sha256,newCommon.sha256,1);
replace(wrap,'PARENT_NAMESPACE="tests/main3884_call_forwarders_public48_v1"','PARENT_NAMESPACE="'+oldNS+'"',1);
replace(wrap,'"d55c09edd8c77e1924d14a832266094072d8769e"','"'+input.original_template_commit+'"',1);
replace(wrap,oldNative,newNative,1);
replace(wrap,"heptatorch.main3908.dptr-inline.","heptatorch.main3908.exp.");
replace(wrap,"FAIL_COMPLETE_DPTR_INLINE_ORIGINAL48_SOURCE","FAIL_COMPLETE_EXP_ORIGINAL48_SOURCE",1);
replace(wrap,"PASS_COMPLETE_MAIN3908_DPTR_INLINE_ORIGINAL48_APPLICATION_SOURCE_ONLY","PASS_COMPLETE_MAIN3908_EXP_ORIGINAL48_APPLICATION_SOURCE_ONLY",1);
replace(wrap,'"PASS_COMPLETE_MAIN3908_ORIGINAL48_APPLICATION_SOURCE_ONLY"','"PASS_COMPLETE_MAIN3908_DPTR_INLINE_ORIGINAL48_APPLICATION_SOURCE_ONLY"',1);
replace(wrap,'"inline-source-derivation.json"','"exp-source-derivation.json"');
replace(wrap,'len(parent["files"])==53','len(parent["files"])==54',1);
replace(wrap,'len(c["local_inputs"])==54','len(c["local_inputs"])==55',1);
replace(wrap,"all53 original complete3908 local files","all54 original complete Dptr3908 local files",1);
replace(wrap,"all54 current files and entire derivation","all55 current files and entire derivation",1);
replace(wrap,"accepted=True,external_calls=31671","accepted=True,external_calls=32729",1);
replace(wrap,"Bind the complete inline3908 application, then execute the unchanged3908 parent source gate.","Bind the complete Exp3908 application, then execute the unchanged Dptr3908 parent source gate.",1);
for(const p of ["f32step16","f64step16"]){
 const name=p+"/source-lock.json",value=JSON.parse(files[name]);
 need(value.files.length===6,"whole six-file profile lock "+p);
 for(const row of value.files)if(row.path==="native.py"){const now=U.identity(files[p+"/native.py"]);row.bytes=now.bytes;row.sha256=now.sha256;}
 replace(name,files[name],encoded(value),1);
}
const subName="original16/contract.json",oldSub=JSON.parse(originals[subName]),sub=clone(oldSub);
sub.namespace=NS+"/original16";sub.native_namespace=newNative;sub.source=clone(newSource);
sub.source_publication=native.source_publication_commit;
sub.source_preflight_publication=native.source_preflight_actual_receipt.publication;
sub.native_contract=U.identity(input.complete_native_contract);sub.execution_enabled=false;
sub.actual_source_preflight=clone(native.source_preflight_actual_receipt);
sub.actual_runtime_image=null;sub.workflow_path=native.workflow_path;sub.current_HIA_source_changed=true;
sub.native_producer_files=Object.fromEntries(Object.entries(native.local_inputs).map(([n,p])=>[newNative+"/"+n,clone(p)]));
sub.native_producer_files[newNative+"/contract.json"]=U.identity(input.complete_native_contract);
for(const name of Object.keys(sub.files))if(files["original16/"+name]!==undefined)sub.files[name]=U.identity(files["original16/"+name]);
replace(subName,files[subName],encoded(sub),1);
replace("README.md",files["README.md"],input.complete_new_README,1);
const c=clone(old);c.schema="heptatorch.main3908.exp.original48.application-contract.v1";c.namespace=NS;
c.source=clone(newSource);c.execution_enabled=false;c.source_preflight_actual_receipt=clone(native.source_preflight_actual_receipt);
c.native_producer={namespace:newNative,publication:null,contract:U.identity(input.complete_native_contract),
 source_publication:native.source_publication_commit,original_parent_producer_publication:input.original_template_commit};
c.workflow_path=native.workflow_path;c.source_contract=U.identity(input.complete_native_contract);
c.original_global_source_prediction=clone(native.original_global_source_prediction);c.source_call_prediction=clone(native.source_call_prediction);
c.scope="ALL48_UNCHANGED_ORIGINAL_CASES_REQUIRED_ON_EACH_NEW_EXP3908_COLD_IMAGE";
c.original_adam16_replay.namespace=sub.namespace;c.original_adam16_replay.contract=U.identity(files[subName]);c.original_adam16_replay.current_HIA_source_changed=true;
c.workflow_derivation_parent={publication:input.original_template_commit,path:old.workflow_path,identity:input.original_workflow_identity};
c.preserved_parent_global_source_prediction=clone(old.original_global_source_prediction);
c.parent_application={namespace:oldNS,publication:input.original_template_commit,contract:U.identity(input.complete_original_contract),files:clone(old.local_inputs)};
c.application_execution_boundary.current_original_ELF_relocation_rows_per_side=32729;
c.preserved_inline_source_derivation=clone(old.source_derivation);
c.source_base_is_distinct_from_application_template={native_source_parent:clone(native.composition_parent),
 application_source_template:{namespace:oldNS,publication:input.original_template_commit,source:clone(old.source)},
 old_image_qualification_transferred:false};
c.exp_affected_callsite_regression_is_separate={all48_original_cases_preserved:true,
 exact_exp_call_sites:17,native_caller_regressions_qualified:false,
 cannot_replace_exp_callsite_regression_gate_with_this_application:true};
const unchanged=[],derived=[];
function inverse(text,rows){
 for(const r of [...rows].reverse()){
  need(same(U.identity(text),r.whole_after),"inverse full identity");
  const delta=r.after.length-r.before.length;
  for(let i=r.positions.length-1;i>=0;i--){const at=r.positions[i]+i*delta;need(text.slice(at,at+r.after.length)===r.after,"inverse exact coordinate");text=text.slice(0,at)+r.before+text.slice(at+r.after.length);}
  need(same(U.identity(text),r.whole_before),"inverse previous identity");
 }return text;
}
for(const name of Object.keys(old.local_inputs)){
 if(name==="check_source.py")continue;
 if(edits[name]?.length){need(inverse(files[name],edits[name])===originals[name],"whole reverse "+name);derived.push({name,complete_before:originals[name],complete_after:files[name],before_identity:old.local_inputs[name],after_identity:U.identity(files[name]),edits:edits[name]});}
 else unchanged.push(name);
}
need(inverse(files[wrap],edits[wrap])===originals[wrap],"complete wrapper inverse");
function observer(text){const start=text.indexOf("def observe("),end=text.indexOf("\ndef main(",start);need(start>=0&&end>start,"entire observer range");return text.slice(start,end);}
for(const p of ["f32step16","f64step16","original16"])need(observer(originals[p+"/native.py"])===observer(files[p+"/native.py"]),"entire original observer unchanged "+p);
for(const n of ["original16/compare.py","original16/public_wire.py","original16/run_native.py","basis-resource.py","basis-supervisor.py","original16/basis-resource.py","original16/basis-supervisor.py",...["f32step16","f64step16"].flatMap(p=>["reader.py","public_wire.py","compare_component.py"].map(n=>p+"/"+n))])need(files[n]===originals[n],"whole numeric/wire/resource implementation unchanged "+n);
for(const key of ["comparison","public_fields","archived_reference_fields","original_resource_limits","effective_resource_child_timeout_seconds","outer_phase_timeout_seconds","original_wire_request_response_timeout_seconds","original_wire_finish_timeout_seconds","original_comparator_negative_controls","profiles","historical_inputs","historical_git_blobs","historical_sparse_paths","historical_reference","expected_populations","combined_expected_populations"])need(same(c[key],old[key]),"unchanged original application boundary "+key);
const contractFields=clone(c);delete contractFields.local_inputs;delete contractFields.source_derivation;
const ledger={schema:"heptatorch.main3908.exp.original48.complete-source-derivation.v1",
 parent_contract:U.identity(input.complete_original_contract),parent_source:clone(old.source),source:clone(newSource),
 complete_derived_sources:derived,complete_unchanged_sources:unchanged,
 complete_candidate_source_wrapper:U.identity(files[wrap]),complete_candidate_contract_fields:contractFields};
files["exp-source-derivation.json"]=encoded(ledger);
c.local_inputs=Object.fromEntries(Object.keys(old.local_inputs).map(n=>[n,files[n]!==undefined?U.identity(files[n]):clone(old.local_inputs[n])]));
c.local_inputs["exp-source-derivation.json"]=U.identity(files["exp-source-derivation.json"]);
c.source_derivation=c.local_inputs["exp-source-derivation.json"];
files["contract.json"]=encoded(c);
const changed=Object.keys(files).filter(n=>n==="contract.json"||n==="exp-source-derivation.json"||files[n]!==originals[n]);
const rows=Object.entries(c.local_inputs).map(([name,pin])=>({path:NS+"/"+name,...pin,original_blob_sha:unchanged.includes(name)?roster.get(name).blob_sha:null,kind:unchanged.includes(name)?"UNCHANGED_COMPLETE_ORIGINAL_FILE":"COMPLETE_NEW_SOURCE"}));
need(rows.length===55&&new Set(rows.map(r=>r.path)).size===55,"complete55 candidate files");
need(!c.execution_enabled&&!sub.execution_enabled&&!native.native_execution_enabled,"all new native/application activations remain false");
need(c.current_runtime_image===null&&c.current_runtime_ELF===null&&c.current_runtime_stack===null&&c.old_image_qualification_inherited===false,"no old runtime image qualification");
return {schema:"heptatorch.main3908.exp.original48.application-derivation-result.v1",status:"PASS_COMPLETE_SOURCE_DERIVATION_ONLY",
 checks,check_count:checks.length,files:Object.fromEntries(changed.map(n=>[n,files[n]])),complete_all_source_texts:files,
 complete_candidate_local_roster:rows,complete_contract_before:input.complete_original_contract,complete_contract_after:files["contract.json"],
 complete_wrapper_before:originals[wrap],complete_wrapper_after:files[wrap],complete_wrapper_edits:edits[wrap],
 complete_source_derivation:ledger,complete_contract:c,
 unchanged_file_names:unchanged,derived_file_names:derived.map(x=>x.name),
 actual_native_execution:false,actual_Python_execution:false,actual_Torch_execution:false,actual_old_reference_payload_reads:0};
}