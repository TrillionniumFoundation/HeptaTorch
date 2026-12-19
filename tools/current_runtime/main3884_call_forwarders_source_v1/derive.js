function deriveGlobalCallForwarderPlan(input,U){
"use strict";
const N=(b,m)=>{if(!b)throw Error(m);},eq=(a,b)=>JSON.stringify(a)===JSON.stringify(b),lex=(a,b)=>a<b?-1:a>b?1:0;
const fixed={
facts:{bytes:3853553,sha256:"3e283b7b43769bf114bc6eac8c7db5faf0fa3efde36b9aa59763638e317341b5"},
plan:{bytes:2384103,sha256:"c70324e647f063d3f83209339c9b945be3ac49958b815835bc63e73a864ff207"},
config:{bytes:1346,sha256:"612929a70995f43a479452beac1c0476c02b44d48e6ae7d7c2f70e06cff07db2"},
builder:{bytes:18770,sha256:"d5bf98ca77428f406e35b99d12726f90e19d7fd80a1f75c2038c6ac4555b0e20"}
};
for(const k of Object.keys(fixed))N(eq(U.identity(input[k]),fixed[k]),"complete fixed input "+k);
const F=JSON.parse(input.facts),P=JSON.parse(input.plan),C=JSON.parse(input.config),core=F.core,byName=new Map(core.map(x=>[x.name,x]));
N(core.length===3884&&byName.size===3884&&core.every((x,i)=>x.ordinal===i),"whole original ordered core population");
N(eq(F.source,P.source)&&eq(F.source,C.source)&&eq(F.source,{bytes:12706504,sha256:"d6dd286c47414d25e48b042fd69e1fe8ffcb1806d72fe0a1640e119c21b842d6"}),"whole current3884 source");
N(P.total_call_sites===43559&&P.predicted_external_call_sites===40265&&P.units_planned===63,"original actual source prediction");
N(C.allow_local_clones===false&&eq(C.packing_limits,{blocks:1000,functions:65,instructions:3600})&&C.source_call_prediction_cap===32768,"unchanged original numeric and no-local-clone rules");
N(input.builder.includes('require(set(unit["exports"]) == unit["definitions"].keys(), "core unit must export all its functions")')&&input.builder.includes('require(function not in core, "core function defined in two units: " + function)')&&input.builder.includes('require(runtime["definitions"].get(function) == body, "core function differs from runtime: " + function)'),"entire original core export, uniqueness and exact body gates retained");
const oldGroups=P.unit_roster.slice(1,-1).map(u=>u.complete_defined_function_order.slice());
N(oldGroups.length===61&&oldGroups.flat().length===3884&&new Set(oldGroups.flat()).size===3884,"complete original61 grouping");
const oldProvider=new Map();oldGroups.forEach((a,i)=>a.forEach(n=>{N(byName.has(n),"known original group member");oldProvider.set(n,i);}));
const indegree=new Map(core.map(x=>[x.name,0]));
for(const fn of core)for(const[c,n]of fn.calls){N(Number.isSafeInteger(n)&&n>0,"positive multiplicity");if(indegree.has(c))indegree.set(c,indegree.get(c)+n);}
const ownerImports=Object.keys(P.unit_roster.at(-1).imports);
const ownerImportsSet=new Set(ownerImports);
const owner=new Map(core.map(x=>[x.name,ownerImportsSet.has(x.name)]));
N(ownerImports.length===21,"original21 Owner imports");
const eligible=P.unit_roster.slice(1,-1).map((u,i)=>{
 const rows=u.complete_defined_function_order.map(n=>byName.get(n));
 const sites=rows.reduce((s,r)=>s+(r.calls.find(c=>c[0]==="getw")?.[1]||0),0);
 const sinks=rows.filter(r=>indegree.get(r.name)===0&&!owner.get(r.name)).sort((a,b)=>a.instructions-b.instructions||a.blocks-b.blocks||lex(a.name,b.name));
 const needsMove=u.functions===65;
 return{i,sites,needsMove,sink:needsMove?sinks[0]:null,unit:u};
}).filter(r=>r.sites>0&&r.i!==oldProvider.get("getw")&&(!r.needsMove||r.sink)&&r.unit.instructions+1-(r.sink?.instructions||0)<=3600&&r.unit.blocks+1-(r.sink?.blocks||0)<=1000).sort((a,b)=>b.sites-a.sites||a.i-b.i);
N(eligible.length>=23,"enough source-bound candidate units");
const chosen=eligible.slice(0,23),groups=oldGroups.map(a=>a.slice()),moved=[];
for(const r of chosen)if(r.sink){
 N(indegree.get(r.sink.name)===0&&!owner.get(r.sink.name),"moved original has no original core or Owner incoming edge");
 groups[r.i]=groups[r.i].filter(n=>n!==r.sink.name);
 moved.push({name:r.sink.name,from:r.i,to:61,complete_original_fact:r.sink,core_incoming_calls:0,Owner_imported:false});
}
groups.push(moved.map(x=>x.name));
N(moved.length===22,"exact22 moved original definitions");
const locations=new Map();groups.forEach((a,i)=>a.forEach(n=>locations.set(n,i)));
const aliasGroups=new Set(chosen.map(x=>x.i));
if(groups[61].some(n=>byName.get(n).calls.some(c=>c[0]==="getw")))aliasGroups.add(61);
const getw=byName.get("getw");
N(getw.header==="fn getw(v0:mutbuf,v1:u64) -> (u64) effects(read,write,trap) entry(b0)\n","complete original getw ABI header");
N(eq(getw.ABI,[["mutbuf","u64"],["u64"],["read","trap","write"]]),"whole getw ABI");
const aliases=Array.from(aliasGroups).sort((a,b)=>a-b).map(i=>{
 const name="main3884calls_getw_"+String(i).padStart(2,"0");
 N(!byName.has(name)&&!F.support.some(s=>s.definitions.some(d=>d.name===name)),"fresh explicit source function");
 const header=getw.header.replace("fn getw(","fn "+name+"(");
 const complete_source=header+'block b0(v0:mutbuf,v1:u64)\n  v2:u64 = call(v0,v1) {"function":"getw"}\n  ret(v2)\nend\n';
 return{group:i,name,header,ABI:getw.ABI,complete_source,source:U.identity(complete_source),instructions:1,blocks:1,calls:[["getw",1]],call_sites:1};
});
N(aliases.length===24,"exact24 explicit source forwarding functions");
const am=new Map(aliases.map(x=>[x.group,x.name])),rewrites=[],graph=[];
for(const fn of core){
 const location=locations.get(fn.name),alias=am.get(location),count=fn.calls.find(c=>c[0]==="getw")?.[1]||0;
 const calls=fn.calls.map(([c,n])=>[c==="getw"&&alias?alias:c,n]).sort((a,b)=>lex(a[0],b[0]));
 if(alias&&count)rewrites.push({name:fn.name,original_ordinal:fn.ordinal,group:location,callee_before:"getw",callee_after:alias,exact_call_sites:count,complete_original_body:fn.body,unchanged_ABI:fn.ABI,unchanged_blocks:fn.blocks,unchanged_instructions:fn.instructions});
 graph.push({name:fn.name,original_ordinal:fn.ordinal,group:location,header:fn.header,ABI:fn.ABI,blocks:fn.blocks,instructions:fn.instructions,calls,call_sites:fn.call_sites});
}
for(const a of aliases){groups[a.group].unshift(a.name);graph.push({name:a.name,original_ordinal:null,group:a.group,header:a.header,ABI:a.ABI,blocks:1,instructions:1,calls:a.calls,call_sites:1});}
const gm=new Map(graph.map(r=>[r.name,r])),providers=new Map();groups.forEach((a,i)=>a.forEach(n=>providers.set(n,i)));
const rngExports=new Set(F.support.find(s=>s.name==="rng03").exports),done=new Set(),active=new Set(),topology=[];
function visit(n){if(rngExports.has(n))return;N(gm.has(n)&&!active.has(n),"complete missing/cyclic candidate callee "+n);if(done.has(n))return;active.add(n);for(const[c]of gm.get(n).calls)visit(c);active.delete(n);done.add(n);topology.push(n);}
for(const r of graph)visit(r.name);
N(done.size===3908,"complete3908-function candidate DAG");
const positions=new Map(topology.map((n,i)=>[n,i]));for(const a of groups)a.sort((x,y)=>positions.get(x)-positions.get(y));
let all=0,external=0;const metrics=[];
for(let i=0;i<groups.length;i++){
 const names=groups[i],defs=new Set(names),rows=names.map(n=>gm.get(n)),calls=rows.flatMap(x=>x.calls),called=new Set(calls.map(x=>x[0]));
 const imports=Array.from(called).filter(n=>!defs.has(n)).sort(lex);
 const deps=Array.from(new Set(imports.map(n=>rngExports.has(n)?-1:providers.get(n)))).sort((a,b)=>a-b);
 N(deps.every(d=>Number.isSafeInteger(d)&&d<i),"every module import points to earlier provider "+i);
 const row={group:i,functions:names.length,blocks:rows.reduce((s,r)=>s+r.blocks,0),instructions:rows.reduce((s,r)=>s+r.instructions,0),signatures:new Set([...names,...called]).size,all_calls:calls.reduce((s,c)=>s+c[1],0),external_calls:calls.reduce((s,[c,n])=>s+(!defs.has(c)?n:0),0),imports,dependencies:deps,complete_defined_function_order:names};
 for(const[k,cap]of Object.entries(C.packing_limits))N(row[k]<=cap,"unchanged packing bound "+i+"/"+k);
 N(row.signatures<=C.hard_limits.functions,"unchanged signature bound "+i);
 all+=row.all_calls;external+=row.external_calls;metrics.push(row);
}
const supports=F.support.map(s=>{const defs=new Set(s.definitions.map(x=>x.name)),calls=s.definitions.flatMap(x=>x.calls);const a=calls.reduce((sum,c)=>sum+c[1],0),e=calls.reduce((sum,[c,n])=>sum+(!defs.has(c)?n:0),0);all+=a;external+=e;return{name:s.name,source:s.source,functions:s.functions,all_calls:a,external_calls:e,imports:s.imports,exports:s.exports};});
N(all===43583&&external===32732&&external<32768,"whole predicted source calls and unchanged strict cap");
N(groups.length+2===64&&groups.length+2<=C.hard_limits.objects,"unchanged original64-object limit");
N(graph.reduce((s,x)=>s+x.instructions,0)===178732&&graph.reduce((s,x)=>s+x.blocks,0)===42392,"only24 real call assignments and24 blocks added");
N(rewrites.every(r=>r.name!=="getw"),"original getw definition itself untouched");
return{
 schema:"heptatorch.main3884.explicit-call-forwarder-plan.v1",status:"PASS_SOURCE_FACT_MODEL_ONLY",
 complete_input_identities:fixed,parent_source:F.source,parent_prediction:{all_calls:43559,external_calls:40265,strict_accepted:false},
 candidate:{core_functions:3908,scoped_definitions:3936,global_exports:3919,core_blocks:42392,core_instructions:178732,all_calls:all,external_calls:external,strict_cap:32768,strict_accepted:true,units:64,core_units:62},
 selected_original_groups:chosen.map(x=>({group:x.i,original_getw_calls:x.sites,moved_original:x.sink?.name??null})),
 complete_moved_originals:moved,complete_forwarders:aliases,complete_call_name_edits:rewrites,
 complete_candidate_call_graph:graph,complete_groups:groups,whole_candidate_topological_function_order:topology,
 complete_group_metrics:metrics,whole_original_support_facts:supports,
 unchanged_hard_limits:C.hard_limits,unchanged_packing_limits:C.packing_limits,
 original_builder_changed:false,private_core_functions_added:0,duplicated_core_definitions:0,emitter_local_clones:false,
 source_call_sites_added:24,dynamic_overhead:"Every redirected getw invocation executes one additional ordinary HIA call and return. No new buffer read/write/allocate/check or error interception occurs in the forwarding body.",
 runtime_obligations:["actual object and linked ELF admission","original complete stack-path bound with the extra forwarding frame","same-budget original behavior cases","comparable CPU/resource measurements against the unchanged baseline"],
 actual_source_emitted:false,Python_executed:false,HIA_executed:false,native_executed:false,qualification:"HOLD"
};}