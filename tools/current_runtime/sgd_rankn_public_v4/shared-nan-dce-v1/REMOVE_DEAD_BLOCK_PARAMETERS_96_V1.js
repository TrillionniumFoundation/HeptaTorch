"use strict";
function removeDeadBlockParameters(unit,parserSource){
 const parse=eval(parserSource+"\nparse"),render=eval(parserSource+"\nrender");
 function need(v,m){if(!v)throw Error(m);}
 const definitions={},derived={},relations=[];
 for(const m of unit.matchAll(/^fn (\w+)\([^\n]+ entry\([^\n]+\)\n[\s\S]*?\nend\n/gm))definitions[m[1]]=m[0];
 need(Object.keys(definitions).length===96,"whole actual96 definitions");
 for(const [name,raw]of Object.entries(definitions)){
  const f=parse(raw);need(render(f)===raw,"whole original canonical round trip");
  const blocks=Object.fromEntries(f.blocks.map(b=>[b.name,b])),live={};
  function edges(t){return t.kind==="branch"?[t.yes,t.no]:t.kind==="jump"?[t]:[];}
  for(const b of f.blocks){
   live[b.name]=new Set(b.ops.flatMap(o=>o.args));
   if(b.term.kind==="branch")live[b.name].add(b.term.cond);
   if(b.term.kind==="ret")for(const a of b.term.args)live[b.name].add(a);
   if(b.name===f.entry)for(const p of b.params)live[b.name].add(p.name);
  }
  let changed;do{changed=false;
   for(const b of f.blocks)for(const e of edges(b.term)){
    need(blocks[e.target]&&e.args.length===blocks[e.target].params.length,"whole exact edge population");
    blocks[e.target].params.forEach((p,i)=>{if(live[e.target].has(p.name)&&!live[b.name].has(e.args[i])){live[b.name].add(e.args[i]);changed=true;}});
   }
  }while(changed);
  const removed={};for(const b of f.blocks)removed[b.name]=b.params.map((p,i)=>!live[b.name].has(p.name)?i:-1).filter(i=>i>=0);
  need(removed[f.entry].length===0,"function entry and declared ABI untouched");
  const g=JSON.parse(JSON.stringify(f));
  for(const b of g.blocks){
   for(const e of edges(b.term)){const gone=new Set(removed[e.target]);e.args=e.args.filter((_,i)=>!gone.has(i));}
   const gone=new Set(removed[b.name]);b.params=b.params.filter((_,i)=>!gone.has(i));
  }
  const after=render(g);need(render(parse(after))===after,"whole derived round trip");derived[name]=after;
  relations.push({name,full_before:raw,full_after:after,removed_parameter_indices:removed,direct_and_transitive_live_names:Object.fromEntries(Object.entries(live).map(([n,x])=>[n,[...x]])),removed_count:Object.values(removed).reduce((n,a)=>n+a.length,0)});
 }
 return {schema:"heptatorch.unit24.complete_dead_block_parameter_candidate.v1",functions:derived,relations,counts:{functions:96,changed_functions:relations.filter(r=>r.full_before!==r.full_after).length,removed_block_parameters:relations.reduce((n,r)=>n+r.removed_count,0)},scope:{all_function_ABIs_preserved:true,all_original_operations_and_calls_preserved:true,all_original_branch_conditions_and_returns_preserved:true,only_edge_argument_slots_and_corresponding_block_parameters_removed:true,source_proof_pending:true,native_executed:false}};
}
