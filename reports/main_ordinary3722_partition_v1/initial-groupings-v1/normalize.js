function normalizeOrdinary3722Costs(author,composition,supportSources,scoped,identity,config){
 const same=(a,b)=>JSON.stringify(a)===JSON.stringify(b),need=(v,m)=>{if(!v)throw Error("cost facts: "+m);checked++};let checked=0;
 need(author.schema==="heptatorch.main3692.ordinary3722.complete-core-cost-facts.v1"&&author.functions===3722,"complete original fact schema/population");
 need(same(author.source,config.source)&&same(composition.source,author.source)&&composition.functions===3722,"whole source/composition identities");
 need(author.complete_source_consumed&&author.complete_functions.length===3722&&author.complete_definition_order.length===3722,"complete consumed fact population");
 const core=[],names=new Map(),support=[],byName=new Map(author.complete_functions.map(x=>[x.name,x]));let cursor=author.complete_program_header.length,totalCalls=0,totalBlocks=0,totalInstructions=0,internalEdges=0,externalCalls=0;
 for(const [i,r]of author.complete_functions.entries()){
  need(r.ordinal===i&&r.name===author.complete_definition_order[i]&&r.offset===cursor&&!names.has(r.name),"one contiguous source record "+r.name);
  need(Number.isSafeInteger(r.bytes)&&r.bytes>0&&/^[0-9a-f]{64}$/.test(r.sha256),"complete whole-body identity "+r.name);
  need(r.exact_external_declaration===r.complete_header.replace(/ entry\([A-Za-z_][A-Za-z_0-9]*\)\n$/," external()\n"),"exact complete external declaration "+r.name);
  need(Number.isSafeInteger(r.assigned_instruction_lines)&&r.assigned_instruction_lines>=0&&r.blocks>0&&r.blocks<=256&&r.maximum_block_parameters<=16,"original body instruction/block limits "+r.name);
  need(r.terminator_lines===r.blocks&&r.all_indented_instruction_and_terminator_lines===r.assigned_instruction_lines+r.terminator_lines,"all original indented line categories "+r.name);
  const calls=Object.entries(r.complete_callee_multiplicity).sort((a,b)=>a[0]<b[0]?-1:a[0]>b[0]?1:0);
  need(new Set(r.complete_callee_first_occurrence_order).size===calls.length&&calls.every(([n,v])=>r.complete_callee_first_occurrence_order.includes(n)&&Number.isSafeInteger(v)&&v>0),"complete unique ordered callee multiplicities "+r.name);
  const row={name:r.name,ordinal:i,body:{bytes:r.bytes,sha256:r.sha256},header:r.complete_header,ABI:r.ABI,
   instructions:r.assigned_instruction_lines,blocks:r.blocks,calls,call_sites:calls.reduce((n,x)=>n+x[1],0)};
  core.push(row);names.set(r.name,row);cursor+=r.bytes;totalCalls+=row.call_sites;totalBlocks+=r.blocks;totalInstructions+=row.instructions;
 }
 need(cursor===author.source.bytes&&cursor-author.complete_program_header.length===author.total_source_function_bytes,"whole source byte intervals fully cover once");
 const external={};
 for(const r of author.complete_functions)for(const [n,count]of Object.entries(r.complete_callee_multiplicity)){
  if(names.has(n)){internalEdges++;need(same(r.complete_callee_arities[n],[names.get(n).ABI[0].length]),"every internal callee supplied arity "+r.name+" -> "+n);}
  else{externalCalls+=count;external[n]=(external[n]||0)+count;need(same(r.complete_callee_arities[n],composition.whole_call_ABI_and_DAG.external[n]),"every exact original external arity "+n);}
 }
 need(totalCalls===41385&&totalCalls===author.whole_call_sites&&totalCalls===composition.whole_call_ABI_and_DAG.whole_call_sites,"entire original call population");
 need(internalEdges===19735&&internalEdges===author.unique_internal_edges&&internalEdges===composition.whole_call_ABI_and_DAG.unique_internal_edges,"every unique internal directed edge");
 need(externalCalls===65&&externalCalls===author.external_call_sites&&Object.keys(external).length===9,"complete nine external symbol population");
 for(const name of ["rng03","owners"]){
  const raw=supportSources[name];need(same(identity(raw),config.support[name]),"fixed independent support "+name);
  const p=scoped.parse(raw,true),definitions=[];
  for(const [n,body]of Object.entries(p.definitions)){
   const calls=[...body.matchAll(/\{"function"\s*:\s*"([A-Za-z_][A-Za-z_0-9]*)"\}/g)],multiplicity=new Map();
   need(calls.length===body.split(" = call(").length-1,"complete module-qualified support calls "+name+"::"+n);
   for(const c of calls)multiplicity.set(c[1],(multiplicity.get(c[1])||0)+1);
   definitions.push({name:n,ordinal:definitions.length,body:identity(body),header:body.slice(0,body.indexOf("\n")+1),ABI:p.signatures[n],
    instructions:body.split(" = ").length-1,blocks:(body.match(/^block /gm)||[]).length,
    calls:[...multiplicity].sort((a,b)=>a[0]<b[0]?-1:a[0]>b[0]?1:0),call_sites:calls.length});
  }
  support.push({name,source:identity(raw),functions:p.functions,blocks:p.blocks,instructions:p.instructions,
   complete_defined_function_order:definitions.map(r=>r.name),exports:p.exports,imports:p.imports,definitions});
 }
 const rng=support[0];need(same([...rng.exports].sort(),Object.keys(external).sort()),"all original external calls bind exact exported RNG support set");
 for(const n of rng.exports){const r=rng.definitions.find(x=>x.name===n);need(same(composition.whole_call_ABI_and_DAG.external[n],[r.ABI[0].length]),"whole external provider arity "+n);}
 const facts={schema:"heptatorch.complete-module-qualified-call-cost-facts.v1",source:author.source,core,
  aggregate:{functions:core.length,blocks:totalBlocks,instructions:totalInstructions},support,
  exact_original_scoped_parser:config.original_scoped_parser,complete_body_bytes_preserved:true,
  native_executed:false,actual_ELF_relocation_rows_received:false};
 return{facts,report:{schema:"heptatorch.main-ordinary3722.complete-cost-normalization.v1",status:"PASS_COMPLETE_RECEIVED_FACTS_AND_ORIGINAL_SUPPORT_SOURCE",
  checks:checked,source:author.source,source_function_bytes:author.total_source_function_bytes,functions:core.length,
  blocks:totalBlocks,instructions:totalInstructions,core_call_sites:totalCalls,internal_edges:internalEdges,external_calls:external,
  support:support.map(s=>({name:s.name,source:s.source,functions:s.functions,imports:s.imports,exports:s.exports})),
  original_fact_fields_unchanged:true,instruction_basis:"original SSA assignment delimiter only; terminators retained in source facts but not added to pinned compiler instruction count",
  whole_HIA_source_read_here:false,main_grouping_executed:false,Python_executed:false,native_executed:false,Torch_executed:false,qualification:"HOLD"}};
}
