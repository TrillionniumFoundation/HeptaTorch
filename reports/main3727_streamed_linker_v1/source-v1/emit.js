async function emitFrozenMain3727Modules(input,identity,onUnit){
"use strict";
const canonical=x=>Array.isArray(x)?x.map(canonical):x&&typeof x==="object"?Object.fromEntries(Object.keys(x).sort().map(k=>[k,canonical(x[k])])):x;
const same=(a,b)=>JSON.stringify(canonical(a))===JSON.stringify(canonical(b));
const require=(ok,label)=>{if(!ok)throw Error("main3727 complete frozen emission: "+label);};
const expected={
 planner:{bytes:32198,sha256:"0b926f7033a70e0d0cc9adde32099914f8f75c16a0ee9bcdcf0bcc478fb72bac"},
 parser:{bytes:31169,sha256:"8dcfe6a65b38c264a4eeb652400b9114bdc2586ea053f3a27c26466c2644ae05"},
 facts:{bytes:1915162,sha256:"71f2b0d7013966453ad1d6338e49b732f210a353d2305f0a37f5b693604b3b81"},
 grouping:{bytes:283731,sha256:"ad95267d9945ad7f21c88be2cc2825e9e0523e65965578a9b5a6082c06cc2fc8"},
 source:{bytes:11992049,sha256:"98d165ad55f57230f8c56617aca23fde128e73682375fbddfc945ba818d36836"},
 rng03:{bytes:23515,sha256:"7c32981c916bc277e16221cce1c3dd2381ce0018642e21b20836d861cf585865"},
 owners:{bytes:19708,sha256:"eaa78a22dd04e10a534c02257a8f196e3bc6f721b86e6cd41fbea1f09f0bee1e"}
};
for(const [key,pin]of Object.entries(expected))require(typeof input[key]==="string"&&same(identity(input[key]),pin),"whole exact input "+key);
require(typeof onUnit==="function","complete whole-unit sink required");
const planned=JSON.parse(input.grouping),facts=JSON.parse(input.facts);
const planner=new Function("return ("+input.planner+");")()(identity);
const scoped=new Function(input.parser+"\nreturn createScopedSupportReview;")()(identity);
const unitCalls=[];
const emission=await planner.emit(input.source,{rng03:input.rng03,owners:input.owners},facts,planned,scoped,async(name,raw,row)=>{
 const names=new Set(row.complete_defined_function_order),matches=[...raw.matchAll(/\{"function"\s*:\s*"([A-Za-z_][A-Za-z_0-9]*)"\}/g)];
 require(matches.length===raw.split(" = call(").length-1,"all complete call occurrences "+name);
 const calls=matches.length,external=matches.filter(m=>!names.has(m[1])).length;
 const local=calls-external;
 unitCalls.push({name,source:row.source,call_sites:calls,module_local_call_sites:local,external_call_sites:external});
 const receipt=await onUnit(name,raw,row);
 require(receipt&&typeof receipt.blob==="string"&&/^[0-9a-f]{40}$/.test(receipt.blob)&&receipt.whole_readback===true&&same({bytes:receipt.bytes,sha256:receipt.sha256},row.source),"whole persisted/readback unit "+name);
 return receipt;
});
require(emission.unit_roster.length===64&&emission.total_native_defined_functions===3755&&emission.global_exports===3738,"actual complete module and definition/export population");
require(emission.total_call_sites===41525&&emission.predicted_external_call_sites===34942,"actual full emitted call census");
require(unitCalls.reduce((n,r)=>n+r.call_sites,0)===41525&&unitCalls.reduce((n,r)=>n+r.external_call_sites,0)===34942,"independent per-unit full call census");
require(emission.all_core_bodies_matched&&emission.all_original_core_function_ABIs_preserved&&emission.whole_original_support_units_unchanged,"complete aggregate bodies/ABIs and both original supports");
require(planned.source_call_prediction.original_global_prediction_accepted===false&&planned.source_call_prediction.original_strict_threshold===32768,"preserve old global prediction refusal");
const production_plan={
 ...emission,
 complete_function_count:3727,units_planned:64,prefix:planned.prefix,profile:planned.profile,
 complete_grouping:planned,
 manifest_identity:identity(emission.manifest_raw),
 unchanged_original_builder_limits:planner.HARD,
 unchanged_original_packing_limits:planner.PACK,
 source_call_prediction:{all_calls:41525,external_calls:34942,per_unit:unitCalls,
  original_strict_threshold:32768,original_global_prediction_accepted:false,
  actual_ELF_relocation_rows_received:false},
 native_linker_requirement:{
  contract_schema:"heptatorch.linker-image16.object-stream-native-contract.v1",
  contract:{blob:"e75ca142414977e73ce2e3dbfbf6a8c1370563f8",bytes:43491,sha256:"68b9a9b79109b0d1ba25147ff9e704cdecff7b42e9bf27b286d3d4b4934590ec"},
  candidate_source:{bytes:310378,sha256:"d3f1fb0d584b07e3a4406082268e04597a4a83aa914743c57858ef282896924b"},
  source_publication:"e23830d671b219505f39a862f71fafe02044a6ea",
  native_gate_publication:"45caa9fa0efead05028cb1b1480abf4888e3f765",
  native_gate_run:50450120809,
  qualification:"HOLD",actual_binary_identity:null,
  actual_full_native_receipt_required:true,
  old_global_linker_profile_unchanged:true,
  source_call_prediction_is_not_actual_ELF:true
 },
 actual_Python_partition_executed:false,
 original_Python_builder_check_sources_executed:false,
 native_application_executed:false,Torch_executed:false,qualification:"HOLD"
};
return{production_plan,report:{
 schema:"heptatorch.main3727.frozen64-complete-emission-receipt.v1",
 status:"PASS_ACTUAL_HOSTED_SOURCE_EMISSION_AND_STRICT_REPARSE_ONLY",
 complete_inputs:expected,
 original_planner_used_unchanged:true,original_scoped_parser_used_unchanged:true,
 complete_grouping:identity(input.grouping),
 complete_plan:identity(JSON.stringify(production_plan,null,2)+"\n"),
 source:expected.source,core_functions:3727,core_units:62,support_units:2,total_units:64,
 actual_defined_functions:3755,actual_unique_global_exports:3738,
 complete_import_declarations_checked:emission.complete_import_declarations_checked,
 all_original_core_body_bytes_and_ABIs_preserved:true,
 original_support_whole_bytes_preserved:true,
 complete_call_sites:41525,predicted_external_source_call_sites:34942,
 complete_unit_calls:unitCalls,
 original_source_limits:planner.HARD,original_packing_limits:planner.PACK,
 original_global_prediction_accepted:false,
 original_Python_builder_check_sources_executed:false,
 actual_ELF_relocation_rows_received:false,
 compiler_executed:false,linker_executed:false,native_executed:false,Torch_executed:false,
 actual_object_size_check_required:true,actual_stack_budget_check_required:true,
 actual_streamed_linker_qualification_required:true,qualification:"HOLD"
}};
}
