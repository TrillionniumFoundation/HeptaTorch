function packWholeFunctionsWithConvexCallClusters(e,preferredOrder,options){
 "use strict";
 const need=(ok,label)=>{if(!ok)throw Error("whole convex packing: "+label);};
 need(Array.isArray(preferredOrder)&&preferredOrder.length===e.core.size&&new Set(preferredOrder).size===e.core.size&&preferredOrder.every(n=>e.core.has(n)),"complete preferred ordering");
 need(Number.isInteger(options.max_merges)&&options.max_merges>=0&&options.max_merges<=4096,"bounded merge work");
 need(Number.isInteger(options.max_candidate_edges)&&options.max_candidate_edges>0&&options.max_candidate_edges<=8192,"bounded candidate work");
 need(["total","growth"].includes(options.score),"explicit cost score");
 const preference=new Map(preferredOrder.map((n,i)=>[n,i])),originalNames=[...e.core.keys()],nodes=new Map(originalNames.map((n,i)=>[i,[n]])),ledger=[];
 const cost=names=>names.reduce((a,n)=>{const r=e.core.get(n);a.functions++;a.instructions+=r.instructions;a.blocks+=r.blocks;return a;},{functions:0,instructions:0,blocks:0});
 const fits=c=>c.functions<=65&&c.instructions<=3600&&c.blocks<=1000;
 const normalized=c=>c.functions/65+c.instructions/3600+c.blocks/1000;
 function graph(){
  const owner=new Map(),out=new Map(),incoming=new Map(),costs=new Map();
  for(const [id,names]of nodes){out.set(id,new Map());incoming.set(id,new Map());costs.set(id,cost(names));for(const n of names){need(!owner.has(n),"one whole function per cluster");owner.set(n,id);}}
  need(owner.size===e.core.size,"every original function in a cluster");
  for(const [n,r]of e.core)for(const [target,w]of r.targets)if(e.core.has(target)){
   const a=owner.get(n),b=owner.get(target);if(a===b)continue;
   out.get(a).set(b,(out.get(a).get(b)||0)+w);incoming.get(b).set(a,(incoming.get(b).get(a)||0)+w);
  }
  return{owner,out,incoming,costs};
 }
 function convex(g,a,b){
  const descendants=new Set([a]),todo=[a];
  while(todo.length){const id=todo.pop();for(const t of g.out.get(id).keys())if(!descendants.has(t)){descendants.add(t);todo.push(t);}}
  need(descendants.has(b),"candidate is actual directed call edge");
  const ids=new Set([b]),back=[b],c={...g.costs.get(b)};
  while(back.length){
   const id=back.pop();
   for(const t of g.incoming.get(id).keys())if(descendants.has(t)&&!ids.has(t)){
    ids.add(t);back.push(t);const q=g.costs.get(t);c.functions+=q.functions;c.instructions+=q.instructions;c.blocks+=q.blocks;
    if(!fits(c))return null;
   }
  }
  need(ids.has(a),"full current quotient interval contains both endpoints");
  const names=e.sort([...ids].flatMap(id=>nodes.get(id))),m=e.metric(names,0);if(!m.valid)return null;
  let gain=0;for(const id of ids)for(const [t,w]of g.out.get(id))if(ids.has(t))gain+=w;
  const weight=normalized(c),largest=Math.max(...[...ids].map(id=>normalized(g.costs.get(id))));
  const denominator=options.score==="growth"&&[...ids].some(id=>nodes.get(id).length>1)?weight-largest:weight;
  return{ids:[...ids].sort((x,y)=>x-y),names,cost:c,gain,score:gain/Math.max(denominator,1e-12)};
 }
 let stop="configured-merge-bound";const attempted=[];
 for(let iteration=0;iteration<options.max_merges;iteration++){
  const g=graph(),edges=[];
  for(const [a,targets]of g.out)for(const [b,w]of targets){
   const ca=g.costs.get(a),cb=g.costs.get(b),sum={functions:ca.functions+cb.functions,instructions:ca.instructions+cb.instructions,blocks:ca.blocks+cb.blocks};
   if(fits(sum))edges.push({a,b,w,preliminary:w/normalized(sum)});
  }
  edges.sort((x,y)=>y.preliminary-x.preliminary||y.w-x.w||x.a-y.a||x.b-y.b);
  let best=null,examined=0,feasible=0;
  for(const edge of edges.slice(0,options.max_candidate_edges)){
   examined++;const candidate=convex(g,edge.a,edge.b);if(!candidate)continue;feasible++;
   if(!best||candidate.score>best.score||candidate.score===best.score&&(candidate.gain>best.gain||candidate.gain===best.gain&&candidate.ids.join(",")<best.ids.join(",")))best=candidate;
  }
  attempted.push({iteration,total_prefiltered_edges:edges.length,examined_edges:examined,feasible_examined_edges:feasible});
  if(!best){stop="no-feasible-convex-merge-in-examined-prefix";break;}
  const id=best.ids[0],before=best.ids.map(k=>({id:k,names:[...nodes.get(k)]}));
  for(const k of best.ids)nodes.delete(k);nodes.set(id,best.names);
  ledger.push({iteration,merged_id:id,before,after:[...best.names],cost:best.cost,weighted_internal_call_gain:best.gain,score:best.score});
 }
 const g=graph(),left=new Map([...g.out].map(([id,m])=>[id,m.size])),ready=new Set([...left].filter(([,n])=>n===0).map(([id])=>id)),order=[],rank=new Map([...nodes].map(([id,names])=>[id,Math.min(...names.map(n=>preference.get(n)))]));
 while(ready.size){
  let id=null;for(const k of ready)if(id===null||rank.get(k)<rank.get(id)||rank.get(k)===rank.get(id)&&k<id)id=k;
  ready.delete(id);order.push(id);
  for(const caller of g.incoming.get(id).keys()){const n=left.get(caller)-1;need(n>=0,"current quotient readiness");left.set(caller,n);if(n===0)ready.add(caller);}
 }
 need(order.length===nodes.size,"full contracted module graph is acyclic");
 const groups=[],metrics=[],where=new Map();
 for(const id of order){
  const names=nodes.get(id),c=g.costs.get(id),dependencies=[...g.out.get(id).keys()];
  need(dependencies.every(t=>where.has(t)),"all atomic callees placed first");
  const first=dependencies.length?Math.max(...dependencies.map(t=>where.get(t))):0;
  let selected=-1,next=null,metric=null;
  for(let j=first;j<groups.length;j++){
   const m=metrics[j];if(m.functions+c.functions>65||m.instructions+c.instructions>3600||m.blocks+c.blocks>1000)continue;
   const ns=e.sort([...groups[j],...names]),nm=e.metric(ns,j);if(nm.valid){selected=j;next=ns;metric=nm;break;}
  }
  if(selected<0){selected=groups.length;next=e.sort(names);metric=e.metric(next,selected);need(metric.valid,"entire atomic cluster fits unchanged original limits");}
  groups[selected]=next;metrics[selected]=metric;where.set(id,selected);
 }
 const summary=e.summary(groups,false),restored=new Map([...nodes].map(([id,names])=>[id,[...names]]));
 for(const step of [...ledger].reverse()){
  need(JSON.stringify(restored.get(step.merged_id))===JSON.stringify(step.after),"complete inverse contracted member set");
  restored.delete(step.merged_id);for(const item of step.before){need(!restored.has(item.id),"inverse atom is unoccupied");restored.set(item.id,item.names);}
 }
 need(restored.size===originalNames.length&&originalNames.every((n,i)=>JSON.stringify(restored.get(i))===JSON.stringify([n])),"whole merge ledger restores all original singleton functions");
 return{schema:"heptatorch.main-ordinary3722.complete-convex-call-cluster-packing.v1",options,source:e.config.source,original_configuration:e.config,preferred_order:preferredOrder,merges:ledger,complete_candidate_work_counts:attempted,stop_reason:stop,complete_clusters:[...nodes].sort((a,b)=>a[0]-b[0]).map(([id,names])=>({id,names,cost:g.costs.get(id)})),complete_cluster_topology:order,groups,summary:{...summary,assigned:[...summary.assigned]},entire_quotient_graph_acyclic:true,whole_contraction_inverse_equal:true,all_actual_group_constraints_recomputed:true,all_original_function_bodies_and_ABIs_preserved:true,body_duplication:false,source_call_prediction_passed:summary.predicted_external_call_sites<e.config.source_call_prediction_cap,global_optimum_claimed:false,actual_units_emitted:false,Python_executed:false,native_executed:false,qualification:"HOLD"};
}
