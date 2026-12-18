function makeCurrent3391PackedPlan(source, preparation, scoped, identity) {
"use strict";
const need=(ok,message)=>{if(!ok)throw Error("current3391 partition: "+message);};
const canonical=value=>Array.isArray(value)?value.map(canonical):value&&typeof value==="object"?Object.fromEntries(Object.keys(value).sort().map(key=>[key,canonical(value[key])])):value;
const same=(a,b,message)=>need(JSON.stringify(canonical(a))===JSON.stringify(canonical(b)),message);
const fixedSource={bytes:11117245,sha256:"78c473c0f8fc83999300e5925130d80d4b9c9c5393bb17838b7edad0568c7373"};
same(identity(source),fixedSource,"entire fixed3391 runtime");
const templates=preparation.complete_original_template_sources;
for(const name of ["rng03","owners","portableBuilder","originalPartition"])
  same(identity(templates[name]),preparation.original_template_identities[name],"whole unchanged original template "+name);
const parsed=scoped.parse(source,false),support=scoped.parse(templates.rng03,true),core=parsed.definitions,
  external=new Set(support.exports),ordered=[],done=new Set(),active=new Set();
need(parsed.functions===3391,"entire core population");
need(!support.exports.some(name=>Object.hasOwn(core,name)),"separate exported support names");
function visit(name){
  if(external.has(name))return;
  need(Object.hasOwn(core,name)&&!active.has(name),"missing or cyclic function "+name);
  if(done.has(name))return;
  active.add(name);
  for(const called of [...new Set(parsed.calls[name])].sort())visit(called);
  active.delete(name);done.add(name);ordered.push(name);
}
for(const name of Object.keys(core))visit(name);
const counts=Object.fromEntries(ordered.map(name=>[name,{instructions:(core[name].match(/ = /g)||[]).length,blocks:(core[name].match(/^block /gm)||[]).length}]));
const oldGroups=[];let oldGroup=[],oldInstructions=0,oldBlocks=0;
for(const name of ordered){
  const n=counts[name];
  if(oldGroup.length&&(oldInstructions+n.instructions>3600||oldBlocks+n.blocks>1000||oldGroup.length>=65)){
    oldGroups.push(oldGroup);oldGroup=[];oldInstructions=0;oldBlocks=0;
  }
  oldGroup.push(name);oldInstructions+=n.instructions;oldBlocks+=n.blocks;
}
if(oldGroup.length)oldGroups.push(oldGroup);
const groups=[],usage=[],assigned={};
for(const name of ordered){
  const n=counts[name],called=new Set(parsed.calls[name]),internal=[...called].filter(value=>!external.has(value));
  need(internal.every(value=>Object.hasOwn(assigned,value)),"every callee precedes its caller");
  const minimum=internal.length?Math.max(...internal.map(value=>assigned[value])):0;
  let selected=-1;
  for(let index=minimum;index<groups.length;index++){
    const current=usage[index],local=new Set([...groups[index],name]),allCalled=new Set([...current.calls,...called]);
    const signatures=new Set([...local,...allCalled]).size;
    if(groups[index].length<65&&current.instructions+n.instructions<=3600&&current.blocks+n.blocks<=1000&&signatures<=256){
      selected=index;break;
    }
  }
  if(selected<0){selected=groups.length;groups.push([]);usage.push({instructions:0,blocks:0,calls:new Set()});}
  groups[selected].push(name);usage[selected].instructions+=n.instructions;usage[selected].blocks+=n.blocks;
  for(const calledName of called)usage[selected].calls.add(calledName);
  assigned[name]=selected;
}
need(groups.length+2<=64,"original maximum64 native objects");
for(const [name,index]of Object.entries(assigned))
  need(parsed.calls[name].every(callee=>external.has(callee)||assigned[callee]<=index),"module dependency points to later unit");
const prefix="shared147_3391_v1";
function emit(grouping){
  const units=[{name:"rng03",raw:templates.rng03}];
  for(const [index,names]of grouping.entries()){
    const called=new Set(names.flatMap(name=>parsed.calls[name])),local=new Set(names),declarations=[];
    for(const name of [...called].filter(value=>!local.has(value)).sort()){
      const body=external.has(name)?support.definitions[name]:core[name];
      need(typeof body==="string","every complete imported body");
      const header=body.slice(0,body.indexOf("\n"));
      need(/ entry\(\w+\)$/.test(header),"entire original imported entry suffix");
      declarations.push(header.replace(/ entry\(\w+\)$/," external()")+"\n");
    }
    const name=prefix+"_"+String(index).padStart(2,"0");
    units.push({name,raw:"hia-asm.v1 hepta.hia.program.v8 "+name+"\nexports("+names.join(",")+")\n"+declarations.join("")+names.map(value=>core[value]).join("")});
  }
  units.push({name:"owners",raw:templates.owners});
  return units;
}
const units=emit(groups),oldUnits=emit(oldGroups),modules={},providers={},covered=new Set(),roster=[];
need(oldUnits.length===65&&units.length===62,"original65 versus packed62 exact populations");
for(const unit of units){
  const p=scoped.parse(unit.raw,true);modules[unit.name]=p;
  const row={name:unit.name,path:"units/"+unit.name+".hepta",source:identity(unit.raw),functions:p.functions,
    signatures:Object.keys(p.signatures).length,blocks:p.blocks,instructions:p.instructions,exports:p.exports,imports:p.imports,
    complete_defined_function_order:Object.keys(p.definitions)};
  need(row.source.bytes<=1048576&&row.signatures<=256&&row.blocks<=2560&&row.instructions<=8192,"all original unit limits");
  if(unit.name!=="rng03"&&unit.name!=="owners"){
    same([...p.exports].sort(),Object.keys(p.definitions).sort(),"all core unit exports");
    need(row.functions<=65&&row.instructions<=3600&&row.blocks<=1000,"unchanged original packing thresholds");
    for(const [name,body]of Object.entries(p.definitions)){
      need(!covered.has(name)&&core[name]===body,"every whole core body occurs exactly once");
      same(p.signatures[name],parsed.signatures[name],"entire unchanged local function ABI");
      covered.add(name);
    }
  }else need(unit.raw===templates[unit.name],"entire original support unchanged");
  for(const name of p.exports){
    need(!Object.hasOwn(providers,name),"unique global export "+name);
    providers[name]={module:unit.name,signature:p.signatures[name]};
  }
  roster.push(row);
}
same([...covered].sort(),Object.keys(core).sort(),"entire core covered");
const deps={};let completeImportCount=0;
for(const row of roster){
  const used=new Set();
  for(const [name,signature]of Object.entries(row.imports)){
    need(Object.hasOwn(providers,name)&&providers[name].module!==row.name,"separate complete import provider "+name);
    same(signature,providers[name].signature,"exact parameter/result/effect import ABI "+name);
    used.add(providers[name].module);completeImportCount++;
  }
  deps[row.name]=[...used].sort();
}
const resolved=new Set(),layers=[];
while(resolved.size<units.length){
  const ready=Object.keys(deps).filter(name=>!resolved.has(name)&&deps[name].every(dep=>resolved.has(dep))).sort();
  need(ready.length>0,"whole module DAG");layers.push(ready);
  for(const name of ready)resolved.add(name);
}
const manifest={schema:"heptatorch.complete-runtime-source.v1",name:"current3391-shared147-complete-public-v1",
  runtime:{path:"runtime.hepta",sha256:fixedSource.sha256,functions:parsed.functions,blocks:parsed.blocks,instructions:parsed.instructions},
  units:roster.map(row=>({name:row.name,path:row.path,sha256:row.source.sha256}))};
const manifestRaw=JSON.stringify(canonical(manifest),null,2)+"\n";
const limits={source_bytes:1048576,object_bytes:1048576,functions:256,blocks:2560,blocks_per_function:256,instructions:8192,parameters:16,results:3,objects:64,
  link_bytes:8388608,stack_path_bytes:8384512,stack_bytes:8388608,stack_reserve_bytes:4096};
return {units,oldUnits,plan:{
 schema:"heptatorch.current3391.complete-dependency-constrained-partition.v1",
 status:"PASS_COMPLETE_HOSTED_SOURCE_PARTITION_ONLY",source:fixedSource,prefix,
 manifest,manifest_raw:manifestRaw,manifest_identity:identity(manifestRaw),unit_roster:roster,
 complete_function_count:parsed.functions,total_native_defined_functions:roster.reduce((n,row)=>n+row.functions,0),
 global_exports:Object.keys(providers).length,complete_import_declarations_checked:completeImportCount,
 module_dependencies:deps,module_dependency_layers:layers,units_planned:units.length,
 all_core_bodies_matched:true,all_original_core_function_ABIs_preserved:true,
 whole_original_support_units_unchanged:true,support_helpers_appended_to_core:false,
 whole_original_topological_function_order:ordered,
 original_contiguous_grouping:{units:oldUnits.length,complete_groups:oldGroups,
   complete_unit_identities:oldUnits.map(unit=>({name:unit.name,...identity(unit.raw)})),exceeds_original64_object_limit:true},
 dependency_constrained_first_fit:{complete_groups:groups,assignment:assigned,
   unchanged_group_thresholds:{functions:65,instructions:3600,blocks:1000},
   maximum_core_functions:Math.max(...roster.slice(1,-1).map(row=>row.functions)),
   maximum_core_instructions:Math.max(...roster.slice(1,-1).map(row=>row.instructions)),
   maximum_core_blocks:Math.max(...roster.slice(1,-1).map(row=>row.blocks)),
   maximum_unit_signatures:Math.max(...roster.map(row=>row.signatures)),
   maximum_source_bytes:Math.max(...roster.map(row=>row.source.bytes))},
 unchanged_original_builder_limits:limits,
 original_parser_builder:identity(templates.portableBuilder),original_partitioner:identity(templates.originalPartition),
 Python_executed:false,compiler_executed:false,linker_executed:false,native_executed:false,Torch_executed:false,
 qualification:"HOLD: exact source partition and module ABI only; actual Python and native gates still required."
}};
}
