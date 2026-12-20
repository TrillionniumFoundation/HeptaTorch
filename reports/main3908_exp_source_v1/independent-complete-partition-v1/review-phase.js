async function reviewExp6Phase(I,phase,read,U,T,G,capture){
"use strict";
const checks=[],reads=[];
function need(ok,label){checks.push({label,passed:!!ok});if(!ok)throw Error("Exp6 phase "+phase+": "+label);}
function norm(v){if(Array.isArray(v))return v.map(norm);if(v&&typeof v==="object")return Object.fromEntries(Object.keys(v).sort().map(k=>[k,norm(v[k])]));return v;}
const eq=(a,b)=>JSON.stringify(norm(a))===JSON.stringify(norm(b)),id=s=>U.identity(s);
async function get(p,label){
 const raw=await read(p);need(typeof raw==="string"&&eq(id(raw),{bytes:p.bytes,sha256:p.sha256})&&G.gitBlob(T.encode(raw))===p.blob_sha,"complete SOURCE identity "+label);
 reads.push({role:label,blob_sha:p.blob_sha,bytes:p.bytes,sha256:p.sha256});return raw;
}
try{
 need(phase==="old"||phase==="new","bounded original or candidate SOURCE phase");
 const parserRaw=await get(I.parser,"independent parser"),parse=new Function(parserRaw+";return parseUnit;")();
 const old=JSON.parse(await get(I.original_plan,"complete original plan"));
 let plan=old;
 if(phase==="new"){
  const m=JSON.parse(await get(I.candidate_plan_manifest,"contiguous plan manifest"));
  need(eq(m.parts,I.candidate_plan_parts)&&eq(m.whole,I.candidate_plan_whole)&&m.logical_aggregate_created===false,"exact four-part candidate plan no logical aggregate GET");
  let raw="",end=0;
  for(let i=0;i<m.parts.length;i++){const p=m.parts[i];need(p.index===i&&p.start===end&&p.end===p.start+p.bytes&&p.bytes<=800000,"plan contiguous part "+i);raw+=await get(p,"plan part "+i);end=p.end;}
  need(eq(id(raw),{bytes:m.whole.bytes,sha256:m.whole.sha256})&&G.gitBlob(T.encode(raw))===m.whole.blob_sha&&end===m.whole.bytes,"whole candidate plan");plan=JSON.parse(raw);raw=null;
 }
 const builder=await get(I.original_builder,"whole original builder");
 need(builder.includes('require(ready, "cyclic module imports")')&&builder.includes('runtime["definitions"].get(function) == body')&&builder.includes('actual == sig and provider != entry["name"]'),"complete original body ABI and cycle gate retained");
 const model=JSON.parse(await get(I.original_model,"complete original aggregate model")),sourceOrder=model.complete_candidate_call_graph.map(x=>x.name);
 const roster=phase==="old"?I.original_units:I.candidate_units;
 const planRoster=phase==="old"?old.unit_storage_receipts.map(r=>({...r,path:"tools/current_runtime/main3884_call_forwarders_source_v1/"+r.path})):plan.unit_storage_receipts;
 need(eq(roster,planRoster)&&roster.length===64&&new Set(roster.map(r=>r.name)).size===64,"whole64 source roster including exact relative/repository path distinction");
 const facts=[],core=new Map(),bodies=new Map(),providers=new Map(),completeImports={},deps={},metrics=[];
 let totalCalls=0,totalExternal=0,totalImports=0,totalDefinitions=0;
 const maxima={source:0,signatures:0,blocks:0,instructions:0,packing_definitions:0,packing_blocks:0,packing_instructions:0};
 for(let i=0;i<roster.length;i++){
  const pin=roster[i],raw=await get(pin,"whole unit "+pin.name),p=parse(raw),local=new Set(p.functions.map(f=>f.name)),isCore=i>0&&i<63;
  need(/^[\x00-\x7f]*$/.test(raw)&&!raw.includes("\r")&&pin.ordinal===i,"whole ASCII/LF and exact ordinal "+pin.name);
  need(p.name===(i===0?"tensor_rng_frozen03":i===63?"tensor_generator_owners01":pin.name)&&new Set(p.exports).size===p.exports.length&&p.exports.every(n=>local.has(n)),"header/export envelope "+pin.name);
  const frows=[];
  for(const f of p.functions){
   const blocks=[...f.body.matchAll(/^block [A-Za-z_][A-Za-z_0-9]*\(([^\n]*)\)$/gm)];
   const match=/^fn [A-Za-z_][A-Za-z_0-9]*\(([^\n]*)\) -> \(([^\n]*)\) effects\(([^\n]*)\) entry\([A-Za-z_][A-Za-z_0-9]*\)\n/.exec(f.header);
   const pars=match?.[1]?match[1].split(","):[],effects=match?.[3]?match[3].split(","):[];
   const valid=!!match&&pars.every(x=>/^[A-Za-z_][A-Za-z_0-9]*:[A-Za-z_][A-Za-z_0-9]*$/.test(x))&&pars.length<=16&&f.signature[1].length<=3&&new Set(effects).size===effects.length&&f.blocks>0&&f.blocks<=256&&blocks.length===f.blocks&&blocks.every(b=>!b[1]||b[1].split(",").length<=16)&&f.calls.length===(f.body.match(/ = call\(/g)||[]).length&&f.calls.every(n=>Object.hasOwn(p.signatures,n));
   if(!valid)throw Error("complete header/block/call bound "+pin.name+"/"+f.name);
   const row={name:f.name,offset:f.offset,header:f.header,ABI:f.signature,body:id(f.body),blocks:f.blocks,instructions:f.instructions,calls:f.calls};
   frows.push(row);if(isCore){if(core.has(f.name))throw Error("duplicate core "+f.name);core.set(f.name,row);bodies.set(f.name,f.body);}
  }
  need(frows.length===p.functions.length,"all complete function headers block/call/ABI checks "+pin.name);
  const blocks=frows.reduce((s,f)=>s+f.blocks,0),ins=frows.reduce((s,f)=>s+f.instructions,0),sigs=Object.keys(p.signatures).length;
  const all=frows.reduce((s,f)=>s+f.calls.length,0),ext=frows.reduce((s,f)=>s+f.calls.filter(n=>!local.has(n)).length,0);
  need(raw.length<=1048576&&sigs<=256&&blocks<=2560&&ins<=8192,"all original unit bounds "+pin.name);
  if(isCore)need(frows.length<=65&&blocks<=1000&&ins<=3600&&eq(p.exports,frows.map(f=>f.name)),"all core exports and tighter original packing "+pin.name);
  const actual={name:pin.name,path:"units/"+pin.name+".hepta",source:id(raw),functions:frows.length,signatures:sigs,blocks,instructions:ins,exports:p.exports,imports:Object.fromEntries(p.imports.map(r=>[r.name,r.signature])),complete_defined_function_order:frows.map(f=>f.name)};
  need(eq(actual,plan.unit_roster[i]),"whole plan row fields "+pin.name);
  for(const n of p.exports){if(providers.has(n))throw Error("duplicate global provider "+n);providers.set(n,{module:pin.name,ABI:p.signatures[n]});}
  completeImports[pin.name]=p.imports.map(r=>({name:r.name,ABI:r.signature,complete_header:r.header}));
  metrics.push({name:pin.name,all_call_sites:all,predicted_external_call_sites:ext});
  facts.push({ordinal:i,pin,complete_functions:frows,exports:p.exports,imports:completeImports[pin.name],signatures:sigs,blocks,instructions:ins,all_calls:all,external_calls:ext});
  totalCalls+=all;totalExternal+=ext;totalImports+=p.imports.length;totalDefinitions+=frows.length;
  maxima.source=Math.max(maxima.source,raw.length);maxima.signatures=Math.max(maxima.signatures,sigs);maxima.blocks=Math.max(maxima.blocks,blocks);maxima.instructions=Math.max(maxima.instructions,ins);
  if(isCore){maxima.packing_definitions=Math.max(maxima.packing_definitions,frows.length);maxima.packing_blocks=Math.max(maxima.packing_blocks,blocks);maxima.packing_instructions=Math.max(maxima.packing_instructions,ins);}
 }
 need(core.size===3908&&sourceOrder.length===3908&&new Set(sourceOrder).size===3908&&sourceOrder.every(n=>core.has(n)),"full3908 original aggregate definition population");
 let aggregate="hia-asm.v1 hepta.hia.program.v8 heptatorch_runtime\n"+sourceOrder.map(n=>bodies.get(n)).join("");
 const aggregateIdentity=id(aggregate);need(eq(aggregateIdentity,plan.source),"entire aggregate reassembled from complete64 sources");aggregate=null;bodies.clear();
 if(phase==="old"){
  const good=model.complete_candidate_call_graph.every(r=>{const f=core.get(r.name),c={};for(const n of f.calls)c[n]=(c[n]||0)+1;return f.header===r.header&&eq(f.ABI,r.ABI)&&f.blocks===r.blocks&&f.instructions===r.instructions&&eq(Object.keys(c).sort().map(n=>[n,c[n]]),r.calls);});
  need(good,"every original model complete body header ABI cost and call multiplicity");
 }
 const extNames=new Set(facts[0].exports),ordered=[],done=new Set(),active=new Set();
 function visit(n){if(extNames.has(n))return;if(!core.has(n)||active.has(n))throw Error("missing/cyclic DFS "+n);if(done.has(n))return;active.add(n);for(const c of [...new Set(core.get(n).calls)].sort())visit(c);active.delete(n);done.add(n);ordered.push(n);}
 for(const n of sourceOrder)visit(n);
 need(eq(ordered,plan.whole_original_topological_function_order)&&eq(ordered,plan.complete_grouping.whole_original_topological_function_order),"entire deterministic sorted-callee DFS equals both complete plan orders");
 const positions=new Map(ordered.map((n,i)=>[n,i])),moduleRanks=new Map(facts.map((u,i)=>[u.pin.name,i])),assigned=new Map();
 for(const u of facts.slice(1,-1))for(const f of u.complete_functions)assigned.set(f.name,u.ordinal);
 for(const u of facts){
  const name=u.pin.name;
  const allValid=u.imports.every(r=>{const p=providers.get(r.name);return p&&p.module!==name&&eq(p.ABI,r.ABI)&&moduleRanks.get(p.module)<u.ordinal;});
  need(allValid,"all typed imports have earlier exact providers "+name);
  deps[name]=[...new Set(u.imports.map(r=>providers.get(r.name).module))].sort();
  if(u.ordinal>0&&u.ordinal<63){const names=u.complete_functions.map(f=>f.name);need(eq(names,[...names].sort((a,b)=>positions.get(a)-positions.get(b)))&&eq(names,plan.complete_grouping.complete_groups[u.ordinal-1]),"complete group original DFS order "+name);need(u.complete_functions.every(f=>f.calls.every(c=>extNames.has(c)||assigned.get(c)<=u.ordinal)),"original assigned callee preceding-group predicate "+name);}
 }
 need(eq(deps,plan.module_dependencies)&&eq(metrics,plan.complete_unit_call_metrics),"entire dependency graph and every unit call metric equal plan");
 const layers=[],resolved=new Set();while(resolved.size<64){const ready=facts.map(u=>u.pin.name).filter(n=>!resolved.has(n)&&deps[n].every(d=>resolved.has(d)));need(ready.length>0,"original acyclic graph round "+layers.length);layers.push(ready);for(const n of ready)resolved.add(n);}
 need(totalCalls===(phase==="old"?43583:43561)&&totalExternal===(phase==="old"?32732:32729)&&totalExternal<32768&&totalImports===plan.complete_import_declarations_checked&&totalDefinitions===3936&&providers.size===3919,"whole source population and unchanged strict external threshold");
 const result={schema:"heptatorch.main3908-exp.independent-unit-phase.v1",phase,status:"PASS_COMPLETE_SOURCE_PHASE_ONLY",checks:checks.length,complete_checks:checks,complete_read_roster:reads,aggregate:aggregateIdentity,complete_aggregate_definition_order:sourceOrder,complete_DFS:ordered,complete64_units:facts,complete_dependency_graph:deps,complete_acyclic_layers:layers,counts:{core:core.size,defined:totalDefinitions,exports:providers.size,imports:totalImports,calls:totalCalls,external_calls:totalExternal,objects:64},maxima,qualification:"HOLD",actual_native_or_Python:false};
 const raw=JSON.stringify(result)+"\n";if(capture)await capture("phase-"+phase,raw);return result;
}catch(e){const f={schema:"heptatorch.main3908-exp.independent-phase-failure.v1",phase,status:"FAIL_SOURCE_REVIEW",error:{name:e?.name??null,message:e?.message??String(e),stack:e?.stack??null},complete_checks:checks,complete_read_roster:reads,actual_execution:false};if(capture)await capture("failure-"+phase,JSON.stringify(f,null,2)+"\n");throw e;}
}
