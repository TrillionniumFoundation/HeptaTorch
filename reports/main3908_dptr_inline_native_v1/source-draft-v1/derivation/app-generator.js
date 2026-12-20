function derive3908DptrApplication(input,U){
"use strict";
const id=x=>U.identity(x),clone=x=>JSON.parse(JSON.stringify(x)),dump=x=>JSON.stringify(x,null,2)+"\n",need=(v,m)=>{if(!v)throw Error(m);};
const B=input.complete_parent_files,old=JSON.parse(B["contract.json"]),native=JSON.parse(input.complete_native_contract),ns=input.namespaces;
const source=native.candidate,out={},deriv=[];
function editor(name){let raw=B[name];need(typeof raw==="string","complete original "+name);const edits=[];return{
 all(before,after,label){need(before&&before!==after,"distinct exact edit "+name);const positions=[];let at=0;while((at=raw.indexOf(before,at))>=0){positions.push(at);at+=before.length;}need(positions.length>0,"found "+name+" "+label);const prior=id(raw);raw=raw.split(before).join(after);edits.push({before,after,positions,occurrences:positions.length,whole_before:prior,whole_after:id(raw),label});return this;},
 one(before,after,label){need(raw.split(before).length===2,"one "+name+" "+label);return this.all(before,after,label);},
 replaceWhole(after,label){if(after!==raw)this.one(raw,after,label);return this;},
 done(){let reverse=raw;for(const r of [...edits].reverse()){const delta=r.after.length-r.before.length;need(JSON.stringify(id(reverse))===JSON.stringify(r.whole_after),"inverse entire state "+name);for(let i=r.positions.length-1;i>=0;i--){const at=r.positions[i]+i*delta;need(reverse.slice(at,at+r.after.length)===r.after,"inverse coordinate "+name);reverse=reverse.slice(0,at)+r.before+reverse.slice(at+r.after.length);}need(JSON.stringify(id(reverse))===JSON.stringify(r.whole_before),"inverse original state "+name);}need(reverse===B[name],"whole original inverse "+name);out[name]=raw;if(edits.length)deriv.push({name,complete_before:B[name],complete_after:raw,before_identity:id(B[name]),after_identity:id(raw),edits,whole_coordinate_inverse:true});return raw;}
};}
const oldSourceCompact=JSON.stringify(old.source),newSourceCompact=JSON.stringify(source);
const common=editor("common.py").one("SOURCE="+oldSourceCompact,"SOURCE="+newSourceCompact,"whole current source")
.one('"heptatorch.main3908.forwarders.original48.application-contract.v1"',
'"heptatorch.main3908.dptr-inline.original48.application-contract.v1"',"distinct source contract").done();
const commonPin=id(common),oldCommonPin=id(B["common.py"]),nativeCommonPin=native.local_inputs["common.py"];
for(const name of ["build_admission.py","controller.py","run_native.py","reference.py"]){
 const e=editor(name).all(oldCommonPin.sha256,commonPin.sha256,"entire local common module");
 if(name==="build_admission.py"){
  e.all("heptatorch.main3908.call-forwarders.actual-native-build-run.v1","heptatorch.main3908.dptr-inline.actual-native-build-run.v1","exact new registry schema");
  e.all("PASS_COMPLETE_MAIN3908_STRICT_RELOCATION_DOUBLE_COLD_BUILD_ONLY","PASS_COMPLETE_MAIN3908_DPTR_INLINE_STRICT_RELOCATION_DOUBLE_COLD_BUILD_ONLY","exact new native registry status");
  e.all("32732","31671","complete actual new ELF count");
 }
 if(name!=="reference.py"){
  if(B[name].includes("heptatorch.main3908.same-workspace-application-image-binding.v1"))e.all("heptatorch.main3908.same-workspace-application-image-binding.v1","heptatorch.main3908.dptr-inline.same-workspace-application-image-binding.v1","new whole image-binding schema");
  if(B[name].includes("PASS_CURRENT3908_COMPLETE_SOURCE_TOOL_ELF_AND_DOUBLE_COLD_BINDING_ONLY"))e.all("PASS_CURRENT3908_COMPLETE_SOURCE_TOOL_ELF_AND_DOUBLE_COLD_BINDING_ONLY","PASS_CURRENT3908_DPTR_INLINE_COMPLETE_SOURCE_TOOL_ELF_AND_DOUBLE_COLD_BINDING_ONLY","new whole binding status");
 }
 if(name==="controller.py"){
  e.one('"tests/main3884_call_forwarders_public48_v1"','"'+ns.app+'"',"new same-workspace application");
  e.one("heptatorch.main3908.forwarders.original48.application-contract.v1","heptatorch.main3908.dptr-inline.original48.application-contract.v1","new complete contract");
  e.one("heptatorch.main3908.actual-double-cold-original48.v1","heptatorch.main3908.dptr-inline.actual-double-cold-original48.v1","new complete result schema");
  e.one("PASS_CURRENT3908_ORIGINAL32_AND_ORIGINAL_ADAM16_ON_BOTH_COLD_IMAGES","PASS_CURRENT3908_DPTR_INLINE_ORIGINAL32_AND_ORIGINAL_ADAM16_ON_BOTH_COLD_IMAGES","new exact result");
 }
 e.done();
}
editor("observe_resource.py").one('dict(bytes='+oldCommonPin.bytes+',sha256="'+oldCommonPin.sha256+'")',
'dict(bytes='+commonPin.bytes+',sha256="'+commonPin.sha256+'")',"whole resource-reader helper module").done();
for(const name of ["f32step16/native.py","f64step16/native.py"])
 editor(name).one("SOURCE="+oldSourceCompact,"SOURCE="+newSourceCompact,"complete actual candidate source only").done();
const bindingOld=JSON.parse(B["original16/contract.json"]).native_producer_files["tools/current_runtime/main3884_call_forwarders_native_v1/common.py"];
const binding=editor("original16/build_admission.py")
.one('SOURCE = dict(bytes='+old.source.bytes+',sha256="'+old.source.sha256+'")',
     'SOURCE = dict(bytes='+source.bytes+',sha256="'+source.sha256+'")',"complete current native source")
.one('NAMESPACE = "tools/current_runtime/main3884_call_forwarders_native_v1"','NAMESPACE = "'+ns.native+'"',"current native namespace")
.one("COMMON = "+JSON.stringify(bindingOld),"COMMON = "+JSON.stringify(nativeCommonPin),"whole current native common")
.all("PASS_COMPLETE_MAIN3908_STRICT_RELOCATION_DOUBLE_COLD_BUILD_ONLY","PASS_COMPLETE_MAIN3908_DPTR_INLINE_STRICT_RELOCATION_DOUBLE_COLD_BUILD_ONLY","current run outcome")
.all("PASS_EXACT_MAIN3908_STRICT_RELOCATION_DOUBLE_COLD_BUILD_ONLY","PASS_EXACT_MAIN3908_DPTR_INLINE_STRICT_RELOCATION_DOUBLE_COLD_BUILD_ONLY","current cold outcome")
.all("32732","31671","actual relocation population").done();
for(const name of ["original16/controller.py","original16/archive.py"]){
 const e=editor(name).one("BINDING="+JSON.stringify(id(B["original16/build_admission.py"])),"BINDING="+JSON.stringify(id(binding)),"entire current source/cold binding");
 if(name==="original16/controller.py")e.one('"tests/main3884_call_forwarders_public48_v1/original16"','"'+ns.app+'/original16"',"current subordinate application namespace");
 e.done();
}
editor("original16/native.py").one("SOURCE={'bytes':"+old.source.bytes+",'sha256':'"+old.source.sha256+"'}",
"SOURCE={'bytes':"+source.bytes+",'sha256':'"+source.sha256+"'}","complete current source only").done();
for(const profile of ["f32step16","f64step16"]){
 const lock=JSON.parse(B[profile+"/source-lock.json"]);
 lock.schema="heptatorch.main3908.dptr-inline.complete-original-step-profile-source.v1";
 for(const row of lock.files){const raw=out[profile+"/"+row.path]??B[profile+"/"+row.path];Object.assign(row,id(raw));}
 editor(profile+"/source-lock.json").replaceWhole(dump(lock),"complete six-source lock identities").done();
}
editor("README.md").replaceWhole(input.complete_readme,"independent current scope and activation boundary").done();
const sub=JSON.parse(B["original16/contract.json"]);
sub.namespace=ns.app+"/original16";sub.native_namespace=ns.native;sub.source=source;
sub.source_publication=native.source_publication_commit;sub.source_preflight_publication=native.source_preflight_actual_receipt.publication;
sub.native_contract=id(input.complete_native_contract);sub.execution_enabled=native.native_execution_enabled;
sub.actual_source_preflight=clone(native.source_preflight_actual_receipt);sub.workflow_path=ns.workflow;
sub.qualification="ORIGINAL16_SOURCE_READY_NEW_DPTR_INLINE3908_OBSERVATIONS_PENDING";
sub.native_producer_files=Object.fromEntries(Object.entries(native.local_inputs).map(([n,p])=>[ns.native+"/"+n,p]));
sub.native_producer_files[ns.native+"/contract.json"]=id(input.complete_native_contract);
for(const name of Object.keys(sub.files)){sub.files[name]=id(out["original16/"+name]??B["original16/"+name]);}
editor("original16/contract.json").replaceWhole(dump(sub),"complete exact subordinate native and local source identities").done();
const c=clone(old);
c.schema="heptatorch.main3908.dptr-inline.original48.application-contract.v1";
c.namespace=ns.app;c.source=source;c.execution_enabled=native.native_execution_enabled;
c.source_preflight_actual_receipt=clone(native.source_preflight_actual_receipt);
c.native_producer={namespace:ns.native,publication:input.native_publication,contract:id(input.complete_native_contract),
 source_publication:native.source_publication_commit,
 original_parent_producer_publication:old.native_producer.publication};
c.workflow_path=ns.workflow;c.source_contract=id(input.complete_native_contract);
c.original_global_source_prediction=clone(native.original_global_source_prediction);
c.preserved_parent_global_source_prediction=clone(old.original_global_source_prediction);
c.source_call_prediction=clone(native.source_call_prediction);
c.historical3884_parent_application=clone(old.parent_application);
c.parent_application={namespace:old.namespace,publication:input.parent_publication,
 contract:id(B["contract.json"]),files:clone(old.local_inputs)};
c.scope="ALL48_UNCHANGED_ORIGINAL_CASES_REQUIRED_ON_EACH_NEW_DPTR_INLINE3908_COLD_IMAGE";
c.original_adam16_replay={...old.original_adam16_replay,namespace:sub.namespace,contract:id(out["original16/contract.json"])};
c.workflow_derivation_parent={publication:input.parent_publication,path:input.parent_workflow.path,identity:input.parent_workflow.identity};
c.application_execution_boundary={...old.application_execution_boundary,
 current_original_ELF_relocation_rows_per_side:31671,current_workflow_application_step_installed:false};
c.preserved_forwarder_source_derivation=old.source_derivation;
out["check_source.py"]=input.complete_wrapper_template.replace("__APP_COMMON_SHA__",commonPin.sha256);
need(!out["check_source.py"].includes("__APP_COMMON_SHA__"),"complete wrapper helper pin");
for(const name of Object.keys(old.local_inputs))if(!(name in out))out[name]=B[name];
const changed=new Set(deriv.map(r=>r.name));
need(!changed.has("check_source.py"),"new whole wrapper separate from inherited logic");
const ledger={schema:"heptatorch.main3908.dptr-inline.original48.complete-source-derivation.v1",
 parent_contract:id(B["contract.json"]),parent_source:old.source,source,
 complete_derived_sources:deriv,complete_unchanged_sources:Object.keys(old.local_inputs).filter(n=>n!=="check_source.py"&&!changed.has(n)).sort(),
 complete_candidate_source_wrapper:id(out["check_source.py"]),
 complete_original_source_wrapper:id(B["check_source.py"]),
 complete_candidate_contract_fields:Object.fromEntries(Object.entries(c).filter(([k])=>!["local_inputs","source_derivation"].includes(k))),
 original_numeric_observe_bodies_unchanged:true,original_48_case_objects_unchanged:true,
 original_readers_wires_comparators_unchanged:true,original_resource_limits_unchanged:true,
 actual_Python_executed:false,actual_native_executed:false,qualification:"SOURCE_ONLY"};
out["inline-source-derivation.json"]=dump(ledger);
c.source_derivation=id(out["inline-source-derivation.json"]);
c.local_inputs=Object.fromEntries(Object.keys(out).sort().map(n=>[n,id(out[n])]));
out["contract.json"]=dump(c);
need(Object.keys(out).length===55&&Object.keys(c.local_inputs).length===54,"complete new55-file population");
for(const profile of ["f32step16","f64step16","original16"]){
 need(out[profile+"/cases.json"]===B[profile+"/cases.json"],"unchanged full case fixture "+profile);
 const body=s=>s.slice(s.indexOf("def observe("),s.indexOf("\ndef main(",s.indexOf("def observe(")));
 need(body(out[profile+"/native.py"])===body(B[profile+"/native.py"]),"entire original observe body "+profile);
}
for(const name of ["original16/compare.py","original16/public_wire.py","original16/run_native.py",
"f32step16/reader.py","f32step16/public_wire.py","f32step16/compare_component.py",
"f64step16/reader.py","f64step16/public_wire.py","f64step16/compare_component.py",
"basis-resource.py","basis-supervisor.py","original16/basis-resource.py","original16/basis-supervisor.py"]){
 need(out[name]===B[name],"unchanged complete numerical/resource boundary "+name);
}
return {schema:"heptatorch.main3908.dptr-inline.complete-original48-application-derivation.v1",
 complete_files:out,complete_source_derivation:ledger,complete_parent_contract:B["contract.json"],
 complete_current_contract:out["contract.json"],source,parent_source:old.source,
 complete_all_original_case_objects_unchanged:true,complete_original_observe_readers_comparators_unchanged:true,
 actual_Python_executed:false,actual_native_executed:false,qualification:"SOURCE_ONLY"};
}