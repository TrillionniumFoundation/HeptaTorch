function createLinearF64NativeAdapter(U) {
"use strict";
const compact=v=>JSON.stringify(v), clone=v=>JSON.parse(compact(v));
function need(ok,m){if(!ok)throw new Error(m);}
function editAll(state,before,after,label){
 need(typeof before==="string"&&before.length>0&&before!==after,label+": meaningful edit");
 let positions=[],at=0;
 while((at=state.raw.indexOf(before,at))!==-1){positions.push(at);at+=before.length;}
 if(!positions.length)return;
 const previous=state.raw;
 state.raw=state.raw.split(before).join(after);
 state.edits.push({label,before,after,occurrences:positions.length,positions});
 let restored=state.raw, shift=0;
 for(let j=positions.length-1;j>=0;j--){
   const pos=positions[j]+j*(after.length-before.length);
   need(restored.slice(pos,pos+after.length)===after,label+": exact after coordinate");
   restored=restored.slice(0,pos)+before+restored.slice(pos+after.length);
 }
 need(restored===previous,label+": full reverse");
}
function rewrite(raw,extra=[]){
 const state={raw,edits:[]};
 const changes=[
 ["main3908_optimizer_native_v1","main3908_linear_f64_native_v1"],
 ["main3908-optimizer-state-v1","main3908-linear-f64-v1"],
 ["heptatorch.main3908.optimizer-state-native.v1","heptatorch.main3908.linear-f64-native.v1"],
 ["optimizer3924","linear3940"],["OPTIMIZER3924","LINEAR3940"],
 ["3924","3940"],["3935","3951"],["3952","3968"],
 ["43728","43937"],["32638","32758"],["43736","43945"],["32645","32765"],
 ...extra];
 for(const [a,b]of changes)editAll(state,a,b,a);
 return state;
}
function derive(I){
 const beforeContract=JSON.parse(I.contract_raw), out={}, records=[];
 const names=Object.keys(beforeContract.local_inputs);
 need(names.length===14&&names[0]==="common.py","original fourteen local native inputs and deterministic order");
 const common=rewrite(I.native_files["common.py"]);
 out["common.py"]=common.raw;
 records.push({file:"common.py",before:I.native_files["common.py"],after:common.raw,edits:common.edits});
 const commonId=U(common.raw), beforeCommon=beforeContract.local_inputs["common.py"];
 for(const name of names.slice(1)){
   const r=rewrite(I.native_files[name],[[beforeCommon.sha256,commonId.sha256]]);
   out[name]=r.raw;records.push({file:name,before:I.native_files[name],after:r.raw,edits:r.edits});
 }
 const C=clone(beforeContract);
 C.schema="heptatorch.main3908.linear-f64-native.v1"; C.profile="main3908-linear-f64-v1";
 C.status="SOURCE_TEMPLATE_OWN3940_IMAGE_REQUIRED";
 C.source_contract={...I.source_contract_pin,path:"tools/current_runtime/main3908_linear_f64_source_v1/contract.json"};
 C.source_checker={...I.source_checker_pin,path:"tools/current_runtime/main3908_linear_f64_source_v1/check_source.py"};
 C.candidate_source=clone(I.source);C.candidate_manifest=clone(I.manifest_pin);
 Object.assign(C.source_population,{previous_Optimizer_core_functions:3924,candidate_core_functions:3940,
 whole_unchanged_units:58,changed_units:6,all_calls:43937,external_calls:32758,
 qualification_only_all_calls:43945,qualification_only_external_calls:32765});
 C.source_publication=null;
 C.parent_SOURCE_publication="297d0433dd21be05cdb374dd7c802938ab8bd50b";
 C.parent_native_contract={...U(I.contract_raw),source_publication:beforeContract.source_publication,
  actual_native_qualification_inherited:false};
 C.local_inputs=Object.fromEntries(names.map(n=>[n,U(out[n])]));
 for(const [role,pin]of Object.entries(C.reference_inputs)){
   const name=pin.path.split("/").pop();
   C.reference_inputs[role]={path:"tools/current_runtime/main3908_linear_f64_native_v1/"+name,...U(out[name])};
 }
 C.semantics.lowlevel_gate="fresh3940 image, retained original60200/Owner gates only";
 C.semantics.Linear_F64="separate actual public binary64 affine/initialization gate required";
 C.scope.Linear_F64_application_qualification=false;
 C.scope.arbitrary_F64_DAG_qualification=false;
 C.scope.multilayer_F64_qualification=false;
 C.required_future_native_evidence=beforeContract.required_future_native_evidence.map(t=>
  rewrite(t).raw);
 C.required_future_native_evidence.push("separate public Float64 Linear/Generator actual numerical, Saved-Version, retained gradient and complete Owner journal comparison");
 C.qualification.actual_Python=false;C.qualification.actual_compiler=false;
 C.qualification.actual_native=false;C.qualification.actual_Torch=false;
 C.qualification.native_image=null;
 C.native_execution_enabled=false;C.actual_source_qualification=null;C.actual_native_image=null;C.native_qualification=null;
 const sourceBefore=beforeContract.candidate_source;
 const ar=rewrite(I.admission_raw,[
 [JSON.stringify({bytes:beforeCommon.bytes,sha256:beforeCommon.sha256}).replace(/:/g,": ").replace(/,/g,", "),
  JSON.stringify({bytes:commonId.bytes,sha256:commonId.sha256}).replace(/:/g,": ").replace(/,/g,", ")],
 [JSON.stringify(sourceBefore).replace(/:/g,": ").replace(/,/g,", "),JSON.stringify(I.source).replace(/:/g,": ").replace(/,/g,", ")]]);
 need(ar.raw.includes(commonId.sha256)&&ar.raw.includes(I.source.sha256),"admitter complete common and source identities updated");
 need(!ar.raw.includes(sourceBefore.sha256)&&!ar.raw.includes(beforeCommon.sha256),"admitter no old active source hash");
 const suffix='        Module_application_qualified=False, Optimizer_application_qualified=False,';
 need(ar.raw.includes(suffix),"original admission application boundary");
 editAll(ar,suffix,suffix+"\n        Linear_F64_application_qualified=False, arbitrary_F64_DAG_qualified=False,","separate new application hold");
 records.push({file:"_linear_f64_admit.py",before:I.admission_raw,after:ar.raw,edits:ar.edits});
 const contractRaw=JSON.stringify(C,null,2)+"\n";
 return {schema:"heptatorch.linear-f64.native-adapter-derivation.v1",status:"SOURCE_ONLY",
 complete_native_files:out,complete_native_contract:C,complete_native_contract_raw:contractRaw,
 complete_admission_source:ar.raw,complete_source_edits:records,
 complete_contract_before:I.contract_raw,complete_contract_after:contractRaw,
 original_local_order:names,actual_CPython:false,actual_native:false,actual_Torch:false};
}
return {derive};
}