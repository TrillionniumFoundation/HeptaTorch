function makeMain3722ExhaustiveDAGCut(originalProgram,identity){
"use strict";
const original=new Function("return ("+originalProgram+");")()(identity),HARD=original.HARD,PACK=original.PACK;
const need=(x,m)=>{if(!x)throw Error("whole-function module-DAG cut: "+m);};
const raw=x=>JSON.stringify(x,null,2)+"\n",pin=x=>identity(raw(x));
const compact=s=>({objects:s.objects,legal:s.legal,violations:s.violations,predicted_external_call_sites:s.predicted_external_call_sites,total_call_sites:s.total_call_sites,metrics:s.metrics.map(m=>({module:m.module,functions:m.functions,instructions:m.instructions,blocks:m.blocks,source_bytes:m.source_bytes,signatures:m.signatures,call_sites:m.call_sites,valid:m.valid,reasons:m.reasons}))});
async function optimize(facts,config,initial,onCheckpoint,controls){
 need(typeof onCheckpoint==="function","complete durable checkpoint callback");
 need(controls&&Number.isInteger(controls.max_improvements)&&controls.max_improvements>0&&controls.max_improvements<=config.max_improvements,"bounded original improvement count");
 need(Number.isInteger(controls.checkpoint_every)&&controls.checkpoint_every>=1&&controls.checkpoint_every<=64,"bounded explicit checkpoint cadence");
 const e=original.prepare(facts,config),start=e.summary(initial,true);
 need(start.objects<=HARD.objects,"all original object/source requirements at entry");
 let groups=initial.map(g=>g.slice()),assigned=new Map(),metrics=groups.map((g,i)=>e.metric(g,i)),ledger=[],receipts=[];
 groups.forEach((g,i)=>g.forEach(n=>assigned.set(n,i)));
 const size=groups.length,initialPin=pin(initial),stats={passes:0,move_candidates:0,swap_candidates:0,full_metrics:0,module_DAG_tests:0,accepted_moves:0,accepted_swaps:0};
 let moduleWeights=Array.from({length:size},()=>Array(size).fill(0));
 for(const [caller,row]of e.core)for(const [callee,n]of row.targets)if(e.core.has(callee)){const a=assigned.get(caller),b=assigned.get(callee);if(a!==b)moduleWeights[a][b]+=n;}
 function topology(matrix){
  const waiting=matrix.map(row=>row.reduce((n,x)=>n+(x>0?1:0),0)),order=[],done=new Set();
  for(;;){
   const next=waiting.findIndex((n,i)=>n===0&&!done.has(i));if(next<0)break;
   done.add(next);order.push(next);
   for(let caller=0;caller<size;caller++)if(matrix[caller][next]>0)waiting[caller]--;
  }
  return order.length===size?order:null;
 }
 need(topology(moduleWeights)!==null,"initial whole module DAG acyclic");
 function changedGraph(overrides){
  const incident=new Map(),at=n=>overrides.has(n)?overrides.get(n):assigned.get(n);
  for(const name of overrides.keys()){
   for(const [target,n]of e.core.get(name).targets)if(e.core.has(target))incident.set(name+"\0"+target,[name,target,n]);
   for(const [caller,n]of e.incoming.get(name))incident.set(caller+"\0"+name,[caller,name,n]);
  }
  const delta=new Map(),key=(a,b)=>a*size+b;
  const bump=(a,b,n)=>{if(a!==b){const k=key(a,b);delta.set(k,(delta.get(k)||0)+n);}};
  for(const [caller,callee,n]of incident.values()){
   bump(assigned.get(caller),assigned.get(callee),-n);bump(at(caller),at(callee),n);
  }
  for(const [k,d]of delta){
   const a=Math.floor(k/size),b=k%size,m=moduleWeights[a][b]+d;
   need(m>=0,"complete changed pair multiplicity nonnegative");
   if(m>0&&moduleWeights[b][a]+(delta.get(key(b,a))||0)>0){
    stats.direct_cycle_refusals=(stats.direct_cycle_refusals||0)+1;return null;
   }
  }
  const matrix=moduleWeights.map(row=>row.slice());
  for(const [caller,callee,n]of incident.values()){
   const oldA=assigned.get(caller),oldB=assigned.get(callee),newA=at(caller),newB=at(callee);
   if(oldA!==oldB)matrix[oldA][oldB]-=n;if(newA!==newB)matrix[newA][newB]+=n;
  }
  for(const row of matrix)need(row.every(x=>x>=0),"complete edge multiplicities nonnegative");
  stats.module_DAG_tests=(stats.module_DAG_tests||0)+1;
  const order=topology(matrix);return order?{matrix,order}:null;
 }

 function cheap(index,remove,add){
  const m=metrics[index],r=remove?e.core.get(remove):{instructions:0,blocks:0},a=add?e.core.get(add):{instructions:0,blocks:0};
  const count=groups[index].length-(remove?1:0)+(add?1:0);
  return count>0&&count<=PACK.functions&&m.instructions-r.instructions+a.instructions<=PACK.instructions&&m.blocks-r.blocks+a.blocks<=PACK.blocks;
 }
 function full(names,index){stats.full_metrics++;const m=e.metric(e.sort(names),index);return m.valid?m:null;}
 function weightRows(){
  const w=new Map([...e.core].map(([n])=>[n,Array(size).fill(0)]));
  for(const [n,r]of e.core)for(const [t,k]of r.targets)if(e.core.has(t)){w.get(n)[assigned.get(t)]+=k;w.get(t)[assigned.get(n)]+=k;}
  return w;
 }
 const ordinal=n=>e.position.get(n);
 function candidates(w,swaps){
  const rows=[];
  if(!swaps){
   for(const [name,row]of e.core){
    const from=assigned.get(name),weights=w.get(name);
    if(groups[from].length<=1)continue;
    for(let to=0;to<size;to++){
     const gain=weights[to]-weights[from];if(from===to||gain<=0||!cheap(to,null,name))continue;
     stats.move_candidates++;rows.push({kind:"move",name,from,to,gain});
    }
   }
  }else{
   const cap=config.max_swap_candidates_per_unit;
   for(let a=0;a<size;a++)for(let b=a+1;b<size;b++){
    const xs=groups[a].slice().sort((x,y)=>(w.get(y)[b]-w.get(y)[a])-(w.get(x)[b]-w.get(x)[a])||ordinal(x)-ordinal(y)).slice(0,cap);
    const ys=groups[b].slice().sort((x,y)=>(w.get(y)[a]-w.get(y)[b])-(w.get(x)[a]-w.get(x)[b])||ordinal(x)-ordinal(y)).slice(0,cap);
    for(const x of xs)for(const y of ys){
     stats.swap_candidates++;
     if(!cheap(a,x,y)||!cheap(b,y,x))continue;
     const between=(e.core.get(x).targets.get(y)||0)+(e.core.get(y).targets.get(x)||0);
     const gain=w.get(x)[b]-w.get(x)[a]+w.get(y)[a]-w.get(y)[b]-2*between;
     if(gain>0)rows.push({kind:"swap",x,y,from:a,to:b,gain});
    }
   }
  }
  rows.sort((a,b)=>b.gain-a.gain||a.from-b.from||a.to-b.to||ordinal(a.name||a.x)-ordinal(b.name||b.x)||ordinal(a.y||a.name)-ordinal(b.y||b.name));
  return rows;
 }
 function exhaustiveSwap(w){
  let best=null;
  for(let a=0;a<size;a++)for(let b=a+1;b<size;b++){
   for(const x of groups[a])for(const y of groups[b]){
    stats.swap_candidates++;
    if(!cheap(a,x,y)||!cheap(b,y,x))continue;
    const between=(e.core.get(x).targets.get(y)||0)+(e.core.get(y).targets.get(x)||0);
    const gain=w.get(x)[b]-w.get(x)[a]+w.get(y)[a]-w.get(y)[b]-2*between;
    if(gain<=0||best&&gain<=best.gain)continue;
    const q={kind:"swap",x,y,from:a,to:b,gain};
    const overrides=new Map([[x,b],[y,a]]);
    if(!changedGraph(overrides))continue;
    const left=full(groups[a].filter(n=>n!==x).concat(y),a);
    if(!left)continue;
    const right=full(groups[b].filter(n=>n!==y).concat(x),b);
    if(!right)continue;
    best=q;
   }
  }
  return best;
 }
 function completeGraph(){
  const graph=Array.from({length:size},()=>Array(size).fill(0));let external=e.supportExternal;
  for(const [n,row]of e.core)for(const [t,m]of row.targets){
   if(!e.core.has(t)){external+=m;continue;}const a=assigned.get(n),b=assigned.get(t);if(a!==b){graph[a][b]+=m;external+=m;}
  }
  need(JSON.stringify(graph)===JSON.stringify(moduleWeights),"complete final module multiplicities exactly rebuilt");
  return external;
 }
 let currentCut=start.predicted_external_call_sites;
 function commit(q){
  const names=q.kind==="move"?[[q.name,q.to]]:[[q.x,q.to],[q.y,q.from]],overrides=new Map(names);
  const from=groups[q.from],to=groups[q.to];
  const afterFrom=e.sort(q.kind==="move"?from.filter(n=>n!==q.name):from.filter(n=>n!==q.x).concat(q.y));
  const afterTo=e.sort(q.kind==="move"?to.concat(q.name):to.filter(n=>n!==q.y).concat(q.x));
  const a=full(afterFrom,q.from),b=full(afterTo,q.to);if(!a||!b)return false;
  const change=changedGraph(overrides);if(!change)return false;
  let graphCut=e.supportExternal;for(const row of change.matrix)for(const k of row)graphCut+=k;
  for(const [n,row]of e.core)for(const [t,m]of row.targets)if(!e.core.has(t))graphCut+=m;
  need(currentCut-graphCut===q.gain&&q.gain>0,"exact incident gain matches complete module edge cut");
  const step={...q,bodies:names.map(([name])=>({name,body:e.core.get(name).body})),
   before_from:pin(from),before_to:pin(to),after_from:pin(afterFrom),after_to:pin(afterTo),
   before_cut:currentCut,after_cut:graphCut,complete_module_DAG_acyclic:true};
  groups[q.from]=afterFrom;groups[q.to]=afterTo;metrics[q.from]=a;metrics[q.to]=b;
  for(const [name,toIndex]of names)assigned.set(name,toIndex);
  moduleWeights=change.matrix;currentCut=graphCut;ledger.push(step);
  if(q.kind==="move")stats.accepted_moves++;else stats.accepted_swaps++;
  return true;
 }

 function snapshot(reason){
  need(completeGraph()===currentCut,"complete cut independently recounted");
  const order=topology(moduleWeights);need(order&&order.length===size,"complete module DAG topological permutation");
  const ordered=order.map(i=>groups[i].slice()),summary=e.summary(ordered,true),restored=Array(size);
  need(summary.predicted_external_call_sites===currentCut&&summary.objects===start.objects,"unchanged object count and original full source summary");
  order.forEach((oldIndex,i)=>{restored[oldIndex]=ordered[i].slice();});
  for(let i=ledger.length-1;i>=0;i--){
   const q=ledger[i],a=restored[q.from],b=restored[q.to];
   need(JSON.stringify(pin(a))===JSON.stringify(q.after_from)&&JSON.stringify(pin(b))===JSON.stringify(q.after_to),"whole inverse endpoints "+i);
   if(q.kind==="move"){
    need(b.includes(q.name)&&!a.includes(q.name),"inverse whole move membership");
    restored[q.from]=e.sort(a.concat(q.name));restored[q.to]=b.filter(n=>n!==q.name);
   }else{
    need(a.includes(q.y)&&!a.includes(q.x)&&b.includes(q.x)&&!b.includes(q.y),"inverse whole swap membership");
    restored[q.from]=e.sort(a.filter(n=>n!==q.y).concat(q.x));restored[q.to]=e.sort(b.filter(n=>n!==q.x).concat(q.y));
   }
   need(JSON.stringify(pin(restored[q.from]))===JSON.stringify(q.before_from)&&JSON.stringify(pin(restored[q.to]))===JSON.stringify(q.before_to),"whole inverse source groups "+i);
  }
  need(JSON.stringify(restored)===JSON.stringify(initial),"complete inverse restores every initial group byte");
  return {schema:"heptatorch.main-ordinary3722.module-DAG-cut-checkpoint.v1",
   source:facts.source,original_config:config,controls,initial_groups:initialPin,
   initial_summary:compact(start),complete_groups:ordered,complete_summary:compact(summary),
   complete_accepted_ledger:ledger.map(x=>({...x})),complete_module_order:order,
   whole_mapping_inverse_equal:true,all_body_and_ABI_facts_unchanged:true,
   complete_module_DAG_acyclic:true,whole_core_function_count:e.core.size,
   complete_module_call_matrix:moduleWeights.map(r=>r.slice()),
   statistics:{...stats},stop_reason:reason,
   call_prediction_accepted:currentCut<config.source_call_prediction_cap,
   native_executed:false,Python_executed:false,actual_units_emitted:false,
   actual_ELF_relocation_rows_received:false,global_optimum_claimed:false,qualification:"HOLD"};
 }
 let reason="bounded-improvement-count";
 while(ledger.length<controls.max_improvements){
  stats.passes++;
  const w=weightRows();
  let chosen=false;
  for(const q of candidates(w,false)){if(commit(q)){chosen=true;break;}}
  if(!chosen){const q=exhaustiveSwap(w);if(q){need(commit(q),"exhaustive selected pair remains legal");chosen=true;}}
  if(!chosen){reason="no-positive-whole-move-or-exhaustive-whole-function-swap";break;}
  if(ledger.length%controls.checkpoint_every===0){const s=snapshot("complete-improvement-checkpoint");const receipt=await onCheckpoint(s);receipts.push({accepted:ledger.length,cut:currentCut,receipt});}
  if(currentCut<config.source_call_prediction_cap){reason="strict-original-source-call-prediction-met";break;}
 }
 const result=snapshot(reason),receipt=await onCheckpoint(result);
 return {schema:"heptatorch.main-ordinary3722.module-DAG-cut-result.v1",
  status:result.call_prediction_accepted?"SOURCE_CALL_PREDICTION_CANDIDATE_ONLY":"SOURCE_CALL_PREDICTION_STILL_EXCEEDS_ORIGINAL_CAP",
  checkpoint_receipts:receipts,final_receipt:receipt,
  source:facts.source,initial_external_calls:start.predicted_external_call_sites,
  final_external_calls:currentCut,objects:start.objects,accepted_improvements:ledger.length,
  complete_statistics:stats,stop_reason:reason,complete_groups:result.complete_groups,
  whole_mapping_inverse_equal:true,original_all_source_constraints_checked:true,
  native_executed:false,actual_ELF_relocation_rows_received:false,qualification:"HOLD"};
}
return Object.freeze({optimize});
}
