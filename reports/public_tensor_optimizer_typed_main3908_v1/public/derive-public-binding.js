"use strict";
function bindTypedOptimizerPublic(I,U,G){
 const output={},edits=[],check=[],need=(x,m)=>{if(!x)throw Error(m);check.push(m);};
 const enc=o=>JSON.stringify(o,null,2)+"\n",id=r=>({blob_sha:G(r,U),...U.identity(r)}),small=r=>U.identity(r);
 function edit(name,raw,a,b,label){const count=raw.split(a).length-1;if(!count)return raw;
  edits.push({name,label,before:a,after:b,count});return raw.split(a).join(b);}
 function profile(name,raw){
  for(const[a,b,label]of[
   ["heptatorch.main3908.optimizer-state-native.v1","heptatorch.main3908.optimizer-typed-state-native.v1","new image contract"],
   ["main3908_optimizer_native_v1","main3908_optimizer_typed_native_v1","new native namespace"],
   ["heptatorch.public.optimizer3924.","heptatorch.public.optimizer3924.typed-state.","new public receipts"],
   ["heptatorch.optimizer3924.","heptatorch.optimizer3924.typed-state.","new low-level receipts"],
   ["main3908-optimizer-state-v1","main3908-optimizer-typed-state-v1","exact typed profile"],
   ["public-tensor-optimizer-main3908-v1","public-tensor-optimizer-typed-main3908-v1","typed public profile"],
   ["main3908-exp-state60200-optimizer60201-60202","main3908-exp-state60200-optimizer60201-typed60202","typed native variant"],
   ["OPTIMIZER3924","OPTIMIZER_TYPED3924","distinct result name"]
  ])raw=edit(name,raw,a,b,label);
  for(const[a,b]of [["43728","43729"],["32638","32639"],["32645","32646"]])
   raw=edit(name,raw,a,b,"new exact image count");
  const old=I.parent_spec.source,now=I.native_contract.candidate_source;
  raw=edit(name,raw,String(old.bytes),String(now.bytes),"source size");
  raw=edit(name,raw,old.sha256,now.sha256,"complete source identity");
  return raw;
 }
 for(const[name,body]of Object.entries(I.optimizer_after)){
  const old=I.optimizer_before[name];let reversed=body;
  for(const e of I.optimizer_edits.filter(e=>e.name===name).reverse()){
   need(reversed.split(e.after).length-1===(e.count||1),"optimizer inverse multiplicity "+e.label);
   reversed=reversed.split(e.after).join(e.before);
  }
  need(reversed===old,"complete optimizer parent "+name);
  output["heptatorch/"+(name==="optim"?"optim.py":"_optimizer/"+name+".py")]=body;
 }
 for(const[name,body]of Object.entries(I.unchanged_package))output[name]=body;
 const admitName="heptatorch/_optimizer_admit.py";
 let admit=profile(admitName,I.admit);
 admit=edit(admitName,admit,JSON.stringify(small(I.old_common)).replaceAll(",",", "),
    JSON.stringify(small(I.new_common)).replaceAll(",",", "),"whole new native common");
 // Original _COMMON uses a space after colon as well.
 const oldLine=I.admit.match(/^_COMMON = .+$/m)[0],newLine="_COMMON = "+JSON.stringify(small(I.new_common));
 admit=edit(admitName,admit,oldLine,newLine,"exact native common constant");
 output[admitName]=admit;
 const spec=JSON.parse(JSON.stringify(I.parent_spec));
 spec.schema="heptatorch.public.optimizer3924.typed-state.source-spec.v1";
 spec.profile="main3908-optimizer-typed-state-v1";
 spec.source=I.native_contract.candidate_source;
 spec.native_variant="main3908-exp-state60200-optimizer60201-typed60202";
 spec.native_contract_template.identity=small(I.native_contract_raw);
 spec.helper_sources.admit.identity=small(admit);
 spec.scope.optimizer.dtype={SGD:["F32"],AdamW:["F32","F64","mixed F32/F64"]};
 spec.scope.optimizer.scalar_step="original independent default scalar0/4; loaded Tensor step keeps dtype";
 spec.scope.optimizer.moment_dtype="exact destination parameter dtype through native60018 and typed60202";
 spec.scope.optimizer.unsupported_state_aliases="same Tensor node as parameter or another state field";
 spec.new_population={core_functions:3924,all_calls:43729,external_calls:32639,
  probe_external_calls:32646,changed_units:1,whole_unchanged_units:63};
 spec.optimizer_public_profile="public-tensor-optimizer-typed-main3908-v1";
 spec.optimizer_sources=Object.fromEntries(Object.keys(spec.optimizer_sources).map(name=>
  [name,small(output["heptatorch/"+name])]));
 spec.optimizer_source_ready=I.typed_source_ready;
 spec.publication={typed_HIA_SOURCE:null,parent_HIA:"16dcd48c6f5a58fcfd2dc81f234ea73c3157be76",
  Module_SOURCE_parent:"250cda96e3861cb7fedc30c9fd793936985b0528",Module_native_result_inherited:false};
 const specName="heptatorch/profiles/optimizer-state-source-spec.json";
 output[specName]=enc(spec);
 let runtime=profile("heptatorch/tensors.py",I.runtime);
 const oldSpec=I.runtime.match(/^_SPEC = .+$/m)[0];
 runtime=edit("heptatorch/tensors.py",runtime,oldSpec,"_SPEC = "+JSON.stringify(small(output[specName])),
  "whole installed new source spec");
 output["heptatorch/tensors.py"]=runtime;
 const pending=JSON.parse(I.pending);
 pending.schema="heptatorch.public.optimizer3924.typed-state.runtime-profile.v1";
 pending.profile=spec.profile;pending.spec=small(output[specName]);
 need(pending.activation===null&&pending.native===null,"no old image carried by pending profile");
 output["heptatorch/profiles/optimizer-state-runtime.json"]=enc(pending);
 output["heptatorch/profiles/optimizer-native-source-contract.json"]=I.native_contract_raw;
 for(const[name,before]of [[admitName,I.admit],["heptatorch/tensors.py",I.runtime]]){
  let r=output[name];
  for(const e of edits.filter(e=>e.name===name).reverse()){
   need(r.split(e.after).length-1===e.count,"whole binding inverse "+name+"/"+e.label);
   r=r.split(e.after).join(e.before);
  }
  need(r===before,"full Runtime/admit inverse "+name);
 }
 need(output["heptatorch/nn.py"]===I.unchanged_package["heptatorch/nn.py"],"Module body unchanged");
 need(Object.keys(output).length===22,"whole22 installed package files");
 need(output["heptatorch/tensors.py"].includes(
  'self._proof["actual_ELF_relocation_rows_per_cold"] == 32639'),"new image strict ELF join");
 need(output[admitName].includes("relocations == 32646 < 32768"),"separate original probe limit");
 return{schema:"heptatorch.typed-optimizer-public-binding.v1",status:"PASS_SOURCE_BINDING_ONLY",
  complete_before:{runtime:I.runtime,admit:I.admit,spec:enc(I.parent_spec),pending:I.pending,
   optimizer:I.optimizer_before},
  output,complete_edits:edits,complete_optimizer_edits:I.optimizer_edits,
  complete_checks:check,checks:check.length,
  installed_package:Object.fromEntries(Object.entries(output).map(([name,raw])=>[name,
   {path:"tools/public_tensor_optimizer_typed_main3908_v1/package/"+name,...id(raw)}])),
  actual_CPython:false,actual_native:false,actual_Torch:false,native_image:null};
}
