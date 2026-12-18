function makeRetained3215NativePlan(source, preparation, scoped, identity){
 "use strict";
 const need=(v,m)=>{if(!v)throw Error("retained native plan: "+m)},canonical=v=>Array.isArray(v)?v.map(canonical):v&&typeof v==="object"?Object.fromEntries(Object.keys(v).sort().map(k=>[k,canonical(v[k])])):v,same=(a,b,m)=>need(JSON.stringify(canonical(a))===JSON.stringify(canonical(b)),m);
 const spec=preparation.complete_hosted_partition_proposal;
 same(identity(source),spec.candidate,"whole fixed3215 source");
 const parsed=scoped.parse(source,false),rng=preparation.complete_original_template_sources.rng03,owners=preparation.complete_original_template_sources.owners,support=scoped.parse(rng,true),external=new Set(support.exports),core=parsed.definitions,ordered=[],done=new Set(),active=new Set();
 need(parsed.functions===3215,"complete core population");
 function visit(name){
  if(external.has(name))return;
  need(Object.hasOwn(core,name)&&!active.has(name),"missing or cyclic function "+name);
  if(done.has(name))return;
  active.add(name);
  for(const callee of [...new Set(parsed.calls[name])].sort())visit(callee);
  active.delete(name);done.add(name);ordered.push(name);
 }
 for(const name of Object.keys(core))visit(name);
 const groups=[];let group=[],instructions=0,blocks=0;
 for(const name of ordered){
  const body=core[name],ni=(body.match(/ = /g)||[]).length,nb=(body.match(/^block /gm)||[]).length;
  if(group.length&&(instructions+ni>3600||blocks+nb>1000||group.length>=65)){groups.push(group);group=[];instructions=0;blocks=0;}
  group.push(name);instructions+=ni;blocks+=nb;
 }
 if(group.length)groups.push(group);
 const units=[{name:"rng03",raw:rng}];
 for(const [i,names]of groups.entries()){
  const calls=new Set(names.flatMap(n=>parsed.calls[n])),local=new Set(names),declarations=[];
  for(const name of [...calls].filter(n=>!local.has(n)).sort()){
   const body=external.has(name)?support.definitions[name]:core[name];
   need(typeof body==="string","complete imported function "+name);
   const header=body.slice(0,body.indexOf("\n"));
   need(/ entry\(\w+\)$/.test(header),"original imported entry suffix");
   declarations.push(header.replace(/ entry\(\w+\)$/," external()")+"\n");
  }
  const name=spec.partition_prefix+"_"+String(i).padStart(2,"0");
  const raw="hia-asm.v1 hepta.hia.program.v8 "+name+"\nexports("+names.join(",")+")\n"+declarations.join("")+names.map(n=>core[n]).join("");
  units.push({name,raw});
 }
 units.push({name:"owners",raw:owners});
 need(units.length===60&&units.length===spec.units.length,"complete60 original units");
 const modules={},providers={},covered=new Set(),roster=[];
 for(const [i,unit]of units.entries()){
  const p=scoped.parse(unit.raw,true);modules[unit.name]=p;
  const row={name:unit.name,path:"units/"+unit.name+".hepta",source:identity(unit.raw),functions:p.functions,signatures:Object.keys(p.signatures).length,blocks:p.blocks,instructions:p.instructions,exports:p.exports,imports:p.imports};
  same({name:row.name,path:row.path,source:row.source,functions:row.functions,blocks:row.blocks,instructions:row.instructions},spec.units[i],"every entire original proposed unit");
  need(row.source.bytes<=1048576&&row.signatures<=256&&row.blocks<=2560&&row.instructions<=8192,"all original unit bounds");
  if(unit.name!=="rng03"&&unit.name!=="owners"){
   same([...p.exports].sort(),Object.keys(p.definitions).sort(),"all core unit exports");
   for(const [name,body]of Object.entries(p.definitions)){need(!covered.has(name)&&core[name]===body,"every entire core function occurs exactly once");covered.add(name);}
  }
  for(const name of p.exports){need(!Object.hasOwn(providers,name),"unique global export "+name);providers[name]={module:unit.name,signature:p.signatures[name]};}
  roster.push(row);
 }
 same([...covered].sort(),Object.keys(core).sort(),"entire core covered");
 const deps={};
 for(const row of roster){
  const used=new Set();
  for(const [name,signature]of Object.entries(row.imports)){
   need(Object.hasOwn(providers,name)&&providers[name].module!==row.name,"separate complete import provider "+name);
   same(signature,providers[name].signature,"exact parameter/result/effect import ABI");
   used.add(providers[name].module);
  }
  deps[row.name]=[...used].sort();
 }
 const resolved=new Set();
 while(resolved.size<units.length){
  const ready=Object.keys(deps).filter(n=>!resolved.has(n)&&deps[n].every(d=>resolved.has(d)));
  need(ready.length>0,"whole module DAG");
  for(const name of ready)resolved.add(name);
 }
 const manifest={schema:"heptatorch.complete-runtime-source.v1",name:spec.partition_name,runtime:{path:"runtime.hepta",sha256:identity(source).sha256,functions:parsed.functions,blocks:parsed.blocks,instructions:parsed.instructions},units:roster.map(r=>({name:r.name,path:r.path,sha256:r.source.sha256}))};
 const manifestRaw=JSON.stringify(canonical(manifest),null,2)+"\n";
 same(manifest,preparation.complete_original_manifest,"entire frozen original native manifest");
 need(manifestRaw===preparation.complete_original_manifest_bytes,"all original sorted native manifest bytes");
 same(identity(manifestRaw),preparation.manifest_identity,"whole frozen manifest identity");
 const limits={source_bytes:1048576,object_bytes:1048576,functions:256,blocks:2560,blocks_per_function:256,instructions:8192,parameters:16,results:3,objects:64};
 return {units,plan:{status:"PASS_COMPLETE_HOSTED_ORIGINAL_PARTITION_PROPOSAL_ONLY",source:identity(source),manifest,manifest_raw:manifestRaw,manifest_identity:identity(manifestRaw),unit_roster:roster,complete_function_count:parsed.functions,total_native_defined_functions:roster.reduce((n,r)=>n+r.functions,0),global_exports:Object.keys(providers).length,module_dependencies:deps,units_planned:units.length,all_core_bodies_matched:true,module_local_support_preserved:true,core_support_helpers_appended:false,expected_compiler_linker_children_per_cold:61,expected_double_cold_children:122,limits,Python_executed:false,native_executed:false,qualification:"Original Python partition and compiler gates must execute independently; source proposal only.",full_original_parser:{path:"tools/current_runtime/integrated_is_set_to1317_v1/build_portable.py",...identity(preparation.complete_original_template_sources.portableBuilder)},full_original_partitioner:{path:"tools/current_runtime/integrated_is_set_to1317_v1/partition_portable.py",...identity(preparation.complete_original_template_sources.originalPartition)}}};
}