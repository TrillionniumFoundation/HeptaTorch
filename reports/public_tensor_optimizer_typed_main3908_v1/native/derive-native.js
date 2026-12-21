"use strict";
function deriveTypedOptimizerNative(I,U,G){
 function need(ok,m){if(!ok)throw Error(m);}
 const identity=r=>({blob_sha:G(r,U),...U.identity(r)});
 const encode=o=>JSON.stringify(o,null,2)+"\n";
 const output={},edits=[],oldCommon=I.parent_contract.local_inputs["common.py"].sha256;
 const nativeRoot="tools/current_runtime/main3908_optimizer_typed_native_v1";
 function change(name,raw,before,after,label){
  if(before===after)return raw;
  const count=raw.split(before).length-1;
  if(!count)return raw;
  edits.push({name,label,before,after,count});
  return raw.split(before).join(after);
 }
 function derive(name,raw){
  const rules=[
   ["heptatorch.optimizer3924.actual-python-source.v1",
    "heptatorch.optimizer3924.typed-state-actual-python-source.v1","new SOURCE report schema"],
   ["heptatorch.main3908.optimizer-state-native.v1",
    "heptatorch.main3908.optimizer-typed-state-native.v1","native contract schema"],
   ["main3908-optimizer-state-v1","main3908-optimizer-typed-state-v1","same new image profile"],
   ["main3908_optimizer_native_v1","main3908_optimizer_typed_native_v1","isolated native path"],
   ["heptatorch.optimizer3924.","heptatorch.optimizer3924.typed-state.","separate actual receipts"],
   ["OPTIMIZER3924","OPTIMIZER_TYPED3924","separate native result names"]
  ];
  for(const [a,b,label]of rules)raw=change(name,raw,a,b,label);
  // The source checker is the already frozen exact typed checker, not a renamed schema.
  raw=change(name,raw,"heptatorch.optimizer3924.typed-state.typed-state-actual-python-source.v1",
   "heptatorch.optimizer3924.typed-state-actual-python-source.v1","exact source schema");
  for(const [a,b]of [["43728","43729"],["32638","32639"],["43736","43737"],["32645","32646"]]){
   const matches=[...raw.matchAll(new RegExp("\\b"+a+"\\b","g"))];
   if(matches.length){
    // Each coordinate is complete; preserve numeric lexemes in unrelated hashes.
    let after=raw;for(const m of [...matches].reverse())after=after.slice(0,m.index)+b+after.slice(m.index+a.length);
    edits.push({name,label:"full graph census "+a+" -> "+b,before:raw,after,count:1,whole_stage:true});
    raw=after;
   }
  }
  if(name!=="common.py")raw=change(name,raw,oldCommon,U.identity(output["common.py"]).sha256,
   "whole common source pin");
  return raw;
 }
 need(Object.keys(I.local_sources).length===14,"fourteen complete original native files");
 for(const [name,raw]of Object.entries(I.local_sources)){
  need(JSON.stringify(identity(raw))===JSON.stringify(I.parent_contract.local_inputs[name]),
   "complete original local source "+name);
 }
 output["common.py"]=derive("common.py",I.local_sources["common.py"]);
 for(const [name,raw]of Object.entries(I.local_sources)){
  if(name==="common.py")continue;
  // These are generic original parsers, fixed corpus and probe; never rewrite their content.
  output[name]=["portable.py","elf.py","cases.json","probe.hepta","public.py"].includes(name)
    ?raw:derive(name,raw);
 }
 const contract=JSON.parse(I.parent_contract_raw);
 contract.schema="heptatorch.main3908.optimizer-typed-state-native.v1";
 contract.profile="main3908-optimizer-typed-state-v1";
 contract.status="SOURCE_TEMPLATE_OWN_TYPED3924_IMAGE_REQUIRED";
 contract.source_contract=I.source_contract;
 contract.source_checker=I.source_checker;
 contract.candidate_source=I.source_descriptor.source;
 contract.candidate_manifest=I.source_descriptor.manifest;
 contract.source_population={...contract.source_population,
   previous_optimizer_core_functions:3924,whole_unchanged_units:63,changed_units:1,
   all_calls:43729,external_calls:32639,
   qualification_only_all_calls:43737,qualification_only_external_calls:32646};
 contract.source_publication=null;
 contract.typed_SOURCE_binding={source_ready:I.source_ready_pin,
   parent_source_publication:"16dcd48c6f5a58fcfd2dc81f234ea73c3157be76",
   complete_source_contract:I.source_contract,publication:null,
   actual_SOURCE_received:false,actual_native_received:false};
 contract.local_inputs=Object.fromEntries(Object.entries(output).map(([n,r])=>[n,identity(r)]));
 for(const row of Object.values(contract.reference_inputs))
  row.path=row.path.replace("main3908_optimizer_native_v1","main3908_optimizer_typed_native_v1");
 contract.semantics.lowlevel_gate="fresh typed3924 image, retained complete original60200/Owner gates";
 contract.semantics.optimizer_public="same-image original15 F32 plus typed AdamW/state actual roundtrips required";
 contract.typed_state={parameter_dtypes:{SGD:[0],AdamW:[0,4]},
  widths:{"0":4,"4":8},moment_policy:"same dtype/shape as destination parameter",
  scalar_step_policy:"independent original native default0/4; tensor step retains dtype",
  tensor_state_cast:"original native60018; no Python tensor arithmetic",
  original_Adam27_bodies_unchanged:true,original60202_other_guards_unchanged:true};
 contract.required_future_native_evidence=contract.required_future_native_evidence.map(x=>
   x.replaceAll("ELF32638","ELF32639").replaceAll("source32645","source32646")
     .replace("source qualification","typed source qualification"));
 output["contract.json"]=encode(contract);
 for(const [name,raw]of Object.entries(I.local_sources)){
  let reverse=output[name];
  for(const e of edits.filter(e=>e.name===name).reverse()){
   need(reverse.split(e.after).length-1===e.count,"exact reverse multiplicity "+name+"/"+e.label);
   reverse=reverse.split(e.after).join(e.before);
  }
  need(reverse===raw,"complete original fourteen-file inverse "+name);
 }
 need(contract.native_execution_enabled===false&&contract.actual_source_qualification===null
  &&contract.actual_native_image===null,"no inherited image activation");
 need(contract.regression_population.state_copy_cases===50
  &&contract.regression_population.native_cases_per_cold_image===55
  &&contract.regression_population.complete_cross_execution_comparisons===82
  &&contract.regression_population.owned_entry_processes===17,"all original low-level populations");
 need(contract.strict_external_call_limit===32768
  &&contract.original_source_object_stack_limits.stack_path_bytes===8384512
  &&contract.original_source_object_stack_limits.stack_reserve_bytes===4096,
  "all original compilation and stack caps");
 const production=Object.entries(output).map(([name,raw])=>({path:nativeRoot+"/"+name,...identity(raw)}));
 return{schema:"heptatorch.typed-optimizer-native-source-derivation.v1",
  status:"PASS_SOURCE_DERIVATION_ONLY",output,production,
  complete_before:I.local_sources,complete_edits:edits,
  complete_contract_before:I.parent_contract_raw,complete_contract_after:output["contract.json"],
  parent_contract_identity:identity(I.parent_contract_raw),
  old_regression_population_preserved:contract.regression_population,
  actual_CPython:false,actual_compiler:false,actual_native:false,actual_Torch:false,
  native_image:null,old_image_qualification_transferred:false};
}
