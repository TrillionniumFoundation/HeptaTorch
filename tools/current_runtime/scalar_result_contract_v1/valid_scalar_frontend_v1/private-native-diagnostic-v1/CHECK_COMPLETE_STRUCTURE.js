function checkPrivateStructure(input,hashes){
"use strict";const started=Date.now(),need=(x,m)=>{if(!x)throw Error(m);};
function types(s){return s?s.split(",").map(x=>{const m=/^([A-Za-z_]\w*):([A-Za-z_]\w*)$/.exec(x);need(m,"typed parameter "+x);return{name:m[1],type:m[2]};}):[];}
function parse(src){
 const header=/^hia-asm\.v1 hepta\.hia\.program\.v8 [A-Za-z_]\w*\n/.exec(src);need(header,"whole HIA header");let cursor=header[0].length,definitions=new Map();
 while(cursor<src.length){
  const h=/^fn ([A-Za-z_]\w*)\(([^\n]*)\) -> \(([^\n]*)\) effects\(([^\n]*)\) entry\(([A-Za-z_]\w*)\)\n/.exec(src.slice(cursor));need(h,"whole function header "+cursor);
  const end=src.indexOf("\nend\n",cursor+h[0].length);need(end>=0,"whole function end");const body=src.slice(cursor,end+5);need(!definitions.has(h[1]),"unique full function");const blocks=new Map(),lines=src.slice(cursor+h[0].length,end+1).trimEnd().split("\n"),allRegisters=new Map();let current=null;
  for(const line of lines){const b=/^block ([A-Za-z_]\w*)\((.*)\)$/.exec(line);if(b){need(!blocks.has(b[1]),"unique block");current={params:types(b[2]),lines:[]};blocks.set(b[1],current);for(const p of current.params){need(!allRegisters.has(p.name),"unique block SSA "+h[1]+":"+p.name);allRegisters.set(p.name,p.type);}}else{need(current&&line.startsWith("  "),"complete instruction line");current.lines.push(line.slice(2));}}
  definitions.set(h[1],{name:h[1],params:types(h[2]),results:h[3]?h[3].split(","):[],effects:h[4].split(","),start:h[5],blocks,allRegisters,body,calls:new Set(),instructions:0});
  cursor=end+5;
 }
 need(cursor===src.length,"all aggregate bytes consumed");return definitions;
}
const relation=JSON.parse(input.relation),spec=JSON.parse(input.spec);
need(relation.parent.whole_utf8===input.parent&&relation.new_aggregate.whole_utf8===input.aggregate&&relation.new_unit.whole_utf8===input.unit,"full relation endpoints");
need(input.aggregate===relation.header_after+input.parent.slice(relation.header_before.length)+relation.complete_added_functions_utf8,"full forward relation");
need(relation.header_before+input.aggregate.slice(relation.header_after.length,-relation.complete_added_functions_utf8.length)===input.parent,"full reverse relation");
const P=parse(input.parent),F=parse(input.aggregate);need(P.size===23&&F.size===27,"all23plus4");
for(const[n,f]of P)need(F.get(n)?.body===f.body,"whole original function unchanged "+n);
const exportLine="exports("+[...F.keys()].join(",")+")\n";need(input.unit===relation.header_after+exportLine+input.aggregate.slice(relation.header_after.length),"complete exported unit inverse");
const rows=[];let maxParams=0,maxResults=0,maxBlocks=0,totalBlocks=0,totalInstructions=0;
for(const[n,f]of F){
 need(f.blocks.has(f.start),"declared entry");const first=f.blocks.get(f.start);need(JSON.stringify(first.params)===JSON.stringify(f.params),"entry arguments match function "+n);
 maxParams=Math.max(maxParams,f.params.length);maxResults=Math.max(maxResults,f.results.length);maxBlocks=Math.max(maxBlocks,f.blocks.size);totalBlocks+=f.blocks.size;
 const edges=new Map();
 for(const[bn,b]of f.blocks){
  maxParams=Math.max(maxParams,b.params.length);const regs=new Map(b.params.map(p=>[p.name,p.type]));let terminated=false;const targets=[];
  function args(s){const names=s?s.split(","):[];for(const name of names)need(regs.has(name),"in-block SSA operand "+n+":"+bn+":"+name);return names.map(name=>regs.get(name));}
  function target(name,values){need(f.blocks.has(name),"defined block target");need(JSON.stringify(args(values))===JSON.stringify(f.blocks.get(name).params.map(p=>p.type)),"complete block edge types "+n+":"+bn+"->"+name);targets.push(name);}
  for(const line of b.lines){need(!terminated,"no instructions after terminator");let m;
   if((m=/^ret\((.*)\)$/.exec(line))){need(JSON.stringify(args(m[1]))===JSON.stringify(f.results),"exact return types");terminated=true;continue;}
   if((m=/^jump ([A-Za-z_]\w*)\((.*)\)$/.exec(line))){target(m[1],m[2]);terminated=true;continue;}
   if((m=/^branch ([A-Za-z_]\w*) ([A-Za-z_]\w*)\(([^)]*)\) ([A-Za-z_]\w*)\(([^)]*)\)$/.exec(line))){need(regs.get(m[1])==="bool","boolean branch");target(m[2],m[3]);target(m[4],m[5]);terminated=true;continue;}
   m=/^([^=]+) = ([A-Za-z_.]\w*(?:\.[A-Za-z_]\w*)*)\(([^)]*)\)(?: (.*))?$/.exec(line);need(m,"complete supported source assignment "+line);const dest=types(m[1]),at=args(m[3]),meta=m[4]?JSON.parse(m[4]):{};f.instructions++;
   if(m[2]==="call"){need(Object.keys(meta).join(",")==="function"&&F.has(meta.function),"complete internal callee");const g=F.get(meta.function);need(JSON.stringify(at)===JSON.stringify(g.params.map(p=>p.type))&&JSON.stringify(dest.map(p=>p.type))===JSON.stringify(g.results),"exact call signature "+n+"->"+g.name);need(g.effects.every(e=>f.effects.includes(e)),"callee effects included");f.calls.add(g.name);}
   for(const p of dest){need(!f.allRegisters.has(p.name),"global unique SSA assignment "+n+":"+p.name);f.allRegisters.set(p.name,p.type);regs.set(p.name,p.type);}
  }
  need(terminated,"complete block terminator");edges.set(bn,targets);
 }
 const seen=new Set(),todo=[f.start];while(todo.length){const b=todo.pop();if(seen.has(b))continue;seen.add(b);todo.push(...edges.get(b));}need(seen.size===f.blocks.size,"all CFG blocks reachable "+n);
 totalInstructions+=f.instructions;rows.push({name:n,body:hashes(f.body),parameters:f.params.length,results:f.results.length,blocks:f.blocks.size,instructions:f.instructions,unique_registers:f.allRegisters.size,calls:[...f.calls].sort(),all_block_edges_and_call_signatures_checked:true});
}
const limits=spec.original14_limits;need(hashes(input.unit).bytes<=limits.source_bytes&&F.size<=limits.functions&&totalBlocks<=limits.blocks&&maxBlocks<=limits.blocks_per_function&&totalInstructions<=limits.instructions&&maxParams<=limits.parameters&&maxResults<=limits.results,"original applicable unit14 ceilings");
const complete=new Set(),visiting=new Set();function visit(n){need(!visiting.has(n),"no whole-call cycle");if(complete.has(n))return;visiting.add(n);for(const d of F.get(n).calls)visit(d);visiting.delete(n);complete.add(n);}for(const n of F.keys())visit(n);
const mut=relation.mutable_word_read_relation;need(mut.before_whole===P.get("getr").body&&mut.after_whole===F.get("typemeta_diag_load_mut_word_v1").body&&mut.after_whole.replace("fn typemeta_diag_load_mut_word_v1(","fn getr(").replaceAll(":mutbuf",":readbuf")===mut.before_whole,"exact mutable word reader specialization");
need(input.aggregate.indexOf('required_output:u64 = const() {"value":64}')<input.aggregate.indexOf('input_bytes:u64 = buffer.len(is)'),"output guard first");
need(input.aggregate.indexOf('input_bytes:u64 = buffer.len(is)')<input.aggregate.indexOf('  index:u64 = call(ds,at0)'),"input guard before request loads");
return {schema:"heptatorch.typemeta-diagnostic.independent-v8-structural-source.v1",status:"PASS_COMPLETE_SOURCE_INVERSE_SSA_CALL_CFG_STRUCTURE",elapsed_milliseconds:Date.now()-started,pins:{parent:hashes(input.parent),aggregate:hashes(input.aggregate),unit:hashes(input.unit),relation:hashes(input.relation),spec:hashes(input.spec)},rows,counts:{functions:F.size,original_functions:P.size,blocks:totalBlocks,instructions:totalInstructions,maximum_parameters:maxParams,maximum_results:maxResults,maximum_blocks_per_function:maxBlocks},whole23_original_bodies_equal:true,whole_inverse_equal:true,original14_limits:limits,original_Python_source_gates_executed:false,full_HIA_opcode_typechecker_or_compiler_executed:false,HIA_native_executed:false,Cpp_executed:false,production_changed:false,scope:"Complete byte binding, declarations, block SSA uses, edge/call signatures and reachability. Original frozen Python predicates and native opcode/type validation remain required; this V8 source check does not replace them."};
}
