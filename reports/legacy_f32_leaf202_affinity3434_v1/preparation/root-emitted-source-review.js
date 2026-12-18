function reviewWholeEmitted3434UnitBytes(rawByName,plan,graph,identity){
"use strict";
let checks=0;const need=(x,m)=>{checks++;if(!x)throw Error("root emitted3434: "+m);},canon=x=>Array.isArray(x)?x.map(canon):x&&typeof x==="object"?Object.fromEntries(Object.keys(x).sort().map(k=>[k,canon(x[k])])):x,same=(a,b,m)=>need(JSON.stringify(canon(a))===JSON.stringify(canon(b)),m);
const facts=new Map(graph.complete_function_facts.map(f=>[f.key,f])),seen=new Set(),unitReceipts=[];let calls=0,external=0,functions=0;
need(Object.keys(rawByName).length===62&&plan.unit_roster.length===62,"all62 entire unit inputs");
for(const row of plan.unit_roster){
 const raw=rawByName[row.name];need(typeof raw==="string","entire source "+row.name);same(identity(raw),row.source,"whole unit source SHA "+row.name);
 const envelope=/^hia-asm\.v1 hepta\.hia\.program\.v8 ([A-Za-z_][A-Za-z_0-9]*)\nexports\(([^\n]*)\)\n/.exec(raw);
 const originalProgramNames={rng03:"tensor_rng_frozen03",owners:"tensor_generator_owners01"};
 need(!!envelope&&envelope[1]===(originalProgramNames[row.name]||row.name),"complete original unit program envelope");same(envelope[2]?envelope[2].split(","):[],row.exports,"whole export order");
 let at=envelope[0].length,blocks=0,assignments=0,unitCalls=0,unitExternal=0;const imports={},order=[],bodies=[];
 const origin=["rng03","owners"].includes(row.name)?row.name:"core";
 while(at<raw.length){
  const h=/^fn ([A-Za-z_][A-Za-z_0-9]*)\(([^\n]*)\) -> \(([^\n]*)\) effects\(([^\n]*)\) (external\(\)|entry\([A-Za-z_][A-Za-z_0-9]*\))\n/.exec(raw.slice(at));need(!!h,"complete function header at "+row.name+"/"+at);
  const params=h[2]?h[2].split(","):[],rets=h[3]?h[3].split(","):[],effects=h[4]?h[4].split(","):[];
  need(params.every(x=>/^[A-Za-z_][A-Za-z_0-9]*:[A-Za-z_][A-Za-z_0-9]*$/.test(x)),"whole typed parameter headers");
  const abi=[params.map(p=>p.split(":")[1]),rets,effects.slice().sort()];
  if(h[5]==="external()"){need(!Object.hasOwn(imports,h[1])&&!order.length,"each import precedes definitions");imports[h[1]]=abi;at+=h[0].length;continue;}
  const end=raw.indexOf("\nend\n",at+h[0].length);need(end>=0,"whole defined function EOF");
  const body=raw.slice(at,end+5),key=origin+"/"+h[1],fact=facts.get(key);need(!!fact&&!seen.has(key),"whole module-qualified function exactly once "+key);seen.add(key);
  same(identity(body),fact.source,"original whole function bytes "+key);same(abi,fact.abi,"original complete ABI "+key);need(h[0].slice(0,-1)===fact.header,"whole literal original header "+key);
  const names={};for(const m of body.matchAll(/\{"function"\s*:\s*"([A-Za-z_][A-Za-z_0-9]*)"\}/g))names[m[1]]=(names[m[1]]||0)+1;
  same(names,fact.complete_callee_name_multiset,"all actual whole-body caller multiplicities "+key);
  const callCount=Object.values(names).reduce((a,b)=>a+b,0);need(callCount===(body.match(/ = call\(/g)||[]).length,"all actual call assignments consumed");
  const b=(body.match(/^block /gm)||[]).length,i=(body.match(/ = /g)||[]).length;need(b===fact.blocks&&i===fact.assignments,"actual complete body cost");
  const ext=Object.entries(names).reduce((n,[name,k])=>n+(Object.hasOwn(imports,name)?k:0),0);
  for(const name of Object.keys(names))need(Object.hasOwn(imports,name)||row.complete_defined_function_order.includes(name),"every actual callee local or imported");
  blocks+=b;assignments+=i;unitCalls+=callCount;unitExternal+=ext;order.push(h[1]);bodies.push({key,source:fact.source,calls:callCount,external_calls:ext});at=end+5;
 }
 need(at===raw.length,"entire source consumed to EOF");same(order,row.complete_defined_function_order,"entire actual definition order");same(imports,row.imports,"entire actual imported ABI population");
 need(order.length===row.functions&&order.length+Object.keys(imports).length===row.signatures&&blocks===row.blocks&&assignments===row.instructions,"all actual emitted unit metrics");
 unitReceipts.push({name:row.name,source:row.source,complete_body_identities:bodies,functions:order.length,signatures:row.signatures,blocks,assignments,call_sites:unitCalls,external_call_sites:unitExternal});
 calls+=unitCalls;external+=unitExternal;functions+=order.length;
}
need(seen.size===facts.size&&functions===3462&&[...facts.keys()].every(k=>seen.has(k)),"all original core and support bodies exactly once");
need(calls===38626&&external===32057,"entire actual emitted call census independently recounted");
return{schema:"heptatorch.legacy3434.root-whole-emitted-units-review.v1",status:"PASS_ALL62_WHOLE_EMITTED_UNIT_BYTES_ONLY",checks,source:graph.source,complete_unit_receipts:unitReceipts,total_functions:functions,total_call_sites:calls,predicted_external_source_call_sites:external,static_source_margin:32768-external,complete_module_qualified_bodies_preserved:true,actual_ELF_relocations_received:false,compiler_executed:false,native_executed:false,Torch_executed:false,qualification:"HOLD actual native compiler, object, linker and double-cold results required"};
}