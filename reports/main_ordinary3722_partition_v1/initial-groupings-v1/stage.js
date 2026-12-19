function runMain3722PlanningStage(stage,program,facts,config,identity,initial) {
"use strict";
const api=new Function("return ("+program+");")()(identity);
const e=api.prepare(facts,config);
const clean=s=>({objects:s.objects,legal:s.legal,violations:s.violations,predicted_external_call_sites:s.predicted_external_call_sites,total_call_sites:s.total_call_sites,metrics:s.metrics,assignment:Object.fromEntries(s.assigned)});
let result;
if(stage==="original-dependency-first-fit"||stage==="deterministic-ready-callee-weighted-affinity"){
 const r=stage==="original-dependency-first-fit"?api.firstFit(e):api.readyCalleeAffinity(e);
 result={algorithm:r.algorithm,groups:r.groups,selection_order:r.selection_order,summary:clean(e.summary(r.groups,false))};
}else if(stage==="optimize"){
 if(!initial||!Array.isArray(initial.groups))throw Error("complete frozen initial grouping required");
 const r=api.optimize(e,initial);
 result={groups:r.groups,ledger:r.ledger,summary:clean(r.summary),initial_summary:clean(r.initial_summary),stop_reason:r.stop_reason,whole_mapping_inverse_equal:r.whole_mapping_inverse_equal,global_optimum_claimed:r.global_optimum_claimed};
}else throw Error("unknown planning stage");
return {schema:"heptatorch.main-ordinary3722.complete-static-planning-stage.v1",stage,program:identity(program),source:facts.source,complete_config:config,result,unchanged_exported_planner_functions_called:true,whole_HIA_loaded:false,original_Python_check_sources_executed:false,native_executed:false,Torch_executed:false,qualification:"HOLD"};
}