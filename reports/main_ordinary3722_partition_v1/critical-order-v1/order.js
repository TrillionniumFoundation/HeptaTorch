function orderWholeMainFunctionsByCriticalWork(e,mode){
 "use strict";
 const MODES=["remaining-height","remaining-block-path","remaining-instruction-path","downstream-max-blocks","ready-largest-blocks","ready-largest-instructions"];
 if(!MODES.includes(mode))throw Error("explicit frozen ordering mode");
 const work=new Map();
 for(const name of [...e.ordered].reverse()){
  const row=e.core.get(name),next=[...e.incoming.get(name).keys()].map(n=>work.get(n));
  if(next.some(x=>!x))throw Error("entire original reverse topology");
  const maximum=field=>next.reduce((v,x)=>Math.max(v,x[field]),0);
  work.set(name,{height:1+maximum("height"),block_path:row.blocks+maximum("block_path"),instruction_path:row.instructions+maximum("instruction_path"),max_block:Math.max(row.blocks,maximum("max_block"))});
 }
 const score=name=>{
  const r=e.core.get(name),w=work.get(name),tie=-e.position.get(name);
  if(mode==="remaining-height")return [w.height,w.block_path,r.blocks,tie];
  if(mode==="remaining-block-path")return [w.block_path,w.height,r.blocks,tie];
  if(mode==="remaining-instruction-path")return [w.instruction_path,w.height,r.blocks,tie];
  if(mode==="downstream-max-blocks")return [w.max_block,w.block_path,w.height,r.blocks,tie];
  if(mode==="ready-largest-blocks")return [r.blocks,w.block_path,w.height,tie];
  return [r.instructions,w.instruction_path,w.height,tie];
 };
 const better=(a,b)=>{for(let i=0;i<a.length;i++){if(a[i]>b[i])return true;if(a[i]<b[i])return false;}return false;};
 const left=new Map(),ready=new Set(),done=new Set(),ordered=[],decisions=[];
 for(const [name,r]of e.core){const n=[...r.targets.keys()].filter(t=>e.core.has(t)).length;left.set(name,n);if(!n)ready.add(name);}
 while(ordered.length<e.core.size){
  let chosen=null,best=null;
  for(const name of ready){const value=score(name);if(chosen===null||better(value,best)){chosen=name;best=value;}}
  if(chosen===null)throw Error("complete ready set exhausted before whole core");
  const row=e.core.get(chosen);
  if(![...row.targets.keys()].every(t=>!e.core.has(t)||done.has(t)))throw Error("complete selected function prerequisites");
  decisions.push({ordinal:ordered.length,name:chosen,score:best,ready_before_selection:ready.size});
  ordered.push(chosen);done.add(chosen);ready.delete(chosen);
  for(const caller of e.incoming.get(chosen).keys()){
   const n=left.get(caller)-1;if(n<0)throw Error("negative actual readiness count");left.set(caller,n);if(n===0)ready.add(caller);
  }
 }
 if(done.size!==e.core.size||new Set(ordered).size!==e.core.size||ready.size!==0)throw Error("entire function bijection");
 return {schema:"heptatorch.complete-main.critical-ready-ordering.v1",mode,whole_function_count:e.core.size,ordered,decisions,priority_facts:[...e.core].map(([name,row])=>({name,blocks:row.blocks,instructions:row.instructions,...work.get(name)})),all_actual_callees_precede_callers:true,original_function_bodies_modified:false,packing_limits_modified:false,native_executed:false};
}
