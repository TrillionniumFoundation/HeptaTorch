function prepareFrozenMain3727Source(input,identity){
"use strict";
const canonical=x=>Array.isArray(x)?x.map(canonical):x&&typeof x==="object"?Object.fromEntries(Object.keys(x).sort().map(k=>[k,canonical(x[k])])):x;
const rawJSON=x=>JSON.stringify(canonical(x),null,2)+"\n";
const same=(a,b)=>JSON.stringify(canonical(a))===JSON.stringify(canonical(b));
const checks=[];
function need(ok,label){if(!ok)throw Error("main3727 frozen64 preparation: "+label);checks.push(label);}
const expected={
 factsRaw:{bytes:1915162,sha256:"71f2b0d7013966453ad1d6338e49b732f210a353d2305f0a37f5b693604b3b81"},
 configRaw:{bytes:1371,sha256:"7467fef0cc8bdd1be9208641427c07c3c0d2d32a27cfbed9530cfb51d8512579"},
 plannerRaw:{bytes:32198,sha256:"0b926f7033a70e0d0cc9adde32099914f8f75c16a0ee9bcdcf0bcc478fb72bac"},
 optimizedRaw:{bytes:5646831,sha256:"7abe8ab09f7ffc48685d3105fca6e2bfcd95eef9a281187cb5bae4b0d496ce22"},
 sourceIndexRaw:{bytes:2942,sha256:"936183b5a818cb813a52af013d95ce5512dc579d9ef3d261cbacefe28646ffe8"},
 scopedParserRaw:{bytes:31169,sha256:"8dcfe6a65b38c264a4eeb652400b9114bdc2586ea053f3a27c26466c2644ae05"},
 ordinaryBuilderRaw:{bytes:18770,sha256:"6515caba66bbe7fd7c69573f25a0161603ceb8bb4209c829118e07c85645fead"},
 rng03:{bytes:23515,sha256:"7c32981c916bc277e16221cce1c3dd2381ce0018642e21b20836d861cf585865"},
 owners:{bytes:19708,sha256:"eaa78a22dd04e10a534c02257a8f196e3bc6f721b86e6cd41fbea1f09f0bee1e"}
};
for(const [name,pin]of Object.entries(expected))need(typeof input[name]==="string"&&same(identity(input[name]),pin),"whole fixed input "+name);
const facts=JSON.parse(input.factsRaw),config=JSON.parse(input.configRaw),old=JSON.parse(input.optimizedRaw),sourceIndex=JSON.parse(input.sourceIndexRaw);
const planner=new Function("return ("+input.plannerRaw+");")()(identity),e=planner.prepare(facts,config);
need(config.core_functions===3727&&same(config.source,{bytes:11992049,sha256:"98d165ad55f57230f8c56617aca23fde128e73682375fbddfc945ba818d36836"}),"fixed complete3727 population/source");
need(same(sourceIndex.whole||sourceIndex.source,config.source),"source index binds exact same aggregate");
need(same(config.support,{rng03:expected.rng03,owners:expected.owners}),"original independent support pins");
need(same(config.hard_limits,planner.HARD)&&same(config.packing_limits,planner.PACK)&&config.source_call_prediction_cap===32768,"unchanged original hard/packing/prediction limits");
need(old.schema==="heptatorch.normal3727.original-bounded-whole-function-optimization.v1"&&same(old.source,config.source),"original complete bounded optimization record");
need(same(old.complete_input_identities.facts,expected.factsRaw)&&same(old.complete_input_identities.config,expected.configRaw)&&same(old.complete_input_identities.planner,expected.plannerRaw),"original optimizer input identities");
need(old.clones_used===false&&old.Python_executed===false&&old.actual_units_emitted===false&&old.native_executed===false&&old.qualification==="HOLD","historical source-only status preserved");
need(old.result.ledger.length===12&&old.result.groups.length===62,"exact twelve changes and sixty-two core groups");
const clean=s=>({...s,assigned:[...s.assigned]});
const groupPin=g=>identity(rawJSON(g));
let groups=old.initial_grouping.groups.map(g=>g.slice());
const freshInitial=e.summary(groups),freshFinal=e.summary(old.result.groups);
need(same({...clean(freshInitial),metrics:freshFinal.metrics},old.result.initial_summary),"entire original initial record with original shared metrics array");
need(same(old.result.initial_summary.metrics,old.result.summary.metrics)&&input.plannerRaw.includes("let cut=start.predicted_external_call_sites,metrics=start.metrics;")&&input.plannerRaw.includes("groups[a]=an;groups[b]=bn;metrics[a]=am;metrics[b]=bm;"),"historical shared metrics array source bound and preserved");
const forward=[];
for(const [i,step]of old.result.ledger.entries()){
 need(step.ordinal===i&&["move","swap"].includes(step.kind),"ledger ordinal/kind "+i);
 const a=step.source_group,b=step.destination_group;
 need(Number.isInteger(a)&&Number.isInteger(b)&&a>=0&&b>=0&&a<groups.length&&b<groups.length&&a!==b,"distinct existing group coordinates "+i);
 need(same(groupPin(groups[a]),step.before_a)&&same(groupPin(groups[b]),step.before_b),"two entire before groups "+i);
 need(same(step.body_pins,step.names.map(name=>({name,...e.core.get(name).body}))),"all moved entire body pins "+i);
 need(same(step.before_positions,step.names.map(name=>{const group=groups.findIndex(g=>g.includes(name));return{name,group,position:groups[group].indexOf(name)};})),"exact before coordinates "+i);
 const before=e.summary(groups);
 need(before.predicted_external_call_sites===step.predicted_external_before,"fresh complete before cut "+i);
 if(step.kind==="move"){
  need(step.names.length===1&&groups[a].includes(step.names[0])&&!groups[b].includes(step.names[0]),"one whole moved function "+i);
  const n=step.names[0];groups[a]=groups[a].filter(x=>x!==n);groups[b]=e.sort([...groups[b],n]);
 }else{
  need(step.names.length===2&&groups[a].includes(step.names[0])&&groups[b].includes(step.names[1]),"two whole swapped functions "+i);
  const [x,y]=step.names;groups[a]=e.sort(groups[a].map(n=>n===x?y:n));groups[b]=e.sort(groups[b].map(n=>n===y?x:n));
 }
 need(same(groupPin(groups[a]),step.after_a)&&same(groupPin(groups[b]),step.after_b),"two entire after groups "+i);
 need(same(step.after_positions,step.names.map(name=>{const group=groups.findIndex(g=>g.includes(name));return{name,group,position:groups[group].indexOf(name)};})),"exact after coordinates "+i);
 const after=e.summary(groups);
 need(after.predicted_external_call_sites===step.predicted_external_after&&before.predicted_external_call_sites-after.predicted_external_call_sites===step.gain&&step.gain>0,"fresh positive weighted improvement "+i);
 forward.push({ordinal:i,kind:step.kind,entire_before_groups:[step.before_a,step.before_b],entire_after_groups:[step.after_a,step.after_b],before:before.predicted_external_call_sites,after:after.predicted_external_call_sites,all_original_mapping_limits_pass:true});
}
need(same(groups,old.result.groups),"all twelve exact forwards reproduce complete frozen groups");
const final=e.summary(groups);
need(same(clean(final),old.result.summary),"complete final assignment/metrics/violations/census equal original record");
need(final.legal&&final.violations.length===0&&final.objects===64&&final.total_call_sites===41525&&final.predicted_external_call_sites===34942,"exact original64-object legal source mapping and all41525 calls");
let restored=groups.map(g=>g.slice());const inverse=[];
for(let i=old.result.ledger.length-1;i>=0;i--){
 const step=old.result.ledger[i],a=step.source_group,b=step.destination_group;
 need(same(groupPin(restored[a]),step.after_a)&&same(groupPin(restored[b]),step.after_b),"inverse entire inputs "+i);
 if(step.kind==="move"){const n=step.names[0];restored[b]=restored[b].filter(x=>x!==n);restored[a]=e.sort([...restored[a],n]);}
 else{const[x,y]=step.names;restored[a]=e.sort(restored[a].map(n=>n===y?x:n));restored[b]=e.sort(restored[b].map(n=>n===x?y:n));}
 need(same(groupPin(restored[a]),step.before_a)&&same(groupPin(restored[b]),step.before_b),"inverse entire outputs "+i);
 inverse.push({ordinal:i,entire_restored_groups:[step.before_a,step.before_b]});
}
need(same(restored,old.initial_grouping.groups),"full twelve-change inverse restores original initial mapping");
need(final.predicted_external_call_sites>=config.source_call_prediction_cap&&old.call_prediction_accepted===false,"original global prediction failure remains unchanged");
const planned={
 schema:"heptatorch.main3727.frozen64-streamed-linker-source-plan.v1",
 status:"SOURCE_MAPPING_VALID_OLD_GLOBAL_PREDICTION_REFUSED",
 source:config.source,core_functions:3727,prefix:config.prefix,profile:config.profile,
 complete_config:config,complete_facts_identity:identity(rawJSON(facts)),
 complete_groups:groups,complete_improvement_ledger:old.result.ledger,
 whole_mapping_inverse_equal:true,
 whole_original_topological_function_order:e.ordered,
 unchanged_original_builder_limits:planner.HARD,unchanged_original_packing_limits:planner.PACK,
 independent_support_pins:config.support,
 complete_input_identities:expected,
 original_optimization_whole:expected.optimizedRaw,
 historical_initial_metrics_alias:{original_planner_shared_metrics_array:true,original_record_unchanged:true,fresh_initial_metrics_recomputed:true,complete_fresh_initial_summary:identity(rawJSON(clean(freshInitial)))},
 original_optimization_publication:"8b4827b5f0799dc8d4d0a6639d2958d242803f94",
 original_facts_publication:"9135c4f84cb4b1cc4dba31a4223a0b06eac41556",
 original_source_publication:"2a8d400f76156e0bb9035dd3ad5f6bef1388740f",
 source_call_prediction:{all_calls:final.total_call_sites,external_calls:final.predicted_external_call_sites,
  original_strict_threshold:32768,original_global_prediction_accepted:false,
  actual_ELF_relocation_rows_received:false,new_streamed_linker_qualification:"HOLD"},
 support_count:2,core_group_count:62,units_planned:64,
 all_original_body_pins_and_ABIs_preserved:true,local_clones_used:false,
 actual_units_emitted_and_reparsed:false,
 compiler_executed:false,linker_executed:false,native_executed:false,Torch_executed:false,
 qualification:"HOLD"
};
return{planned,report:{
 schema:"heptatorch.main3727.frozen64-source-preparation-review.v1",
 status:"PASS_EXACT_FROZEN_MAPPING_AND_INVERSES_SOURCE_ONLY",
 whole_inputs:expected,historical_initial_metrics_alias_preserved:planned.historical_initial_metrics_alias,checks:checks.length,complete_checks:checks,forward,inverse,
 planned:identity(rawJSON(planned)),
 all_original_mapping_limits_pass:true,actual_units_emitted_and_reparsed:false,
 original_global_prediction_accepted:false,streamed_linker_qualification:"HOLD",
 no_optimizer_search_executed:true,no_local_clones:true,
 original_Python_check_sources_executed:false,compiler_executed:false,
 linker_executed:false,native_executed:false,Torch_executed:false,qualification:"HOLD"
}};
}
