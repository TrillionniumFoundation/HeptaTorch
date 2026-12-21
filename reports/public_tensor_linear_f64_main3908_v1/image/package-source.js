"use strict";
function createLinearF64SourcePackage(U,S){
 const need=(v,m)=>{if(!v)throw Error(m);},same=(a,b)=>JSON.stringify(a)===JSON.stringify(b),id=x=>U.identity(x);
 function canonical(v){if(Array.isArray(v))return v.map(canonical);if(v&&typeof v==="object")return Object.fromEntries(Object.keys(v).sort().map(k=>[k,canonical(v[k])]));return v;}
 const json=v=>JSON.stringify(canonical(v),null,2)+"\n";
 function derive(P,originalSources,currentSources,originalOrder,newFunctionOrder,image,storage){
  const names=P.unit_storage_receipts.map(p=>p.name),before={},after={},parsed=[],roster=[],unitPins=[];
  let blocks=0,instructions=0,allCalls=0,externalCalls=0,totalDefinitions=0,supportExports=0;
  for(const name of names){
   const oldRaw=originalSources[name],raw=currentSources[name],old=S.parse(oldRaw),p=S.parse(raw);p.name=name;
   const pin=storage.find(r=>r.name===name);need(pin&&same(id(raw),{bytes:pin.bytes,sha256:pin.sha256}),"entire emitted source pin "+name);
   parsed.push(p);totalDefinitions+=p.rows.filter(r=>!r.external).length;allCalls+=p.calls;externalCalls+=p.external_calls;
   const defs=p.rows.filter(r=>!r.external),imports={};
   for(const r of p.rows.filter(r=>r.external))imports[r.name]=[r.ABI.parameters,r.ABI.results,r.ABI.effects];
   roster.push({name,path:"units/"+name+".hepta",source:id(raw),functions:defs.length,signatures:p.rows.length,blocks:p.blocks,instructions:p.instructions,exports:p.exports,imports,complete_defined_function_order:defs.map(r=>r.name)});
   unitPins.push({name,path:"units/"+name+".hepta",blob_sha:pin.blob_sha,bytes:pin.bytes,sha256:pin.sha256});
   if(name==="rng03"||name==="owners"){need(raw===oldRaw,"whole original support unchanged");supportExports+=p.exports.length;continue;}
   for(const r of old.rows.filter(r=>!r.external)){need(!before[r.name],"unique parent body");before[r.name]=S.body(oldRaw,r);}
   for(const r of defs){need(!after[r.name],"unique current body");after[r.name]=S.body(raw,r);blocks+=r.blocks;instructions+=r.instructions;}
  }
  need(originalOrder.length===3924&&Object.keys(before).length===3924&&originalOrder.every(n=>before[n]),"entire original aggregate order");
  need(newFunctionOrder.length===16&&new Set(newFunctionOrder).size===16&&newFunctionOrder.every(n=>after[n]&&!before[n]),"sixteen explicit new definitions");
  const header="hia-asm.v1 hepta.hia.program.v8 heptatorch_runtime\n",parent=header+originalOrder.map(n=>before[n]).join("");
  need(same(id(parent),P.source),"complete original aggregate reconstructed from full source units");
  const order=[...originalOrder,...newFunctionOrder],aggregate=header+order.map(n=>after[n]).join("");
  need(Object.keys(after).length===3940&&order.length===3940,"complete new aggregate, no missing or extra definition");
  const changed=originalOrder.filter(n=>before[n]!==after[n]);
  const source=id(aggregate),profile="main3908-linear-f64-source-v1";
  const manifest={name:profile,runtime:{blocks,functions:3940,instructions,path:"runtime.hepta",sha256:source.sha256},schema:"heptatorch.complete-runtime-source.v1",units:roster.map(r=>({name:r.name,path:r.path,sha256:r.source.sha256}))};
  const manifestRaw=json(manifest),graph=S.graph(parsed);
  need(allCalls===43937&&externalCalls===32758&&externalCalls<32768&&totalDefinitions===3968&&supportExports===11,"whole original strict call and population limits");
  need(graph.all_calls===allCalls&&graph.external_calls===externalCalls&&same(graph.complete_module_dependencies,image.complete_graph.complete_module_dependencies),"independent complete graph reparse");
  const plan={
   schema:"heptatorch.linear-f64.complete64-source-plan.v1",status:"SOURCE_ONLY_NATIVE_PENDING",
   profile,prefix:P.prefix,source,parent_source:P.source,
   complete_function_count:3940,total_native_defined_functions:totalDefinitions,global_exports:3940+supportExports,
   units_planned:64,total_call_sites:allCalls,predicted_external_call_sites:externalCalls,
   source_call_prediction:{all_calls:allCalls,external_calls:externalCalls,original_strict_threshold:32768,original_global_prediction_accepted:true,actual_ELF_relocation_rows_received:false},
   unchanged_original_builder_limits:P.unchanged_original_builder_limits,unchanged_original_packing_limits:P.unchanged_original_packing_limits,
   fixed_core_unit_order:names.filter(n=>n!=="rng03"&&n!=="owners"),
   complete_grouping:roster.filter(r=>r.name!=="rng03"&&r.name!=="owners").map(r=>r.complete_defined_function_order),
   whole_original_aggregate_definition_order:originalOrder,
   whole_current_aggregate_definition_order:order,
   whole_original_topological_function_order:image.complete_DFS_order,
   module_dependencies:graph.complete_module_dependencies,unit_roster:roster,unit_storage_receipts:unitPins,
   manifest,manifest_raw:manifestRaw,manifest_identity:id(manifestRaw),
   whole_original_support_units_unchanged:true,
   complete_body_inverse:{parent_source:id(parent),complete_old_names:originalOrder,changed_original_functions:changed,unchanged_original_functions:3924-changed.length,new_functions:newFunctionOrder,all_original_export_symbols_and_typed_ABIs_preserved:true},
   complete_changed_units:roster.filter(r=>!same(r.source,P.unit_roster.find(p=>p.name===r.name).source)).map(r=>r.name),
   native_linker_requirement:{qualification:"HOLD",actual_binary_identity:null,actual_full_native_receipt_required:true,strict_external_calls:32768,qualification_probe_all_calls:43945,qualification_probe_external_calls:32765},
   actual_CPython:false,compiler_executed:false,linker_executed:false,native_executed:false,Torch_executed:false
  };
  need(plan.complete_changed_units.length===6,"exact six changed whole units");
  return{schema:"heptatorch.linear-f64.source-package-composition.v1",status:"PASS_COMPLETE_SOURCE_PACKAGE_NATIVE_PENDING",
   complete_aggregate:aggregate,complete_plan:plan,complete_manifest:manifestRaw,
   complete_plan_raw:json(plan),source,complete_old_aggregate_identity:id(parent),complete_current_function_order:order,
   changed_original_functions:changed,new_functions:newFunctionOrder,
   all_original_ABIs_preserved:true,actual_native:false,actual_Torch:false,actual_CPython:false};
 }
 return{derive};
}