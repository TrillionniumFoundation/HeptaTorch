function scanOrdinary3722CostFacts(raw,compositionRaw,identity){
 const need=(ok,message)=>{if(!ok)throw Error("ordinary3722 cost facts: "+message);};
 const same=(a,b)=>a.bytes===b.bytes&&a.sha256===b.sha256;
 const source={bytes:11977298,sha256:"ebefba25924a7b1e169ff2e83b5d22778a869b2ee9fe19751ce658691095a0be"};
 need(same(identity(raw),source),"complete candidate source");
 need(same(identity(compositionRaw),{bytes:136201,sha256:"c5ff94715c9a8b78efbf02fdf0d71ce7acbb2d58428b6079111d5be59bfd7bdc"}),"complete original composition report");
 const composition=JSON.parse(compositionRaw),header=/^hia-asm.v1 hepta.hia.program.v8 [A-Za-z_][A-Za-z0-9_]*\n/.exec(raw);
 need(header&&composition.functions===3722&&composition.whole_call_ABI_and_DAG.acyclic===true,"existing whole-source gate");
 let cursor=header[0].length,totalCalls=0;const rows=[],names=new Set();
 while(cursor<raw.length){
  const end=raw.indexOf("\nend\n",cursor);need(end>=cursor,"complete function terminator");
  const body=raw.slice(cursor,end+5);
  const h=/^fn ([A-Za-z_][A-Za-z0-9_]*)\(([^\n]*)\) -> \(([^\n]*)\) effects\(([^\n]*)\) entry\(([A-Za-z_][A-Za-z0-9_]*)\)\n/.exec(body);
  need(h&&!names.has(h[1]),"unique complete function header");
  const name=h[1],params=h[2]?h[2].split(","):[],results=h[3]?h[3].split(","):[],effects=h[4]?h[4].split(","):[],calls={},arity={},firstOrder=[];
  for(const m of body.matchAll(/\bcall\(([^()\n]*)\) \{"function":"([^"]+)"\}/g)){
   if(!Object.hasOwn(calls,m[2])){calls[m[2]]=0;arity[m[2]]=[];firstOrder.push(m[2]);}
   calls[m[2]]++;const n=m[1]?m[1].split(",").length:0;if(!arity[m[2]].includes(n))arity[m[2]].push(n);
   totalCalls++;
  }
  const blocks=[...body.matchAll(/^block ([A-Za-z_][A-Za-z0-9_]*)\(([^\n]*)\)$/gm)];
  const lines=body.split("\n"),indented=lines.filter(l=>l.startsWith("  ")),assigned=indented.filter(l=>l.includes(" = ")),terminal=indented.filter(l=>/^  (branch|jump|ret)\b/.test(l));
  const other=indented.filter(l=>!l.includes(" = ")&&!/^  (branch|jump|ret)\b/.test(l));
  need(other.length===0,"all instruction line categories "+name);
  names.add(name);rows.push({
   ordinal:rows.length,name,offset:cursor,bytes:body.length,sha256:identity(body).sha256,
   complete_header:h[0],
   exact_external_declaration:h[0].replace("entry("+h[5]+")\n","external()\n"),
   ABI:[params.map(x=>x.slice(x.lastIndexOf(":")+1)),results,[...effects].sort()],
   declared_effect_order:effects,
   blocks:blocks.length,
   maximum_block_parameters:Math.max(0,...blocks.map(b=>b[2]?b[2].split(",").length:0)),
   assigned_instruction_lines:assigned.length,
   terminator_lines:terminal.length,
   all_indented_instruction_and_terminator_lines:indented.length,
   complete_callee_multiplicity:calls,
   complete_callee_arities:arity,
   complete_callee_first_occurrence_order:firstOrder
  });
  cursor=end+5;
 }
 need(cursor===raw.length&&rows.length===3722,"complete source consumption and census");
 let internalEdges=0,externalCalls=0;const external={};
 for(const row of rows)for(const [callee,n]of Object.entries(row.complete_callee_multiplicity)){
  if(names.has(callee))internalEdges++;
  else{
   externalCalls+=n;
   const t=external[callee]??={call_sites:0,arities:[]};t.call_sites+=n;
   for(const a of row.complete_callee_arities[callee])if(!t.arities.includes(a))t.arities.push(a);
  }
 }
 need(totalCalls===composition.whole_call_ABI_and_DAG.whole_call_sites&&internalEdges===composition.whole_call_ABI_and_DAG.unique_internal_edges,"complete call population matches original composition");
 const sortedExternal=Object.fromEntries(Object.keys(external).sort().map(n=>[n,[...external[n].arities].sort((a,b)=>a-b)]));
 need(JSON.stringify(sortedExternal)===JSON.stringify(composition.whole_call_ABI_and_DAG.external),"exact original external symbol/arity set");
 return {
  schema:"heptatorch.main3692.ordinary3722.complete-core-cost-facts.v1",
  status:"PASS_COMPLETE_FIXED_SOURCE_FACTS_ONLY",
  source,complete_program_header:header[0],functions:rows.length,
  complete_definition_order:rows.map(x=>x.name),complete_functions:rows,
  total_source_function_bytes:rows.reduce((n,r)=>n+r.bytes,0),
  whole_call_sites:totalCalls,unique_internal_edges:internalEdges,
  complete_external_calls:external,external_call_sites:externalCalls,
  complete_source_consumed:true,
  instruction_count_definitions:{
   assigned_instruction_lines:"Every indented line containing an SSA assignment delimiter; includes single, multi-result and underscore assignments.",
   terminator_lines:"Every indented branch, jump or ret line.",
   all_indented_instruction_and_terminator_lines:"Exact sum of the preceding two counts; no other indented line category exists in this complete source."
  },
  module_assignment:null,module_plan_generated:false,
  external_providers:"Separate original support modules remain mandatory. No provider body, export, visibility, alias or qualification is inferred from this aggregate-only census.",
  original_source_gate_not_reexecuted:true,
  Python_executed:false,HIA_VM_executed:false,native_executed:false,Torch_executed:false,qualification:"HOLD"
 };
}
