function reviewMain3722ModuleDAGCut(input,identity){
 const checks=[],need=(ok,label,data)=>{if(!ok)throw Error(label);checks.push({label,data:data===undefined?true:data});};
 const raw=x=>JSON.stringify(x,null,2)+"\n",pin=x=>identity(raw(x)),eq=(a,b)=>JSON.stringify(a)===JSON.stringify(b);
 need(eq(identity(input.original_program),{bytes:32198,sha256:"0b926f7033a70e0d0cc9adde32099914f8f75c16a0ee9bcdcf0bcc478fb72bac"}),"unchanged complete original packing/summary implementation");
 const original=new Function("return ("+input.original_program+");")()(identity),e=original.prepare(input.facts,input.config);
 need(e.core.size===3722&&eq(input.config.source,{bytes:11977298,sha256:"ebefba25924a7b1e169ff2e83b5d22778a869b2ee9fe19751ce658691095a0be"}),"one exact3722 source population");
 function graph(groups,label){
  const assigned=new Map();groups.forEach((g,i)=>g.forEach(n=>{if(assigned.has(n)||!e.core.has(n))throw Error(label+" duplicate or unknown whole function");assigned.set(n,i);}));
  need(assigned.size===e.core.size,label+" every function exactly once");
  const size=groups.length,matrix=Array.from({length:size},()=>Array(size).fill(0));let cut=e.supportExternal;
  for(const [n,row]of e.core)for(const [t,k]of row.targets){
   if(!e.core.has(t)){cut+=k;continue;}const a=assigned.get(n),b=assigned.get(t);if(a!==b){matrix[a][b]+=k;cut+=k;}
  }
  const waiting=matrix.map(r=>r.reduce((n,k)=>n+(k>0?1:0),0)),done=new Set(),order=[];
  while(done.size<size){
   const k=waiting.findIndex((v,i)=>v===0&&!done.has(i));
   if(k<0)throw Error(label+" complete module cycle");
   done.add(k);order.push(k);for(let i=0;i<size;i++)if(matrix[i][k]>0)waiting[i]--;
  }
  need(order.length===size,label+" all module dependencies acyclic");
  return {matrix,cut,order};
 }
 let current=input.initial_groups.map(g=>g.slice()),accepted=0,moves=0,swaps=0;const phases=[];
 need(e.summary(current,true).predicted_external_call_sites===35113,"fixed original63-object seed and full source requirements");
 for(let stage=0;stage<input.stages.length;stage++){
  const s=input.stages[stage],initial=current.map(g=>g.slice()),size=current.length;
  need(eq(pin(initial),s.initial_groups),"exact stage initial mapping "+stage);
  let cut=e.summary(initial,true).predicted_external_call_sites;
  const stageRows=[];
  for(let i=0;i<s.complete_accepted_ledger.length;i++){
   const q=s.complete_accepted_ledger[i],a=current[q.from],b=current[q.to];
   need(Number.isInteger(q.from)&&Number.isInteger(q.to)&&q.from>=0&&q.to>=0&&q.from<size&&q.to<size&&q.from!==q.to,"whole changed group coordinates");
   need(eq(pin(a),q.before_from)&&eq(pin(b),q.before_to)&&q.before_cut===cut,"exact complete step input "+stage+":"+i);
   for(const body of q.bodies)need(eq(e.core.get(body.name).body,body.body),"unchanged complete function body "+body.name);
   let left,right;
   if(q.kind==="move"){
    need(a.includes(q.name)&&!b.includes(q.name)&&a.length>1,"whole move and nonempty source");
    left=a.filter(n=>n!==q.name);right=e.sort(b.concat(q.name));moves++;
   }else{
    need(q.kind==="swap"&&a.includes(q.x)&&b.includes(q.y)&&!a.includes(q.y)&&!b.includes(q.x),"whole disjoint pair swap");
    left=e.sort(a.filter(n=>n!==q.x).concat(q.y));right=e.sort(b.filter(n=>n!==q.y).concat(q.x));swaps++;
   }
   need(eq(pin(left),q.after_from)&&eq(pin(right),q.after_to),"exact complete step output");
   const lm=e.metric(left,q.from),rm=e.metric(right,q.to);
   need(lm.valid&&rm.valid&&left.length&&right.length,"all original changed source/signature/packing limits");
   current[q.from]=left;current[q.to]=right;
   const actual=graph(current,"stage"+stage+" step"+i);
   need(actual.cut===q.after_cut&&cut-actual.cut===q.gain&&q.gain>0,"independent full call recount and strict decrease");
   cut=actual.cut;accepted++;
   stageRows.push({ordinal:i,kind:q.kind,cut,from_metric:{functions:lm.functions,blocks:lm.blocks,instructions:lm.instructions,signatures:lm.signatures,source_bytes:lm.source_bytes},to_metric:{functions:rm.functions,blocks:rm.blocks,instructions:rm.instructions,signatures:rm.signatures,source_bytes:rm.source_bytes}});
  }
  const actual=graph(current,"stage"+stage+" final");
  need(eq(actual.matrix,s.complete_module_call_matrix)&&eq(actual.order,s.complete_module_order),"complete final module matrix and canonical topological order");
  const ordered=actual.order.map(i=>current[i].slice());
  need(eq(ordered,s.complete_groups),"whole stage final mapping");
  const summary=e.summary(ordered,true);
  need(summary.objects===63&&summary.predicted_external_call_sites===cut&&cut===s.complete_summary.predicted_external_call_sites&&summary.total_call_sites===41482,"full original final summary and unchanged complete call population");
  let inverse=current.map(g=>g.slice());
  for(const q of s.complete_accepted_ledger.slice().reverse()){
   need(eq(pin(inverse[q.from]),q.after_from)&&eq(pin(inverse[q.to]),q.after_to),"reverse whole step input");
   if(q.kind==="move"){inverse[q.from]=e.sort(inverse[q.from].concat(q.name));inverse[q.to]=inverse[q.to].filter(n=>n!==q.name);}
   else{inverse[q.from]=e.sort(inverse[q.from].filter(n=>n!==q.y).concat(q.x));inverse[q.to]=e.sort(inverse[q.to].filter(n=>n!==q.x).concat(q.y));}
   need(eq(pin(inverse[q.from]),q.before_from)&&eq(pin(inverse[q.to]),q.before_to),"reverse whole step output");
  }
  need(eq(inverse,initial)&&s.whole_mapping_inverse_equal===true,"whole stage inverse recovers every seed byte");
  need(s.native_executed===false&&s.Python_executed===false&&s.actual_units_emitted===false&&s.actual_ELF_relocation_rows_received===false,"source-only evidence boundary");
  phases.push({stage,initial:pin(initial),final:pin(ordered),accepted:s.complete_accepted_ledger.length,cut,complete_steps:stageRows});
  current=ordered;
 }
 need(accepted===244&&moves===89&&swaps===155,"complete188 bounded plus56 exhaustive improvements");
 const final=e.summary(current,true);
 need(final.objects===63&&final.predicted_external_call_sites===34235,"exact final source result");
 return {schema:"heptatorch.main-ordinary3722.module-DAG-cut-independent-review.v1",
  status:"PASS_WHOLE_MAPPING_LIMITS_AND_INVERSES_BUT_CALL_CAP_STILL_FAILS",
  checks:checks.length,complete_checks:checks,complete_stage_replay:phases,
  final_groups:pin(current),initial_external_calls:35113,final_external_calls:34235,
  strict_source_cap:32768,additional_reduction_needed_for_strict_cap:1468,
  complete_core_functions:3722,objects:63,accepted_improvements:accepted,moves,swaps,
  original_body_ABI_and_all_source_limits_preserved:true,global_infeasibility_claimed:false,
  native_executed:false,Python_executed:false,actual_units_emitted:false,qualification:"HOLD"};
}