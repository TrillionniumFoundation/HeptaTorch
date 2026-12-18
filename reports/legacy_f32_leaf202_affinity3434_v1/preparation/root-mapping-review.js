function review3434PartitionMapping(graph,original,candidate,identity){
"use strict";
let checks=0;
const need=(v,m)=>{checks++;if(!v)throw Error("root complete3434 partition: "+m);};
const canon=v=>Array.isArray(v)?v.map(canon):v&&typeof v==="object"?Object.fromEntries(Object.keys(v).sort().map(k=>[k,canon(v[k])])):v;
const same=(a,b,m)=>need(JSON.stringify(canon(a))===JSON.stringify(canon(b)),m);
const fixed={bytes:11274792,sha256:"28d11035a9f15012ff1d03fceda9fecc4394291cfe059d8bbc5e71a676783718"};
same(graph.source,fixed,"whole graph source");same(original.source,fixed,"whole original plan source");
same(candidate.source,fixed,"whole candidate source");
const limits={source_bytes:1048576,object_bytes:1048576,functions:256,blocks:2560,blocks_per_function:256,instructions:8192,parameters:16,results:3,objects:64,link_bytes:8388608,stack_path_bytes:8384512,stack_bytes:8388608,stack_reserve_bytes:4096};
const packing={functions:65,instructions:3600,blocks:1000};
same(graph.original_limits,limits,"graph original hard limits");same(original.unchanged_original_builder_limits,limits,"original hard limits");same(candidate.original_limits,limits,"candidate original hard limits");
same(graph.original_packing_thresholds,packing,"graph original packing thresholds");same(candidate.original_packing_thresholds,packing,"candidate original packing thresholds");
need(graph.complete_function_facts.length===3462&&original.unit_roster.length===62,"whole graph and original unit populations");
const byKey=new Map(),core=new Map(),units=new Map(),providers=new Map(),originalIndex=new Map(),originalAssignment=new Map();
for(const [i,u]of original.unit_roster.entries()){
 need(!units.has(u.name),"unique original unit "+u.name);units.set(u.name,u);originalIndex.set(u.name,i-1);
 for(const name of u.exports){need(!providers.has(name),"unique exported provider "+name);providers.set(name,u.name);}
 for(const name of u.complete_defined_function_order){const origin=u.name==="rng03"||u.name==="owners"?u.name:"core";const key=origin+"/"+name;need(!originalAssignment.has(key),"unique original complete function "+key);originalAssignment.set(key,u.name);}
}
const header=/^fn ([A-Za-z_][A-Za-z_0-9]*)\(([^)]*)\) -> \(([^)]*)\) effects\(([^)]*)\) entry\([A-Za-z_][A-Za-z_0-9]*\)$/;
for(const f of graph.complete_function_facts){
 need(f.key===f.origin+"/"+f.name&&!byKey.has(f.key),"unique qualified function "+f.key);byKey.set(f.key,f);
 need(["core","rng03","owners"].includes(f.origin),"original module origin");
 need(originalAssignment.get(f.key)===f.original_unit,"original membership "+f.key);
 need(Number.isSafeInteger(f.source.bytes)&&f.source.bytes>0&&/^[0-9a-f]{64}$/.test(f.source.sha256),"whole body identity "+f.key);
 for(const k of ["assignments","blocks","maximum_block_parameters","call_sites","local_call_sites","external_call_sites"])need(Number.isSafeInteger(f[k])&&f[k]>=0,"integer complete function cost "+f.key+"/"+k);
 need(f.blocks>=1&&f.blocks<=limits.blocks_per_function&&f.maximum_block_parameters<=limits.parameters,"original per-function bounds "+f.key);
 const m=header.exec(f.header);need(!!m&&m[1]===f.name,"complete original header "+f.key);
 const params=m[2]?m[2].split(","):[],returns=m[3]?m[3].split(","):[],effects=m[4]?m[4].split(","):[];
 need(params.every(x=>/^[A-Za-z_][A-Za-z_0-9]*:[A-Za-z_][A-Za-z_0-9]*$/.test(x))&&new Set(effects).size===effects.length,"original header components "+f.key);
 same([params.map(x=>x.split(":")[1]),returns,effects.slice().sort()],f.abi,"exact entire ABI "+f.key);
 need(params.length<=limits.parameters&&returns.length<=limits.results,"original ABI limits "+f.key);
 if(f.origin==="core"){need(!core.has(f.name),"unique complete core function");core.set(f.name,f);}
}
need(byKey.size===originalAssignment.size&&core.size===3434,"all original functions present exactly once");
const sourceOrder=graph.complete_original_source_order,topo=graph.complete_original_topological_order;
need(sourceOrder.length===3434&&new Set(sourceOrder).size===3434&&sourceOrder.every(n=>core.has(n)),"complete source order bijection");
same(topo,original.whole_original_topological_function_order,"complete original topological order");
need(topo.length===3434&&new Set(topo).size===3434&&topo.every(n=>core.has(n)),"complete topology bijection");
let offset=identity(graph.source_header).bytes;for(const n of sourceOrder){const f=core.get(n);need(f.source_offset===offset,"contiguous complete body offset "+n);offset+=f.source.bytes;}need(offset===fixed.bytes,"all source bytes accounted to exact EOF");
const rank=new Map(topo.map((n,i)=>[n,i]));
let calls=0,oldLocal=0,oldExternal=0;
for(const f of byKey.values()){
 const names={},unit=units.get(f.original_unit);let local=0,external=0,count=0;
 for(const [target,multiplicity]of Object.entries(f.complete_resolved_callee_multiset)){
  const t=byKey.get(target);need(!!t&&Number.isSafeInteger(multiplicity)&&multiplicity>0,"complete resolved call multiplicity "+f.key+" -> "+target);
  const expectedLocal=unit.complete_defined_function_order.includes(t.name);
  const expectedOrigin=expectedLocal?f.origin:providers.get(t.name)==="rng03"?"rng03":providers.get(t.name)==="owners"?"owners":"core";
  need(t.key===expectedOrigin+"/"+t.name,"private/global binding preserved "+f.key+" -> "+target);
  if(expectedLocal){need(t.original_unit===f.original_unit,"original local target");local+=multiplicity;}
  else{need(providers.get(t.name)===t.original_unit&&Object.hasOwn(unit.imports,t.name),"original whole external provider");same(unit.imports[t.name],t.abi,"original imported complete ABI");external+=multiplicity;}
  if(f.origin==="core"&&t.origin==="core")need(rank.get(t.name)<rank.get(f.name),"complete core function DAG");
  need(originalIndex.get(t.original_unit)<=originalIndex.get(f.original_unit),"original module DAG");
  names[t.name]=(names[t.name]||0)+multiplicity;count+=multiplicity;
 }
 same(names,f.complete_callee_name_multiset,"complete named call multiset "+f.key);
 need(count===f.call_sites&&local===f.local_call_sites&&external===f.external_call_sites,"complete original function call costs "+f.key);
 calls+=count;oldLocal+=local;oldExternal+=external;
}
need(calls===38626&&oldLocal===5397&&oldExternal===33229,"full original call count independently recomputed");
same([calls,oldLocal,oldExternal],[graph.total_call_sites,graph.total_local_call_sites,graph.total_external_call_sites],"graph complete call totals");
const groups=candidate.complete_groups;
need(Array.isArray(groups)&&groups.length===60&&candidate.core_units===60&&candidate.total_units===62,"candidate exact original object population");
const unitNames=original.unit_roster.filter(u=>!["rng03","owners"].includes(u.name)).map(u=>u.name),assignment=new Map();
for(const [i,names]of groups.entries()){
 need(Array.isArray(names)&&names.length>0&&names.length<=packing.functions,"nonempty bounded group "+i);let previous=-1;
 for(const n of names){need(core.has(n)&&!assignment.has(n),"complete candidate membership "+n);need(rank.get(n)>previous,"original whole topological order inside group "+i);previous=rank.get(n);assignment.set(n,i);}
}
need(assignment.size===3434&&Object.keys(candidate.complete_assignment).length===3434,"candidate complete assignment bijection");
for(const [n,i]of assignment)need(candidate.complete_assignment[n]===i,"candidate map matches whole group "+n);
const groupOf=f=>f.origin==="rng03"?-1:f.origin==="owners"?60:assignment.get(f.name);
const rows=[];let external=0,local=0;
for(const f of byKey.values())for(const [key,n]of Object.entries(f.complete_resolved_callee_multiset)){const t=byKey.get(key),a=groupOf(f),b=groupOf(t);need(b<=a,"complete candidate module DAG");if(a===b)local+=n;else external+=n;}
need(local+external===calls,"all calls retained after grouping");
for(const [i,names]of groups.entries()){
 const members=names.map(n=>core.get(n)),imports=new Map();let blocks=0,instructions=0,bodyBytes=0;
 for(const f of members){blocks+=f.blocks;instructions+=f.assignments;bodyBytes+=f.source.bytes;for(const key of Object.keys(f.complete_resolved_callee_multiset)){const t=byKey.get(key);if(groupOf(t)!==i){need(!imports.has(t.name)||imports.get(t.name).key===t.key,"unambiguous candidate import");imports.set(t.name,t);}}}
 const preamble="hia-asm.v1 hepta.hia.program.v8 "+unitNames[i]+"\nexports("+names.join(",")+")\n";
 const importedHeaders=[...imports.keys()].sort().map(n=>imports.get(n).header.replace(/ entry\([A-Za-z_][A-Za-z_0-9]*\)$/," external()")+"\n").join("");
 const sourceBytes=identity(preamble+importedHeaders).bytes+bodyBytes,signatures=members.length+imports.size;
 need(blocks<=packing.blocks&&instructions<=packing.instructions,"unchanged packing cost bounds "+i);
 need(signatures<=limits.functions&&blocks<=limits.blocks&&instructions<=limits.instructions&&sourceBytes<=limits.source_bytes,"unchanged hard source bounds "+i);
 rows.push({name:unitNames[i],functions:members.length,blocks,instructions,signatures,source_bytes:sourceBytes});
}
same(rows,candidate.complete_unit_metrics,"all independently recomputed candidate unit metrics");
need(candidate.original_external_call_sites===oldExternal&&candidate.total_call_sites===calls&&candidate.predicted_external_call_sites===external&&candidate.predicted_local_call_sites===local,"all candidate call count claims");
need(candidate.source_call_site_limit_comparison===32768&&candidate.margin_against_source_call_site_limit===32768-external&&external<32768,"original unchanged relocation cap used only for static source prediction");
same(candidate.complete_unchanged_support_units,["rng03","owners"],"complete unchanged support unit declaration");
const changes=sourceOrder.filter(n=>originalIndex.get(core.get(n).original_unit)!==assignment.get(n)).map(n=>({name:n,source:core.get(n).source,old_group:originalIndex.get(core.get(n).original_unit),new_group:assignment.get(n)}));
same(changes,candidate.complete_changed_function_assignments,"complete changed function assignment census");
return {schema:"heptatorch.legacy3434.root-complete-partition-mapping-review.v1",status:"PASS_COMPLETE_SOURCE_GRAPH_AND_PARTITION_MAPPING_ONLY",source:fixed,checks,functions:byKey.size,core_functions:core.size,all_original_source_bytes_accounted:offset,complete_calls:calls,original_external_call_sites:oldExternal,candidate_external_call_sites:external,candidate_local_call_sites:local,static_margin:32768-external,complete_unit_metrics:rows,changed_function_assignments:changes.length,graph_identity:identity(JSON.stringify(graph)),original_plan_identity:identity(JSON.stringify(original)),candidate_identity:identity(JSON.stringify(candidate)),limits,packing,scope:{whole_graph_and_mapping_received:true,body_identity_and_ABI_records_preserved:true,original_body_bytes_rescanned:false,emitted_units_reparsed_in_this_reader:false,native_executed:false,actual_ELF_relocations_received:false,actual_native_qualification:false,full_PyTorch_rewrite_complete:false,qualification:"HOLD actual emitted source and native evidence remain separate"}};
}