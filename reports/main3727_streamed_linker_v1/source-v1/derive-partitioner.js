function deriveMain3727FrozenPartitioner(original,planRaw,builderRaw,identity){
"use strict";
const require=(ok,label)=>{if(!ok)throw Error("main3727 frozen portable derivation: "+label);};
const same=(a,b)=>JSON.stringify(a)===JSON.stringify(b);
require(typeof original==="string"&&original.length===11549,"whole original3439 affinity partitioner");
require(same(identity(builderRaw),{bytes:18770,sha256:"6515caba66bbe7fd7c69573f25a0161603ceb8bb4209c829118e07c85645fead"}),"whole original ordinary builder retained");
require(same(identity(planRaw),{bytes:1913694,sha256:"5b4975cf4d4d2245ac91c040801ee12a51e456c1e979dc16f2a1929f2913198a"}),"whole actual emitted64 plan");
const p=JSON.parse(planRaw);
require(p.complete_function_count===3727&&p.units_planned===64&&p.total_native_defined_functions===3755&&p.source_call_prediction.external_calls===34942,"exact actual source census");
const replacements=[
['"""Partition complete HIA source into reproducible, independently compiled units."""','"""Reproduce the fixed main3727 64-unit source plan; streamed native qualification remains separate."""'],
['len(PLAN_RAW) == 1694410 and build.sha(PLAN_RAW) == "b80e696dcac08e79a47c0f2fd80a687ae5e7c8d6117f0e32fb79b442a57341d7"','len(PLAN_RAW) == 1913694 and build.sha(PLAN_RAW) == "5b4975cf4d4d2245ac91c040801ee12a51e456c1e979dc16f2a1929f2913198a"'],
['"whole frozen complete3439 retained Bool and ordinary57 affinity plan"','"whole frozen current3727 complete64 emitted source plan"'],
['"heptatorch.retained-bool-ordinary57-3439.complete-call-affinity-partition.v1"','"heptatorch.main-ordinary.complete-grouping-emission.v1"'],
['{"bytes":11299471,"sha256":"e4c81b5cb6a2483aa82779ec85f02ef919bd1a6905d672f1f936ec4cd8851894"}','{"bytes":11992049,"sha256":"98d165ad55f57230f8c56617aca23fde128e73682375fbddfc945ba818d36836"}'],
['PLAN["complete_function_count"] == 3439 and PLAN["units_planned"] == 62','PLAN["complete_function_count"] == 3727 and PLAN["units_planned"] == 64'],
['PLAN["total_native_defined_functions"] == 3467','PLAN["total_native_defined_functions"] == 3755'],
['PLAN["dependency_constrained_regrouping"]["complete_groups"]','PLAN["complete_grouping"]["complete_groups"]'],
['isinstance(frozen, list) and len(frozen) == 60','isinstance(frozen, list) and len(frozen) == 62'],
['"complete sixty nonempty frozen groups"','"complete sixty-two nonempty frozen groups"'],
['set(assigned) == set(core) and len(assigned) == 3439','set(assigned) == set(core) and len(assigned) == 3727'],
['HERE.parent / "source/units/rng03.hepta"','HERE / "units/rng03.hepta"'],
['default=HERE / "owners.hepta"','default=HERE / "units/owners.hepta"'],
['len(units) == len(PLAN["unit_roster"]) == 62','len(units) == len(PLAN["unit_roster"]) == 64'],
['    build.require(total_definitions == 3467 and total_calls == 38699\n                  and external_calls == 32127 and external_calls < 32768,\n                  "whole module-qualified source call census within unchanged linker prediction bound")',
'    original_global_prediction_accepted = external_calls < 32768\n    build.require(total_definitions == 3755 and total_calls == 41525\n                  and external_calls == 34942 and not original_global_prediction_accepted\n                  and PLAN["source_call_prediction"]["all_calls"] == total_calls\n                  and PLAN["source_call_prediction"]["external_calls"] == external_calls\n                  and PLAN["source_call_prediction"]["original_strict_threshold"] == 32768\n                  and PLAN["source_call_prediction"]["original_global_prediction_accepted"] is False,\n                  "whole source census; preserve original global prediction refusal")\n    build.require(PLAN["native_linker_requirement"]["qualification"] == "HOLD"\n                  and PLAN["native_linker_requirement"]["actual_binary_identity"] is None\n                  and PLAN["native_linker_requirement"]["actual_full_native_receipt_required"] is True,\n                  "source plan carries no unreceived native identity or native qualification")'],
['              "actual_ELF_relocation_rows_received": False,\n              "inputs":','              "original_global_prediction_accepted": original_global_prediction_accepted,\n              "streamed_linker_native_qualification": "HOLD",\n              "actual_ELF_relocation_rows_received": False,\n              "inputs":']
];
let text=original;const edits=[];
for(const [ordinal,[before,after]]of replacements.entries()){
 const offset=text.indexOf(before);require(offset>=0&&text.indexOf(before,offset+1)<0,"unique whole edit "+ordinal);
 edits.push({ordinal,offset,before,after,input:identity(text)});
 text=text.slice(0,offset)+after+text.slice(offset+before.length);edits.at(-1).output=identity(text);
}
let coordinate=text,global=text;
for(const e of [...edits].reverse()){
 require(coordinate.slice(e.offset,e.offset+e.after.length)===e.after,"exact coordinate inverse input "+e.ordinal);
 coordinate=coordinate.slice(0,e.offset)+e.before+coordinate.slice(e.offset+e.after.length);
 const at=global.indexOf(e.after);require(at>=0&&global.indexOf(e.after,at+1)<0,"unique whole inverse "+e.ordinal);
 global=global.slice(0,at)+e.before+global.slice(at+e.after.length);
 require(same(identity(coordinate),e.input)&&same(identity(global),e.input),"whole inverse output "+e.ordinal);
}
require(coordinate===original&&global===original,"both inverses restore complete original");
const exactOriginalFunctions=["read_file","parse_source","check_sources","signature","relative","run"];
return{partitioner:text,builder:builderRaw,derivation:{
 schema:"heptatorch.main3727.frozen64-portable-partitioner-full-derivation.v1",
 complete_original:original,complete_current:text,original:identity(original),current:identity(text),
 complete_edits:edits,coordinate_inverse_equal:true,global_inverse_equal:true,
 builder:identity(builderRaw),whole_builder_unchanged:true,
 unchanged_original_builder_functions:exactOriginalFunctions,
 old_global_prediction_refusal_preserved:true,new_namespace_only:true,
 original_compiler_linker_stack_object_limits_unchanged:true,
 Python_executed:false,native_executed:false,Torch_executed:false,qualification:"HOLD"
}};
}
