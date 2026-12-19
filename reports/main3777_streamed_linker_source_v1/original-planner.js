function makeDeterministicMainPartition(identity) {
"use strict";
const HARD=Object.freeze({source_bytes:1048576,object_bytes:1048576,functions:256,blocks:2560,blocks_per_function:256,instructions:8192,parameters:16,results:3,objects:64,link_bytes:8388608,stack_path_bytes:8384512,stack_bytes:8388608,stack_reserve_bytes:4096});
const PACK=Object.freeze({functions:65,instructions:3600,blocks:1000});
const need=(ok,message)=>{if(!ok)throw Error("deterministic whole-source packing: "+message);};
const exact=(a,b)=>JSON.stringify(a)===JSON.stringify(b);
const canon=x=>Array.isArray(x)?x.map(canon):x&&typeof x==="object"?Object.fromEntries(Object.keys(x).sort().map(k=>[k,canon(x[k])])):x;
const same=(a,b)=>exact(canon(a),canon(b));
const rawJSON=x=>JSON.stringify(canon(x),null,2)+"\n";
const count=(text,part)=>text.split(part).length-1;
const NAME=/^[A-Za-z_][A-Za-z_0-9]*$/;
function prepare(facts,config){
 need(facts&&facts.schema==="heptatorch.complete-module-qualified-call-cost-facts.v1","explicit complete fact schema");
 need(config&&same(config.hard_limits,HARD)&&same(config.packing_limits,PACK),"all original hard and packing limits unchanged");
 need(config.allow_local_clones===false,"current implementation accepts no local duplication");
 need(same(facts.source,config.source)&&facts.core.length===config.core_functions,"whole exact source and complete function population");
 need(NAME.test(config.prefix)&&typeof config.profile==="string"&&config.profile.length>0,"normalized module prefix and explicit profile");
 need(Array.isArray(facts.support)&&facts.support.length===2&&facts.support[0].name==="rng03"&&facts.support[1].name==="owners","two original independent support modules in order");
 need(Number.isInteger(config.max_improvements)&&config.max_improvements>=0&&config.max_improvements<=4096,"bounded explicit optimizer work limit");
 need(Number.isInteger(config.max_swap_candidates_per_unit)&&config.max_swap_candidates_per_unit>=0&&config.max_swap_candidates_per_unit<=65,"bounded explicit swap candidate population");
 const core=new Map(),supportProviders=new Map(),allRows=[];
 function row(r,index,module){
  need(r&&NAME.test(r.name)&&Number.isInteger(r.body.bytes)&&r.body.bytes>0&&/^[0-9a-f]{64}$/.test(r.body.sha256),"complete body pin "+module+"::"+r?.name);
  need(typeof r.header==="string"&&/^[\x00-\x7f]*$/.test(r.header)&&r.header.startsWith("fn "+r.name+"(")&&r.header.endsWith("\n")&&count(r.header,"\n")===1&&/ entry\([A-Za-z_][A-Za-z_0-9]*\)\n$/.test(r.header),"whole direct header "+r.name);
  need(Array.isArray(r.ABI)&&r.ABI.length===3&&r.ABI.every(Array.isArray)&&r.ABI[0].length<=HARD.parameters&&r.ABI[1].length<=HARD.results,"complete bounded ABI "+r.name);
  need(Number.isSafeInteger(r.instructions)&&r.instructions>=0&&Number.isSafeInteger(r.blocks)&&r.blocks>=1&&r.blocks<=HARD.blocks_per_function,"complete function costs "+r.name);
  need(Array.isArray(r.calls),"complete callee multiplicities "+r.name);
  const targets=new Map();for(const c of r.calls){need(Array.isArray(c)&&c.length===2&&NAME.test(c[0])&&!targets.has(c[0])&&Number.isSafeInteger(c[1])&&c[1]>0,"unique positive callee count "+r.name);targets.set(c[0],c[1]);}
  need([...targets.values()].reduce((n,x)=>n+x,0)===r.call_sites,"every call occurrence counted "+r.name);
  const h=/^fn ([A-Za-z_][A-Za-z_0-9]*)\(([^\n]*)\) -> \(([^\n]*)\) effects\(([^\n]*)\) entry\([A-Za-z_][A-Za-z_0-9]*\)\n$/.exec(r.header);
  need(h&&h[1]===r.name,"complete header grammar "+r.name);
  const args=h[2]?h[2].split(","):[],results=h[3]?h[3].split(","):[],effects=h[4]?h[4].split(","):[];
  need(args.every(x=>/^[A-Za-z_][A-Za-z_0-9]*:[A-Za-z_][A-Za-z_0-9]*$/.test(x))&&new Set(effects).size===effects.length,"exact header parameter/effect spelling "+r.name);
  need(same([args.map(x=>x.split(":")[1]),results,[...effects].sort()],r.ABI),"header and full supplied ABI equal "+r.name);
  const value={...r,index,module,targets};allRows.push(value);return value;
 }
 for(const [i,r]of facts.core.entries()){need(r.ordinal===i&&!core.has(r.name),"full original source order once");core.set(r.name,row(r,i,"core"));}
 const support=[];
 for(const s of facts.support){
  need(same(s.source,config.support[s.name]),"whole fixed support "+s.name);
  const definitions=new Map();for(const [i,r]of s.definitions.entries()){need(!definitions.has(r.name),"module-local support uniqueness");definitions.set(r.name,row(r,i,s.name));}
  need(s.definitions.length===s.functions&&same(s.definitions.map(x=>x.name),s.complete_defined_function_order),"whole support definition order");
  need(Array.isArray(s.exports)&&new Set(s.exports).size===s.exports.length&&s.exports.every(n=>definitions.has(n)),"whole support export set");
  for(const n of s.exports){need(!core.has(n)&&!supportProviders.has(n),"unique global exported provider "+n);supportProviders.set(n,{module:s.name,row:definitions.get(n)});}
  support.push({...s,definitions});
 }
 need(support[0].exports.every(n=>supportProviders.get(n).module==="rng03"),"rng exported providers fixed");
 const incoming=new Map([...core].map(([n])=>[n,new Map()]));
 for(const [n,r]of core)for(const [target,m]of r.targets){need(core.has(target)||supportProviders.has(target)&&supportProviders.get(target).module==="rng03","every aggregate callee has original core or RNG provider "+n+" -> "+target);if(core.has(target))incoming.get(target).set(n,m);}

 const done=new Set(),active=new Set(),ordered=[];
 for(const root of core.keys()){
  if(done.has(root))continue;
  const stack=[{name:root,entered:false}];
  while(stack.length){
   const f=stack.at(-1);
   if(!f.entered){need(!active.has(f.name),"acyclic complete source calls");active.add(f.name);f.entered=true;f.targets=[...core.get(f.name).targets.keys()].filter(n=>core.has(n)).sort();f.next=0;}
   if(f.next<f.targets.length){const target=f.targets[f.next++];if(done.has(target))continue;need(!active.has(target),"acyclic direct call target");stack.push({name:target,entered:false});}
   else{active.delete(f.name);done.add(f.name);ordered.push(f.name);stack.pop();}
  }
 }
 need(ordered.length===core.size,"complete canonical topological order");
 const position=new Map(ordered.map((n,i)=>[n,i]));
 let supportExternal=0,supportCalls=0,supportInstructions=0,supportBlocks=0;
 for(const s of support){
  need(s.source.bytes<=HARD.source_bytes&&s.functions+Object.keys(s.imports).length<=HARD.functions&&s.blocks<=HARD.blocks&&s.instructions<=HARD.instructions,"all original support source limits "+s.name);
  need(s.instructions===[...s.definitions.values()].reduce((n,r)=>n+r.instructions,0)&&s.blocks===[...s.definitions.values()].reduce((n,r)=>n+r.blocks,0),"whole support costs "+s.name);
  supportInstructions+=s.instructions;supportBlocks+=s.blocks;
  for(const [name,ABI]of Object.entries(s.imports)){
   const provider=core.get(name)||supportProviders.get(name)?.row;
   need(provider&&!s.definitions.has(name)&&same(provider.ABI,ABI),"support full imported ABI "+s.name+"::"+name);
  }
  for(const r of s.definitions.values())for(const [target,n]of r.targets){
   supportCalls+=n;need(s.definitions.has(target)||Object.hasOwn(s.imports,target),"declared module-local support call "+s.name+"::"+target);
   if(!s.definitions.has(target))supportExternal+=n;
  }
 }
 function sort(names){return [...names].sort((a,b)=>position.get(a)-position.get(b));}
 function metric(names,index){
  const local=new Set(names),called=new Set(),imports=[];let instructions=0,blocks=0,bodyBytes=0,callSites=0;
  need(local.size===names.length,"unique local function population");
  for(const n of names){const r=core.get(n);need(r,"complete known local function");instructions+=r.instructions;blocks+=r.blocks;bodyBytes+=r.body.bytes;callSites+=r.call_sites;for(const c of r.targets.keys())called.add(c);}
  for(const n of [...called].filter(n=>!local.has(n)).sort()){
   const r=core.get(n)||supportProviders.get(n)?.row;need(r,"known import header");
   imports.push({name:n,ABI:r.ABI,declaration:r.header.replace(/ entry\([A-Za-z_][A-Za-z_0-9]*\)\n$/," external()\n")});
  }
  const module=config.prefix+"_"+String(index).padStart(2,"0");
  const head="hia-asm.v1 hepta.hia.program.v8 "+module+"\nexports("+names.join(",")+")\n";
  const sourceBytes=head.length+bodyBytes+imports.reduce((n,r)=>n+r.declaration.length,0);
  const reasons=[];if(names.length>PACK.functions)reasons.push("packing.functions");if(instructions>PACK.instructions)reasons.push("packing.instructions");if(blocks>PACK.blocks)reasons.push("packing.blocks");
  if(local.size+imports.length>HARD.functions)reasons.push("hard.signatures");
  if(sourceBytes>HARD.source_bytes)reasons.push("hard.source_bytes");
  if(blocks>HARD.blocks)reasons.push("hard.blocks");if(instructions>HARD.instructions)reasons.push("hard.instructions");
  return{module,functions:names.length,instructions,blocks,source_bytes:sourceBytes,signatures:local.size+imports.length,imports,call_sites:callSites,valid:reasons.length===0,reasons};
 }
 function summary(groups,requireLegal=true){
  const assigned=new Map(),metrics=groups.map((g,i)=>metric(g,i)),violations=[];
  for(const [i,g]of groups.entries()){
   if(!g.length)violations.push({kind:"empty_core_group",index:i});
   need(exact(g,sort(g)),"original topological order within each group");
   for(const n of g){need(!assigned.has(n),"every core function assigned once");assigned.set(n,i);}
   for(const reason of metrics[i].reasons)violations.push({kind:reason,index:i,actual:metrics[i]});
  }
  need(assigned.size===core.size,"entire core assigned");
  if(groups.length+support.length>HARD.objects)violations.push({kind:"hard.objects",actual:groups.length+support.length,maximum:HARD.objects});
  let external=supportExternal;
  for(const [n,r]of core)for(const [target,m]of r.targets){
   if(!core.has(target)){external+=m;continue;}
   if(assigned.get(target)>assigned.get(n))violations.push({kind:"later_module_dependency",caller:n,callee:target});
   if(assigned.get(target)!==assigned.get(n))external+=m;
  }
  if(requireLegal)need(violations.length===0,"all grouping/module/source constraints");
  return{assigned,metrics,violations,legal:violations.length===0,predicted_external_call_sites:external,total_call_sites:[...core.values()].reduce((n,r)=>n+r.call_sites,0)+supportCalls,objects:groups.length+support.length};
 }
 for(const [n]of core)need(metric([n],0).valid,"single complete function exceeds unchanged packing or source limit: "+n);
 return{facts,config,core,support,supportProviders,incoming,ordered,position,sort,metric,summary,supportExternal,supportCalls,supportInstructions,supportBlocks};
}

function appendFits(e,name,group,index,base,local,imported){
 const r=e.core.get(name);need(r&&!local.has(name),"new complete append member");
 if(group.length+1>PACK.functions||base.instructions+r.instructions>PACK.instructions||base.blocks+r.blocks>PACK.blocks)return false;
 const declaration=n=>(e.core.get(n)||e.supportProviders.get(n).row).header.replace(/ entry\([A-Za-z_][A-Za-z_0-9]*\)\n$/," external()\n");
 let signatures=base.signatures+(imported.has(name)?0:1);
 let bytes=base.source_bytes+r.body.bytes+name.length+(group.length?1:0);
 if(imported.has(name))bytes-=declaration(name).length;
 for(const n of r.targets.keys())if(n!==name&&!local.has(n)&&!imported.has(n)){signatures++;bytes+=declaration(n).length;}
 return signatures<=HARD.functions&&bytes<=HARD.source_bytes;
}
function firstFit(e){
 const groups=[],usage=[],locals=[],imported=[],assigned=new Map();
 for(const name of e.ordered){
  const dependencies=[...e.core.get(name).targets.keys()].filter(n=>e.core.has(n));
  need(dependencies.every(n=>assigned.has(n)),"first-fit all callees already assigned");
  const first=dependencies.length?Math.max(...dependencies.map(n=>assigned.get(n))):0;
  let chosen=-1;
  for(let index=first;index<groups.length;index++)if(appendFits(e,name,groups[index],index,usage[index],locals[index],imported[index])){chosen=index;break;}
  if(chosen<0){chosen=groups.length;groups.push([]);}
  groups[chosen].push(name);assigned.set(name,chosen);
  usage[chosen]=e.metric(groups[chosen],chosen);need(usage[chosen].valid,"entire selected first-fit group independently recomputed");
  locals[chosen]=new Set(groups[chosen]);imported[chosen]=new Set(usage[chosen].imports.map(r=>r.name));
 }
 return{algorithm:"original-dependency-first-fit",groups:groups.map(e.sort),selection_order:[...e.ordered]};
}
function readyCalleeAffinity(e){
 const left=new Map(),ready=new Set(),assigned=new Map(),groups=[],selection=[];
 for(const [name,row]of e.core){const n=[...row.targets.keys()].filter(t=>e.core.has(t)).length;left.set(name,n);if(!n)ready.add(name);}
 function better(a,b){if(!b)return true;for(let i=0;i<a.length;i++)if(a[i]!==b[i])return a[i]>b[i];return false;}
 while(assigned.size<e.core.size){
  const index=groups.length,group=[];groups.push(group);
  let usage=e.metric(group,index),local=new Set(),imported=new Set();
  for(;;){
   let chosen=null,chosenScore=null;
   for(const name of ready){
    const row=e.core.get(name);
    if(!appendFits(e,name,group,index,usage,local,imported))continue;
    let internal=0,unlocked=0,incoming=0;
    for(const [target,n]of row.targets)if(assigned.get(target)===index)internal+=n;
    for(const [caller,n]of e.incoming.get(name)){
     incoming+=n;
     if(left.get(caller)===1){unlocked+=n;for(const [target,m]of e.core.get(caller).targets)if(assigned.get(target)===index)unlocked+=m;}
    }
    const score=[internal,unlocked,incoming,-e.position.get(name)];
    if(better(score,chosenScore)){chosen=name;chosenScore=score;}
   }
   if(chosen===null)break;
   group.push(chosen);assigned.set(chosen,index);ready.delete(chosen);
   usage=e.metric(group,index);need(usage.valid,"entire selected ready-callee group independently recomputed");
   local=new Set(group);imported=new Set(usage.imports.map(r=>r.name));
   selection.push({name:chosen,group:index,score:chosenScore,ready_after_selection:ready.size});
   for(const caller of e.incoming.get(chosen).keys()){const n=left.get(caller)-1;need(n>=0,"callee readiness count");left.set(caller,n);if(!n)ready.add(caller);}
  }
  need(group.length>0,"no ready whole function fits an empty original-budget group");
 }
 return{algorithm:"deterministic-ready-callee-weighted-affinity",groups:groups.map(e.sort),selection_order:selection};
}
function initialGroupings(e){
 const first=firstFit(e),affinity=readyCalleeAffinity(e);
 const variants=[first,affinity].map(x=>({...x,summary:e.summary(x.groups,false)}));
 const legal=variants.filter(x=>x.summary.legal).sort((a,b)=>a.summary.predicted_external_call_sites-b.summary.predicted_external_call_sites||a.groups.length-b.groups.length||(a.algorithm<b.algorithm?-1:a.algorithm>b.algorithm?1:0));
 const sums=[...e.core.values()].reduce((a,r)=>({functions:a.functions+1,instructions:a.instructions+r.instructions,blocks:a.blocks+r.blocks}),{functions:0,instructions:0,blocks:0});
 const lower={functions:Math.ceil(sums.functions/PACK.functions),instructions:Math.ceil(sums.instructions/PACK.instructions),blocks:Math.ceil(sums.blocks/PACK.blocks)};
 const minimum=Math.max(...Object.values(lower))+e.support.length;
 return{variants,selected:legal[0]||null,total_core_costs:sums,provable_minimum_objects:minimum,lower_bounds:lower,maximum_objects:HARD.objects,provably_exceeds_packing_object_capacity:minimum>HARD.objects};
}

function optimize(e,initial){
 const groups=initial.groups.map(g=>[...g]),start=e.summary(groups),assigned=new Map(start.assigned),ledger=[];
 let cut=start.predicted_external_call_sites,metrics=start.metrics;
 const groupPin=g=>identity(rawJSON(g));
 function validAt(name,index,overrides){
  const where=n=>overrides.has(n)?overrides.get(n):assigned.get(n);
  for(const target of e.core.get(name).targets.keys())if(e.core.has(target)&&where(target)>index)return false;
  for(const caller of e.incoming.get(name).keys())if(where(caller)<index)return false;
  return true;
 }
 function changeGain(overrides){
  const edges=new Map();
  for(const name of overrides.keys()){
   for(const [target,n]of e.core.get(name).targets)if(e.core.has(target))edges.set(name+"\0"+target,[name,target,n]);
   for(const [caller,n]of e.incoming.get(name))edges.set(caller+"\0"+name,[caller,name,n]);
  }
  const where=n=>overrides.has(n)?overrides.get(n):assigned.get(n);let gain=0;
  for(const [caller,target,n]of edges.values())gain+=n*((assigned.get(caller)!==assigned.get(target)?1:0)-(where(caller)!==where(target)?1:0));
  return gain;
 }
 const key=x=>x.kind+"|"+x.names.join("|")+"|"+x.a+"|"+x.b;
 function prefer(next,best){return !best||next.gain>best.gain||next.gain===best.gain&&key(next)<key(best);}
 function feasibleGroups(a,an,b,bn){
  const am=e.metric(an,a),bm=e.metric(bn,b);return am.valid&&bm.valid?{am,bm}:null;
 }
 function considerMove(name,destination,best){
  const source=assigned.get(name);if(source===destination||groups[source].length<=1)return best;
  const r=e.core.get(name),to=metrics[destination];
  if(to.functions+1>PACK.functions||to.instructions+r.instructions>PACK.instructions||to.blocks+r.blocks>PACK.blocks)return best;
  const overrides=new Map([[name,destination]]);
  if(!validAt(name,destination,overrides))return best;
  const gain=changeGain(overrides),candidate={kind:"move",names:[name],a:source,b:destination,gain};
  if(gain<=0||!prefer(candidate,best))return best;
  const an=groups[source].filter(n=>n!==name),bn=e.sort([...groups[destination],name]);
  const fit=feasibleGroups(source,an,destination,bn);if(!fit)return best;
  return{...candidate,an,bn,...fit};
 }
 function bestMove(){
  let best=null;
  for(const name of e.ordered){
   const destinations=new Set();
   for(const n of e.core.get(name).targets.keys())if(e.core.has(n))destinations.add(assigned.get(n));
   for(const n of e.incoming.get(name).keys())destinations.add(assigned.get(n));
   for(const index of [...destinations].sort((a,b)=>a-b))best=considerMove(name,index,best);
  }
  return best;
 }
 function bestSwap(){
  if(e.config.max_swap_candidates_per_unit===0)return null;
  function boundary(name){let value=0;const here=assigned.get(name);for(const [n,w]of e.core.get(name).targets)if(e.core.has(n)&&assigned.get(n)!==here)value+=w;for(const [n,w]of e.incoming.get(name))if(assigned.get(n)!==here)value+=w;return value;}
  const population=groups.map(g=>[...g].sort((a,b)=>boundary(b)-boundary(a)||e.position.get(a)-e.position.get(b)).slice(0,e.config.max_swap_candidates_per_unit));
  let best=null;
  for(let a=0;a<groups.length;a++)for(let b=a+1;b<groups.length;b++)for(const x of population[a])for(const y of population[b]){
   const rx=e.core.get(x),ry=e.core.get(y),ma=metrics[a],mb=metrics[b];
   if(ma.instructions-rx.instructions+ry.instructions>PACK.instructions||mb.instructions-ry.instructions+rx.instructions>PACK.instructions||ma.blocks-rx.blocks+ry.blocks>PACK.blocks||mb.blocks-ry.blocks+rx.blocks>PACK.blocks)continue;
   const overrides=new Map([[x,b],[y,a]]);if(!validAt(x,b,overrides)||!validAt(y,a,overrides))continue;
   const gain=changeGain(overrides),candidate={kind:"swap",names:[x,y],a,b,gain};
   if(gain<=0||!prefer(candidate,best))continue;
   const an=e.sort(groups[a].map(n=>n===x?y:n)),bn=e.sort(groups[b].map(n=>n===y?x:n)),fit=feasibleGroups(a,an,b,bn);
   if(fit)best={...candidate,an,bn,...fit};
  }
  return best;
 }
 let stop="configured-work-limit";
 for(let iteration=0;iteration<e.config.max_improvements;iteration++){
  const change=bestMove()||bestSwap();
  if(!change){stop="no-positive-tested-move-or-bounded-swap";break;}
  const {kind,names,a,b,gain,an,bn,am,bm}=change;
  const step={ordinal:iteration,kind,names,body_pins:names.map(n=>({name:n,...e.core.get(n).body})),
   source_group:a,destination_group:b,
   before_a:groupPin(groups[a]),before_b:groupPin(groups[b]),
   before_positions:names.map(n=>({name:n,group:assigned.get(n),position:groups[assigned.get(n)].indexOf(n)})),
   predicted_external_before:cut,gain};
  groups[a]=an;groups[b]=bn;metrics[a]=am;metrics[b]=bm;
  for(const n of an)assigned.set(n,a);for(const n of bn)assigned.set(n,b);
  cut-=gain;need(cut>=0,"nonnegative complete external call count");
  Object.assign(step,{after_a:groupPin(an),after_b:groupPin(bn),
   after_positions:names.map(n=>({name:n,group:assigned.get(n),position:groups[assigned.get(n)].indexOf(n)})),
   predicted_external_after:cut});
  ledger.push(step);
 }
 const final=e.summary(groups);
 need(final.predicted_external_call_sites===cut&&final.total_call_sites===start.total_call_sites,"fresh final full weighted cut and unchanged whole call population");
 let restored=groups.map(g=>[...g]);
 for(let i=ledger.length-1;i>=0;i--){
  const step=ledger[i],a=step.source_group,b=step.destination_group;
  need(same(groupPin(restored[a]),step.after_a)&&same(groupPin(restored[b]),step.after_b),"whole inverse group inputs "+i);
  if(step.kind==="move"){const n=step.names[0];need(restored[b].includes(n)&&!restored[a].includes(n),"inverse moved whole function");restored[b]=restored[b].filter(x=>x!==n);restored[a]=e.sort([...restored[a],n]);}
  else{const [x,y]=step.names;need(restored[a].includes(y)&&restored[b].includes(x),"inverse swapped whole functions");restored[a]=e.sort(restored[a].map(n=>n===y?x:n));restored[b]=e.sort(restored[b].map(n=>n===x?y:n));}
  need(same(groupPin(restored[a]),step.before_a)&&same(groupPin(restored[b]),step.before_b),"whole inverse group outputs "+i);
 }
 need(exact(restored,initial.groups),"all move/swap stages inverse restore complete initial mapping");
 return{groups,ledger,summary:final,initial_summary:start,stop_reason:stop,whole_mapping_inverse_equal:true,global_optimum_claimed:false};
}

function collectFacts(source,supportSources,scoped,config){
 need(typeof source==="string"&&same(identity(source),config.source),"exact complete source before cost collection");
 const parsed=scoped.parse(source,false),core=[],support=[];
 need(parsed.functions===config.core_functions,"all target core functions parsed");
 function one(name,body,ABI,ordinal){
  const entries=[...body.matchAll(/\{"function"\s*:\s*"([A-Za-z_][A-Za-z_0-9]*)"\}/g)],targets=new Map();
  need(entries.length===count(body," = call("),"every source call occurrence in "+name);
  for(const m of entries)targets.set(m[1],(targets.get(m[1])||0)+1);
  return{name,ordinal,body:identity(body),header:body.slice(0,body.indexOf("\n")+1),ABI,
   instructions:count(body," = "),blocks:(body.match(/^block /gm)||[]).length,
   calls:[...targets].sort((a,b)=>a[0]<b[0]?-1:a[0]>b[0]?1:0),call_sites:entries.length};
 }
 for(const [name,body]of Object.entries(parsed.definitions))core.push(one(name,body,parsed.signatures[name],core.length));
 for(const name of ["rng03","owners"]){
  const raw=supportSources[name];need(typeof raw==="string"&&same(identity(raw),config.support[name]),"whole pinned independent support source "+name);
  const p=scoped.parse(raw,true),definitions=[];
  for(const [n,body]of Object.entries(p.definitions))definitions.push(one(n,body,p.signatures[n],definitions.length));
  support.push({name,source:identity(raw),functions:p.functions,blocks:p.blocks,instructions:p.instructions,
   complete_defined_function_order:definitions.map(r=>r.name),exports:p.exports,imports:p.imports,definitions});
 }
 const facts={schema:"heptatorch.complete-module-qualified-call-cost-facts.v1",source:identity(source),core,
  aggregate:{functions:parsed.functions,blocks:parsed.blocks,instructions:parsed.instructions},support,
  exact_original_scoped_parser:config.original_scoped_parser,complete_body_bytes_preserved:true,
  native_executed:false,actual_ELF_relocation_rows_received:false};
 prepare(facts,config);return facts;
}
function plan(facts,config){
 const e=prepare(facts,config),initial=initialGroupings(e);
 const clean=s=>({objects:s.objects,legal:s.legal,violations:s.violations,
  predicted_external_call_sites:s.predicted_external_call_sites,total_call_sites:s.total_call_sites,
  complete_metrics:s.metrics,assignment:Object.fromEntries(s.assigned)});
 const base={schema:"heptatorch.main-ordinary.complete-deterministic-call-affinity-plan.v1",
  source:facts.source,core_functions:e.core.size,prefix:config.prefix,
  complete_facts_identity:identity(rawJSON(facts)),complete_config:config,
  unchanged_original_builder_limits:HARD,unchanged_original_packing_limits:PACK,
  independent_support_pins:config.support,local_clones_allowed:false,
  whole_original_topological_function_order:e.ordered,
  lower_bounds:initial.lower_bounds,provable_minimum_objects:initial.provable_minimum_objects,
  provably_exceeds_packing_object_capacity:initial.provably_exceeds_packing_object_capacity,
  initial_groupings:initial.variants.map(v=>({algorithm:v.algorithm,complete_groups:v.groups,selection_order:v.selection_order,complete_summary:clean(v.summary)})),
  original_builder_source_check_required:true,actual_object_size_check_required:true,
  actual_ELF_relocation_rows_received:false,actual_stack_budget_check_required:true,
  compiler_executed:false,linker_executed:false,native_executed:false,Torch_executed:false,qualification:"HOLD"};
 if(!initial.selected)return{...base,status:"NO_FEASIBLE_GROUPING_FOUND_WITH_ORIGINAL_THRESHOLDS",
  mathematical_infeasibility_claimed:initial.provably_exceeds_packing_object_capacity,complete_groups:null};
 const result=optimize(e,initial.selected);
 need(config.source_call_prediction_cap===32768,"original unchanged linker relocation prediction threshold");
 const margin=config.source_call_prediction_cap-result.summary.predicted_external_call_sites;
 return{...base,status:margin>0?"PASS_COMPLETE_COST_GRAPH_GROUPING_ONLY":"SOURCE_GROUPING_VALID_RELOCATION_PREDICTION_BOUND_OPEN",
  selected_initial_algorithm:initial.selected.algorithm,complete_groups:result.groups,
  complete_improvement_ledger:result.ledger,whole_mapping_inverse_equal:result.whole_mapping_inverse_equal,
  global_optimum_claimed:false,optimizer_stop_reason:result.stop_reason,
  complete_summary:clean(result.summary),source_prediction_margin_to32768:margin,
  functions_moved_from_selected_initial:result.groups.reduce((n,g,i)=>n+g.filter(x=>!initial.selected.groups[i].includes(x)).length,0),
  core_function_bijection:true,all_core_body_pins_unchanged:true,all_core_ABIs_unchanged:true,
  actual_units_emitted_and_reparsed:false};
}
async function emit(source,supportSources,facts,planned,scoped,onUnit){
 need(typeof onUnit==="function","explicit complete unit sink required");
 const config=planned.complete_config,e=prepare(facts,config);
 need(planned.complete_groups&&same(planned.source,config.source)&&same(identity(source),config.source),"exact source and complete frozen mapping before emission");
 need(same(identity(rawJSON(facts)),planned.complete_facts_identity),"whole facts unchanged");
 const rebuilt=collectFacts(source,supportSources,scoped,config);
 need(same(rebuilt,facts),"all actual body pins, headers, ABI and call multiplicities equal planning inputs");
 const runtime=scoped.parse(source,false),supportParsed={};
 for(const name of ["rng03","owners"])supportParsed[name]=scoped.parse(supportSources[name],true);
 const summary=e.summary(planned.complete_groups),roster=[],providers=new Map(),importsByUnit=new Map(),covered=new Set(),storage=[];
 let totalCalls=0,externalCalls=0,totalDefinitions=0;
 async function one(name,raw,names){
  const p=scoped.parse(raw,true);
  need(identity(raw).bytes<=HARD.source_bytes&&Object.keys(p.signatures).length<=HARD.functions&&p.blocks<=HARD.blocks&&p.instructions<=HARD.instructions,"all original actual emitted unit limits "+name);
  if(names){
   need(exact(Object.keys(p.definitions),names)&&same(p.exports,names),"whole definitions and exports in frozen original topology");
   const measured=e.metric(names,roster.length-1);
   need(identity(raw).bytes===measured.source_bytes&&p.instructions===measured.instructions&&p.blocks===measured.blocks&&Object.keys(p.signatures).length===measured.signatures,"source-byte and whole unit cost predictions exact");
   for(const n of names){need(!covered.has(n)&&p.definitions[n]===runtime.definitions[n],"whole original body occurs once: "+n);need(same(p.signatures[n],runtime.signatures[n]),"whole unchanged local ABI "+n);covered.add(n);}
  }else need(raw===supportSources[name],"whole fixed support bytes unchanged "+name);
  for(const n of p.exports){need(!providers.has(n),"unique global provider "+n);providers.set(n,{name,ABI:p.signatures[n]});}
  importsByUnit.set(name,p.imports);
  for(const body of Object.values(p.definitions)){
   const calls=[...body.matchAll(/\{"function"\s*:\s*"([A-Za-z_][A-Za-z_0-9]*)"\}/g)];
   need(calls.length===count(body," = call("),"whole actual emitted call census");
   totalCalls+=calls.length;externalCalls+=calls.filter(x=>!Object.hasOwn(p.definitions,x[1])).length;
  }
  totalDefinitions+=p.functions;
  const row={name,path:"units/"+name+".hepta",source:identity(raw),functions:p.functions,
   signatures:Object.keys(p.signatures).length,blocks:p.blocks,instructions:p.instructions,
   exports:p.exports,imports:p.imports,complete_defined_function_order:Object.keys(p.definitions)};
  roster.push(row);storage.push(await onUnit(name,raw,row));
 }
 await one("rng03",supportSources.rng03,null);
 for(const [index,names]of planned.complete_groups.entries()){
  const name=config.prefix+"_"+String(index).padStart(2,"0"),metric=e.metric(names,index);
  const declarations=metric.imports.map(x=>x.declaration).join("");
  const raw="hia-asm.v1 hepta.hia.program.v8 "+name+"\nexports("+names.join(",")+")\n"+declarations+names.map(n=>runtime.definitions[n]).join("");
  await one(name,raw,names);
 }
 await one("owners",supportSources.owners,null);
 need(covered.size===e.core.size&&roster.length===summary.objects&&roster.length<=HARD.objects,"complete aggregate and all independent support emitted");
 need(totalCalls===summary.total_call_sites&&externalCalls===summary.predicted_external_call_sites,"fresh all emitted call occurrences equal complete graph prediction");
 const deps={};for(const [unit,imports]of importsByUnit){
  const names=new Set();for(const [n,ABI]of Object.entries(imports)){const provider=providers.get(n);need(provider&&provider.name!==unit&&same(provider.ABI,ABI),"every global import has exact distinct provider "+unit+"::"+n);names.add(provider.name);}
  deps[unit]=[...names].sort();
 }
 const layers=[],resolved=new Set();
 while(resolved.size<roster.length){const ready=Object.keys(deps).filter(n=>!resolved.has(n)&&deps[n].every(d=>resolved.has(d))).sort();need(ready.length>0,"complete emitted module graph acyclic");layers.push(ready);for(const n of ready)resolved.add(n);}
 const manifest={schema:"heptatorch.complete-runtime-source.v1",name:config.profile,
  runtime:{path:"runtime.hepta",sha256:config.source.sha256,functions:runtime.functions,blocks:runtime.blocks,instructions:runtime.instructions},
  units:roster.map(r=>({name:r.name,path:r.path,sha256:r.source.sha256}))};
 return{schema:"heptatorch.main-ordinary.complete-grouping-emission.v1",status:"PASS_COMPLETE_EMISSION_AND_STRICT_REPARSE_ONLY",
  source:config.source,complete_plan_identity:identity(rawJSON(planned)),manifest,manifest_raw:rawJSON(manifest),
  unit_roster:roster,unit_storage_receipts:storage,total_native_defined_functions:totalDefinitions,
  global_exports:providers.size,complete_import_declarations_checked:roster.reduce((n,r)=>n+Object.keys(r.imports).length,0),
  total_call_sites:totalCalls,predicted_external_call_sites:externalCalls,module_dependencies:deps,module_dependency_layers:layers,
  all_core_bodies_matched:true,all_original_core_function_ABIs_preserved:true,whole_original_support_units_unchanged:true,
  whole_original_topological_function_order:e.ordered,actual_units_emitted_and_reparsed:true,
  original_Python_builder_check_sources_executed:false,actual_object_size_check_required:true,
  actual_ELF_relocation_rows_received:false,compiler_executed:false,linker_executed:false,native_executed:false,Torch_executed:false,qualification:"HOLD"};
}
return Object.freeze({prepare,collectFacts,firstFit,readyCalleeAffinity,initialGroupings,optimize,plan,emit,HARD,PACK});
}
