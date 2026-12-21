function createLinearF64Consumers(U){
"use strict";
function need(ok,m){if(!ok)throw new Error(m);}
function transform(raw,changes){
 let after=raw;const edits=[];
 for(const [before,value,label]of changes){
   need(before.length&&before!==value,"nontrivial change");
   const positions=[];let at=0;while((at=after.indexOf(before,at))>=0){positions.push(at);at+=before.length;}
   if(!positions.length)continue;
   const previous=after;after=after.split(before).join(value);
   let inverse=after;for(let j=positions.length-1;j>=0;j--){const p=positions[j]+j*(value.length-before.length);
    need(inverse.slice(p,p+value.length)===value,"after coordinate "+label);
    inverse=inverse.slice(0,p)+before+inverse.slice(p+value.length);}
   need(inverse===previous,"whole inverse "+label);edits.push({before,after:value,positions,occurrences:positions.length,label});
 }
 return{before:raw,after,edits};
}
const names=[
 ["public_tensor_linear_main3908_v1","public_tensor_linear_f64_main3908_v1","own public namespace"],
 ["main3908_optimizer_native_v1","main3908_linear_f64_native_v1","own native namespace"],
 ["heptatorch.linear.source-component-contract.v1","heptatorch.linear-f64.source-component-contract.v1","source contract schema"],
 ["heptatorch.public.linear.","heptatorch.public.linear-f64.","own public report schema"],
 ["heptatorch.linear.joint3924.","heptatorch.linear-f64.joint3940.","own regression schema"],
 ["_optimizer_admit.py","_linear_f64_admit.py","new image reader"],
 ["optimizer-native-source-contract.json","linear-f64-native-source-contract.json","new template"],
 ["optimizer-state-source-spec.json","linear-f64-source-spec.json","new source spec"],
 ["optimizer-state-runtime.json","linear-f64-runtime.json","new inactive profile"],
 ["optimizer3924","linear3940","own image schema"],
 ["OWN3924","OWN3940","own image activation"],["own3924","own3940","own image description"],
 ["joint3924","joint3940","own joint image"],
 ["PASS_LINEAR_SOURCE_INSTALLATION_NEW_IMAGE_ADMITTED_UNEXECUTED","PASS_LINEAR_F64_SOURCE_INSTALLATION_NEW_IMAGE_ADMITTED_UNEXECUTED","installation result identity"]];
function derive(I){
 const files={},ledger=[];
 function save(name,r){files[name]=r.after;ledger.push({name,...r});}
 const common=transform(I.common,names);save("common.py",common);
 const oldHash=U(I.common).sha256,newHash=U(common.after).sha256;
 const general=names.concat([[oldHash,newHash,"whole common digest"]]);
 save("install.py",transform(I.installer,general));
 save("backends.py",transform(I.backends,[
 ['    class NativeBackend(Parent.NativeBackend):\n', '    class NativeBackend(Parent.NativeBackend):\n'+I.native_backend_methods,"three explicit native64 adapters"],
 ['    class TorchBackend(Parent.TorchBackend):\n', '    class TorchBackend(Parent.TorchBackend):\n'+I.reference_backend_methods,"three pinned Torch64 adapters"]]));
 files["scenarios.py"]=I.scenarios+I.f64_scenarios;
 ledger.push({name:"scenarios.py",before:I.scenarios,after:files["scenarios.py"],
  edits:[{label:"append26 own3940 cases; all17 parent definitions intact",before:"",after:I.f64_scenarios,positions:[I.scenarios.length],occurrences:1}]});
 const numeric=[
 ["LINEAR44","LINEAR70","complete70 result status"],["Actual44","Actual70","complete70 description"],
 ["COMPLETE44","COMPLETE70","complete70 observation status"],
 ["==44","==70","all70 exact counts"],["!=44","!=70","all70 exact counts"],
 ["==88","==140","all140 exact comparisons"],
 ["all44","all70","all70 descriptions"],["complete44","complete70","all70 descriptions"],
 ["ordered44","ordered70","all70 description"],
 ["all88","all140","all140 comparisons"],
 ["own3924","own3940","own3940"],
 ["len(linear_cases.CASE_NAMES)!=17","len(linear_cases.CASE_NAMES)!=43","preserved17 plus26"],
 ["all17 new Linear/Generator cases","all43 F32/Float64 Linear/Generator cases","preserved17 plus26"],
 ["new17","new43","case group"],
 ["all17 Linear/Generator shared scenarios","all43 F32/Float64 Linear/Generator shared scenarios","case group"],
 ["new_Linear_Generator_cases=17","new_Linear_Generator_cases=43","case population"],
 ["actual_Linear_Generator_cases=17","actual_Linear_Generator_cases=43","case population"],
 ["actual_Linear_Generator_comparisons=34","actual_Linear_Generator_comparisons=86","case population"],
 ["MODULE27_LINEAR17","MODULE27_LINEAR43","case population"],
 [JSON.stringify(I.old_source),JSON.stringify(I.source),"exact new source identity"]];
 for(const name of ["regression","worker","runner"]){
   const r=transform(I[name],general.concat(numeric));
   save(name==="runner"?"run.py":name+".py",r);
 }
 const rr=transform(I.reader,general.concat(numeric,[
 ['def bind_expected_native_error(C,row,owners):','def bind_expected_native_error(C,row,owners,allowed=(5,6)):','original default refusal bounds remain'],
 ['and row["native_status"] in (5,6) and not selected[-1]["records"]','and row["native_status"] in allowed and not selected[-1]["records"]','explicit per-new-case refusal status'],
 ['refusal_bindings.append(bind_expected_native_error(C,error,owners))',
  'allowed = tuple(spec["new_native_refusals"].get(row["id"], (5, 6)))\n                refusal_bindings.append(bind_expected_native_error(C,error,owners,allowed))','four new fixed refusal cases only'],
 ['len(refusal_bindings)==2 and generator_bindings','len(refusal_bindings)==6 and generator_bindings','original2 plus own4 refusal outcomes'],
 ['both expected native refusals','all six expected native refusals','complete refusal description']]));
 save("readback.py",rr);
 files["reader_controls.py"]=I.reader_controls;
 ledger.push({name:"reader_controls.py",before:I.reader_controls,after:I.reader_controls,edits:[]});

 const cr=transform(I.controls,[
 ['changed={"Runtime":{"__init__","_release_locked","close"},"Tensor":set(),"NativeError":set()}',
 'changed={"Runtime":{"_load","linear","_retain_grad","_uniform"},"Tensor":{"__init__"},"NativeError":set()}',
 "explicit whole F32 parent method delta"],
 ['            need(len(found)==1 and ast.get_source_segment(parent_nn_raw,node)==\n                 ast.get_source_segment(nn_raw,found[0]),"complete unchanged Module definition "+node.name)',
 '            need(len(found)==1,"one complete retained Module definition "+node.name)\n            if node.name == "Linear":\n                before_methods=methods(before_nn,"Linear")\n                after_methods=methods(after_nn,"Linear")\n                need(set(before_methods)==set(after_methods),"complete unchanged Linear method census")\n                for key,prior in before_methods.items():\n                    if key[0] != "__init__":\n                        need(ast.get_source_segment(parent_nn_raw,prior)==ast.get_source_segment(nn_raw,after_methods[key]),\n                             "whole original Linear method "+key[0])\n            else:\n                need(ast.get_source_segment(parent_nn_raw,node)==ast.get_source_segment(nn_raw,found[0]),\n                     "complete unchanged Module definition "+node.name)',
 "exact unchanged Module classes and Linear methods"],
 ['    # Compile the exact helper to ensure that the new import is a real Python',
 I.f64_uniform_controls+'\n    # Compile the exact helper to ensure that the new import is a real Python',
 "meaningful full-width native68 argument and Version controls"]
 ]);
 save("source_controls.py",cr);
 return{schema:"heptatorch.linear-f64.consumer-source-derivation.v1",status:"SOURCE_ONLY",
 complete_files:files,complete_before_after:ledger,old_Module_cases:27,old_Linear_cases:17,
 new_F64_cases:26,complete_shared_cases:70,required_exact_comparisons:140,
 actual_CPython:false,actual_native:false,actual_Torch:false};
}
return{derive};
}
