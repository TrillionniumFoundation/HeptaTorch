function compare_complete_resource_limits(lowRaw,highRaw,identity) {
 const a=JSON.parse(lowRaw),b=JSON.parse(highRaw),diff=[],counts={objects:0,arrays:0,scalars:0};
 const need=(v,m)=>{if(!v)throw Error("resource two-limit complete comparison: "+m);};
 need(a.schema===b.schema&&a.status===b.status&&a.status==="PASS_COMPLETE_FINITE_SOURCE_INTERPRETER_RESOURCE_CASE_ONLY"&&a.recipe.index===b.recipe.index,"same successful complete original recipe");
 need(a.address_limit===20971520&&b.address_limit===134217728,"the two unchanged original limits");
 function visit(x,y,path) {
  need((x===null)===(y===null)&&typeof x===typeof y&&Array.isArray(x)===Array.isArray(y),"exact type "+path);
  if(x===null||typeof x!=="object"){
   counts.scalars++;if(x===y)return;
   const top=path==="$.address_limit",nested=/^\$\.(complete_requests_and_replies\[[0-9]+\]\.attempts|complete_resource_controls\[[0-7]\]\.entry_attempts)\[1\]\.address_limit$/.test(path);
   need(top||nested,"unpermitted entire value mismatch "+path);
   need(top?(x===20971520&&y===134217728):(x==="20971520"&&y==="134217728"),"exact limit values "+path);
   diff.push({path,low:x,high:y});return;
  }
  if(Array.isArray(x)){counts.arrays++;need(x.length===y.length,"complete array length "+path);for(let i=0;i<x.length;i++)visit(x[i],y[i],path+"["+i+"]");return;}
  counts.objects++;const keys=Object.keys(x).sort(),other=Object.keys(y).sort();need(JSON.stringify(keys)===JSON.stringify(other),"complete object field set "+path);for(const k of keys)visit(x[k],y[k],path+"."+k);
 }
 visit(a,b,"$");
 need(diff.length===17&&diff.filter(x=>x.path.startsWith("$.complete_requests_and_replies")).length===8&&diff.filter(x=>x.path.startsWith("$.complete_resource_controls")).length===8,"only top limit plus eight complete copied allocator facts twice");
 return{schema:"heptatorch.scoped-main-typed-triangle.resource-two-limit-complete-comparison.v1",status:"PASS_COMPLETE_TWO_INDEPENDENT_SOURCE_RUNS_EQUAL_EXCEPT_DECLARED_LIMIT_ONLY",recipe:a.recipe.index,low:identity(lowRaw),high:identity(highRaw),complete_allowed_differences:diff,complete_recursive_census:counts,entire_Owner_trial_wire_counts_observations_and_coverage_equal:true,source_model_only:true,native_RLIMIT_equivalence_claimed:false};
}