function reviewCombined47Bodies(high,capacity,makeReview){
 const R=makeReview(),cfg=[],declarations=[],need=(v,m)=>{if(!v)throw Error(m);};
 const pairs=[...Object.entries(high.functions),...Object.entries(capacity.functions)];
 need(pairs.length===47&&new Set(pairs.map(x=>x[0])).size===47,"exact47");
 for(const[name,f]of pairs)for(const side of["before","after"]){
  const p=R.parse(f[side].text),seen=new Set(),todo=[p.entry];
  while(todo.length){const n=todo.pop();if(seen.has(n))continue;seen.add(n);const t=p.blocks[n].terminal;if(t.kind==="branch")todo.push(t.yes,t.no);else if(t.kind==="jump")todo.push(t.target);}
  const unreachable=Object.keys(p.blocks).filter(x=>!seen.has(x));need(unreachable.length===0,"unreachable "+name+"/"+side);
  cfg.push({name,side,blocks:Object.keys(p.blocks).length,reachable:seen.size,unreachable});
  const defs=new Map();let named=0;const duplicates=[];
  for(const b of Object.values(p.blocks))for(const[n,t,kind]of[...b.params.map(([n,t])=>[n,t,"block_parameter"]),...b.instructions.flatMap(x=>x.outputs.map(([n,t])=>[n,t,"instruction_result"]))]){
   if(n==="_")continue;named++;const record={block:b.name,type:t,kind};
   if(defs.has(n))duplicates.push({name:n,first:defs.get(n),second:record});else defs.set(n,record);
  }
  need(JSON.stringify(p.params)===JSON.stringify(p.blocks[p.entry].params),"formal-entry identity");
  need(duplicates.length===0,"global declaration collision "+name+"/"+side);
  declarations.push({name,side,named_declarations:named,unique_names:defs.size,duplicates});
 }
 return {schema:"r47.combined47.local-cfg-declarations.v1",status:"PASS_ALL94_LOCAL_CFG_AND_DECLARATIONS",functions:47,bodies:94,cfg,declarations,scope:"All complete before/after selected function bodies only. This supplements but does not execute or replace the original whole4461/all64 structure/SSA/declaration/CFG gate.",qualifications:{complete_structure:null,native:null,SOURCE:null,model:null,cold:null,Owner:null,original196:null}};
}