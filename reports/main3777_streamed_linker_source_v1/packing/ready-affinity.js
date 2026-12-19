function runExactMain3777ReadyAffinity(input,identity) {
"use strict";
const canon=x=>Array.isArray(x)?x.map(canon):x&&typeof x==="object"?Object.fromEntries(Object.keys(x).sort().map(k=>[k,canon(x[k])])):x;
const same=(a,b)=>JSON.stringify(canon(a))===JSON.stringify(canon(b));
const need=(v,m)=>{if(!v)throw Error("main3777 actual ready-affinity: "+m);};
const pins={
 plannerRaw:{bytes:32198,sha256:"0b926f7033a70e0d0cc9adde32099914f8f75c16a0ee9bcdcf0bcc478fb72bac"},
 factsRaw:{bytes:1943014,sha256:"9570329c53bd8da918fad96c6c49a3cfe6d6927fdae13f5dd191717d35c920c3"},
 configRaw:{bytes:1346,sha256:"4767417b733d9d5e03d4b3487f6e11b25cf4c8c8a81ac38afc23c5670ddf512e"}
};
for(const [n,p]of Object.entries(pins))need(typeof input[n]==="string"&&same(identity(input[n]),p),"complete fixed input "+n);
const facts=JSON.parse(input.factsRaw),config=JSON.parse(input.configRaw);
const planner=new Function("return ("+input.plannerRaw+");")()(identity);
const e=planner.prepare(facts,config),initial=planner.readyCalleeAffinity(e),summary=e.summary(initial.groups,false);
need(initial.algorithm==="deterministic-ready-callee-weighted-affinity"&&summary.assigned.size===3777,"complete actual ready-affinity function bijection");
need(summary.total_call_sites===42250,"complete actual support+core call occurrences");
const lower={functions:Math.ceil(facts.core.length/planner.PACK.functions),
 instructions:Math.ceil(facts.aggregate.instructions/planner.PACK.instructions),
 blocks:Math.ceil(facts.aggregate.blocks/planner.PACK.blocks)};
return {schema:"heptatorch.main3777.actual-original-ready-affinity.v1",
 status:summary.legal?"SOURCE_GROUPING_LEGAL_NATIVE_NOT_RUN":"ORIGINAL_READY_AFFINITY_NOT_LEGAL_UNDER_FIXED_BOUNDS",
 complete_inputs:pins,source:config.source,Owner:config.support.owners,RNG:config.support.rng03,
 source_publication:"382b418c128f624f62e83543ebcf56ab334060cb",
 complete_config:config,complete_facts_identity:identity(JSON.stringify(canon(facts),null,2)+"\n"),
 core_functions:3777,core_group_count:initial.groups.length,units_planned:summary.objects,
 algorithm:initial.algorithm,complete_groups:initial.groups,complete_selection_order:initial.selection_order,
 whole_original_topological_function_order:e.ordered,
 complete_summary:{objects:summary.objects,legal:summary.legal,violations:summary.violations,
  predicted_external_call_sites:summary.predicted_external_call_sites,total_call_sites:summary.total_call_sites,
  complete_metrics:summary.metrics,assignment:Object.fromEntries(summary.assigned)},
 original_packing_limits:planner.PACK,original_hard_limits:planner.HARD,
 lower_bounds:lower,provable_minimum_objects:Math.max(...Object.values(lower))+2,
 mathematical_infeasibility_claimed:Math.max(...Object.values(lower))+2>64,
 source_call_prediction:{original_strict_threshold:32768,
  external_calls:summary.predicted_external_call_sites,
  original_global_prediction_accepted:summary.predicted_external_call_sites<32768,
  actual_ELF_relocation_rows_received:false},
 old_grouping_reused:false,whole_functions_not_cloned:true,
 actual_units_emitted_and_reparsed:false,original_Python_builder_check_sources_executed:false,
 compiler_executed:false,linker_executed:false,HIA_VM_executed:false,native_executed:false,Torch_executed:false,
 qualification:"HOLD"};
}
return runExactMain3777ReadyAffinity;