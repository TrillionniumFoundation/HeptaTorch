function spreadWholeHeavyLeafFunctions(e,startFraction){
 "use strict";
 if(![0,0.25,0.5].includes(startFraction))throw Error("explicit original-position spreading fraction");
 const family=new Map(),pool=new Set();
 for(const [name,r]of e.core){
  if(r.blocks<100||[...r.targets.keys()].some(t=>e.core.has(t)))continue;
  const callers=[...e.incoming.get(name).keys()],deadline=callers.length?Math.min(...callers.map(n=>e.position.get(n))):e.ordered.length;
  if(deadline<=0)throw Error("pure heavy leaf has invalid whole-source deadline");
  if(!family.has(deadline))family.set(deadline,[]);
  family.get(deadline).push(name);pool.add(name);
 }
 const schedule=[];
 for(const [deadline,names]of [...family].sort((a,b)=>a[0]-b[0])){
  names.sort((a,b)=>e.position.get(a)-e.position.get(b));
  for(let i=0;i<names.length;i++){
   const target=Math.min(deadline-1,Math.floor(deadline*(startFraction+(1-startFraction)*(i+1)/(names.length+1))));
   schedule.push({name:names[i],original_position:e.position.get(names[i]),first_caller_position:deadline,scheduled_position:target,blocks:e.core.get(names[i]).blocks,instructions:e.core.get(names[i]).instructions});
  }
 }
 schedule.sort((a,b)=>a.scheduled_position-b.scheduled_position||a.first_caller_position-b.first_caller_position||a.original_position-b.original_position);
 const ordered=[],done=new Set();let cursor=0;
 const emit=n=>{if(done.has(n))throw Error("duplicate complete function");for(const t of e.core.get(n).targets.keys())if(e.core.has(t)&&!done.has(t))throw Error("actual dependency not ready "+n+" -> "+t);ordered.push(n);done.add(n);};
 for(let index=0;index<e.ordered.length;index++){
  while(cursor<schedule.length&&schedule[cursor].scheduled_position<=index)emit(schedule[cursor++].name);
  const n=e.ordered[index];if(!pool.has(n))emit(n);
 }
 while(cursor<schedule.length)emit(schedule[cursor++].name);
 if(done.size!==e.core.size||ordered.length!==e.core.size)throw Error("whole source function bijection");
 return{schema:"heptatorch.main-ordinary3722.whole-heavy-leaf-spread-order.v1",start_fraction:startFraction,minimum_blocks:100,whole_function_count:e.core.size,whole_heavy_leaf_count:pool.size,schedule,ordered,all_actual_callees_precede_callers:true,all_nonheavy_relative_positions_preserved:true,all_source_body_ABIs_unchanged:true,all_original_hard_and_packing_limits_unchanged:true};
}
