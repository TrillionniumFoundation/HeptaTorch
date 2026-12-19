function runExactMain3777BalancedFirstFit(input,identity) {
"use strict";
const canon=x=>Array.isArray(x)?x.map(canon):x&&typeof x==="object"?Object.fromEntries(Object.keys(x).sort().map(k=>[k,canon(x[k])])):x;
const same=(a,b)=>JSON.stringify(canon(a))===JSON.stringify(canon(b));
const need=(v,m)=>{if(!v)throw Error("main3777 actual first-fit: "+m);};
const pins={
 plannerRaw:{bytes:32198,sha256:"0b926f7033a70e0d0cc9adde32099914f8f75c16a0ee9bcdcf0bcc478fb72bac"},
 factsRaw:{bytes:1943014,sha256:"9570329c53bd8da918fad96c6c49a3cfe6d6927fdae13f5dd191717d35c920c3"},
 configRaw:{bytes:1346,sha256:"4767417b733d9d5e03d4b3487f6e11b25cf4c8c8a81ac38afc23c5670ddf512e"}
};
for(const [n,p]of Object.entries(pins))need(typeof input[n]==="string"&&same(identity(input[n]),p),"complete fixed input "+n);
const facts=JSON.parse(input.factsRaw),config=JSON.parse(input.configRaw);
const planner=new Function("return ("+input.plannerRaw+");")()(identity);
const e=planner.prepare(facts,config);
const left=new Map(),ready=new Set(),assigned=new Map(),readyGroups=[],selection=[],groupTargets=[];
for(const [n,r]of e.core){const count=[...r.targets.keys()].filter(x=>e.core.has(x)).length;left.set(n,count);if(count===0)ready.add(n);}
let remainingF=facts.core.length,remainingI=facts.aggregate.instructions,remainingB=facts.aggregate.blocks;
function less(a,b){if(!b)return true;for(let i=0;i<a.length;i++)if(a[i]!==b[i])return a[i]<b[i];return false;}
while(assigned.size<e.core.size){
 const index=readyGroups.length,group=[],local=new Set();readyGroups.push(group);
 const target={functions:remainingF,instructions:remainingI,blocks:remainingB};groupTargets.push(target);
 let usage=e.metric(group,index);
 for(;;){
  let winner=null,score=null,metric=null;const rejected=new Set();
  for(;;){
   winner=null;score=null;
   for(const name of ready){
    if(rejected.has(name))continue;const r=e.core.get(name);
    if(group.length+1>planner.PACK.functions||usage.instructions+r.instructions>planner.PACK.instructions||usage.blocks+r.blocks>planner.PACK.blocks)continue;
    const di=(usage.instructions+r.instructions)*target.functions-(group.length+1)*target.instructions;
    const db=(usage.blocks+r.blocks)*target.functions-(group.length+1)*target.blocks;
    const imbalance=Math.abs(di)*target.blocks+Math.abs(db)*target.instructions;
    need(Number.isSafeInteger(imbalance),"exact integer remaining-cost objective");
    let internal=0,incoming=0;for(const [callee,w]of r.targets)if(local.has(callee))internal+=w;
    for(const w of e.incoming.get(name).values())incoming+=w;
    const candidate=[imbalance,-internal,-incoming,e.position.get(name)];
    if(less(candidate,score)){winner=name;score=candidate;}
   }
   if(winner===null)break;
   metric=e.metric([...group,winner],index);
   if(metric.valid)break;rejected.add(winner);
  }
  if(winner===null)break;const row=e.core.get(winner);
  need([...row.targets.keys()].filter(n=>e.core.has(n)).every(n=>assigned.has(n)&&assigned.get(n)<=index),"all selected actual callees ready");
  ready.delete(winner);assigned.set(winner,index);local.add(winner);group.push(winner);usage=metric;
  remainingF--;remainingI-=row.instructions;remainingB-=row.blocks;
  need(remainingF>=0&&remainingI>=0&&remainingB>=0,"nonnegative remaining whole costs");
  for(const caller of e.incoming.get(winner).keys()){
   const n=left.get(caller)-1;need(n>=0,"one decrement per unique actual edge");left.set(caller,n);if(n===0)ready.add(caller);
  }
  selection.push({name:winner,group:index,score,ready_after_selection:ready.size});
 }
 need(group.length>0,"ready whole function fits empty original-budget group");
}
need(remainingF===0&&remainingI===0&&remainingB===0&&ready.size===0&&assigned.size===3777,"every whole function and cost consumed once");
const order=selection.map(x=>x.name),positions=new Map(order.map((n,i)=>[n,i]));
need(positions.size===3777,"whole ready selection bijection");
for(const [name,row]of e.core)for(const target of row.targets.keys())if(e.core.has(target))need(positions.get(target)<positions.get(name),"complete actual topological selection");
const initial=planner.firstFit({...e,ordered:order}),summary=e.summary(initial.groups,false);
need(same(initial.selection_order,order),"unchanged original first-fit consumes exact balanced ready order");
need(initial.algorithm==="original-dependency-first-fit"&&summary.assigned.size===3777,"complete actual first-fit function bijection");
need(summary.total_call_sites===42250,"complete actual support+core call occurrences");
const lower={functions:Math.ceil(facts.core.length/planner.PACK.functions),
 instructions:Math.ceil(facts.aggregate.instructions/planner.PACK.instructions),
 blocks:Math.ceil(facts.aggregate.blocks/planner.PACK.blocks)};
return {schema:"heptatorch.main3777.actual-balanced-ready-first-fit.v1",
 status:summary.legal?"SOURCE_GROUPING_LEGAL_NATIVE_NOT_RUN":"BALANCED_READY_FIRST_FIT_NOT_LEGAL_UNDER_FIXED_BOUNDS",
 complete_inputs:pins,source:config.source,Owner:config.support.owners,RNG:config.support.rng03,
 source_publication:"382b418c128f624f62e83543ebcf56ab334060cb",
 complete_config:config,complete_facts_identity:identity(JSON.stringify(canon(facts),null,2)+"\n"),
 core_functions:3777,core_group_count:initial.groups.length,units_planned:summary.objects,
 algorithm:"original-first-fit-over-deterministic-balanced-ready-order",original_algorithm:initial.algorithm,
 complete_ready_groups:readyGroups,complete_ready_selection:selection,complete_group_target_costs:groupTargets,
 exact_ready_objective:"abs((I+i)*RF-(F+1)*RI)*RB + abs((B+b)*RF-(F+1)*RB)*RI; RF/RI/RB fixed at group entry; ties use local/incoming call weights and original position",
 complete_groups:initial.groups,complete_selection_order:initial.selection_order,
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
return runExactMain3777BalancedFirstFit;