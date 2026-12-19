async function composeGlobalCallForwarderSources(input,U,onFile){
"use strict";
const N=(b,m)=>{if(!b)throw Error(m);},eq=(a,b)=>JSON.stringify(a)===JSON.stringify(b),lex=(a,b)=>a<b?-1:a>b?1:0;
N(typeof onFile==="function","explicit durable file sink");
N(eq(U.identity(input.model_raw),{bytes:2615529,sha256:"13b9922702c47c2ed0a44f8e2058b310a51b1a5459c5a349f218cba82b2bd288"}),"whole frozen derived model");
const model=JSON.parse(input.model_raw),F=JSON.parse(input.facts),P=JSON.parse(input.plan),parent=input.parent,rng=input.rng,owners=input.owners;
N(eq(U.identity(input.facts),model.complete_input_identities.facts)&&eq(U.identity(input.plan),model.complete_input_identities.plan),"whole model input facts and plan");
N(eq(U.identity(parent),model.parent_source),"whole parent source before edit");
N(eq(U.identity(rng),{bytes:23515,sha256:"7c32981c916bc277e16221cce1c3dd2381ce0018642e21b20836d861cf585865"})&&eq(U.identity(owners),{bytes:26483,sha256:"09274f88c68676e369501fbd3883a1799bea857786e6a962dfb8dfb4b177cc19"}),"whole unchanged RNG and Owner");
N(!parent.includes("main3884calls_getw_"),"fresh reserved explicit helper prefix");
const caps=model.unchanged_hard_limits,packing=model.unchanged_packing_limits;
const count=(s,r)=>Array.from(s.matchAll(r)).length;
function parse(raw,unit){
 N(typeof raw==="string"&&/^[\x00-\x7f]*$/.test(raw),"complete ASCII source");
 const first=/^hia-asm.v1 hepta.hia.program.v8 [A-Za-z_][A-Za-z_0-9]*\n/.exec(raw);N(first,"complete source header");
 let at=first[0].length,exports=[];
 if(raw.startsWith("exports(",at)){const end=raw.indexOf(")\n",at);N(end>=0,"complete exports");exports=raw.slice(at+8,end).split(",");N(exports.every(n=>/^[A-Za-z_][A-Za-z_0-9]*$/.test(n))&&new Set(exports).size===exports.length,"unique exports");at=end+2;}
 N(Boolean(exports.length)===unit,"original aggregate/unit envelope");
 const definitions=new Map(),signatures=new Map(),imports=new Map(),positions=new Map(),headers=new Map();
 const H=/fn ([A-Za-z_][A-Za-z_0-9]*)\(([^\n]*)\) -> \(([^\n]*)\) effects\(([^\n]*)\) (external\(\)|entry\([A-Za-z_][A-Za-z_0-9]*\))\n/y;
 while(at<raw.length){
  H.lastIndex=at;const m=H.exec(raw);N(m&&m.index===at,"unparsed source byte "+at);
  const name=m[1],params=m[2]?m[2].split(","):[],results=m[3]?m[3].split(","):[],effects=m[4]?m[4].split(","):[];
  N(params.every(p=>/^[A-Za-z_][A-Za-z_0-9]*:[A-Za-z_][A-Za-z_0-9]*$/.test(p))&&params.length<=caps.parameters&&results.length<=caps.results&&new Set(effects).size===effects.length,"whole original ABI syntax/bounds");
  N(!signatures.has(name),"unique scoped definition/import");
  const abi=[params.map(p=>p.split(":")[1]),results,effects.slice().sort(lex)];signatures.set(name,abi);headers.set(name,m[0]);
  if(m[5]==="external()"){imports.set(name,abi);at=H.lastIndex;continue;}
  const end=raw.indexOf("\nend\n",H.lastIndex);N(end>=0,"complete body end");
  const body=raw.slice(at,end+5),blockHeaders=Array.from(body.matchAll(/^block [A-Za-z_][A-Za-z_0-9]*\(([^\n]*)\)$/gm));
  N(blockHeaders.length>0&&blockHeaders.length<=caps.blocks_per_function&&blockHeaders.every(b=>!b[1]||b[1].split(",").length<=caps.parameters),"original block bounds");
  const callRows=Array.from(body.matchAll(/\{"function"\s*:\s*"([A-Za-z_][A-Za-z_0-9]*)"\}/g));N(callRows.length===count(body,/ = call\(/g),"all calls consumed");
  const mult=new Map();for(const c of callRows)mult.set(c[1],(mult.get(c[1])||0)+1);
  definitions.set(name,{name,body,header:m[0],ABI:abi,instructions:count(body,/ = /g),blocks:blockHeaders.length,calls:Array.from(mult).sort((a,b)=>lex(a[0],b[0])),call_sites:callRows.length});
  positions.set(name,{start:at,end:end+5});at=end+5;
 }
 N(definitions.size>0&&exports.every(n=>definitions.has(n)),"complete local exports");
 if(!unit)N(imports.size===0,"no aggregate imports");
 const summary={functions:definitions.size,signatures:signatures.size,blocks:count(raw,/^block /gm),instructions:count(raw,/ = /g)};
 if(unit){
  for(const[k,v]of [["source_bytes",raw.length],["functions",signatures.size],["blocks",summary.blocks],["instructions",summary.instructions]])N(v<=caps[k],"unit original hard bound "+k);
  for(const fn of definitions.values())N(fn.calls.every(([c])=>signatures.has(c)),"complete declared unit callee "+fn.name);
 }
 return{header:first[0],definitions,signatures,imports,exports,positions,summary};
}
const old=parse(parent,false),rs=parse(rng,true),os=parse(owners,true);
N(old.definitions.size===3884&&eq(Array.from(old.definitions.keys()),F.core.map(f=>f.name)),"original full definition order");
const originalFactBindings=[];
for(const fact of F.core){
 const row=old.definitions.get(fact.name),id=U.identity(row.body);
 N(eq(id,fact.body)&&row.header===fact.header&&eq(row.ABI,fact.ABI)&&row.blocks===fact.blocks&&row.instructions===fact.instructions&&eq(row.calls,fact.calls)&&row.call_sites===fact.call_sites,"every full original body, ABI and metric "+fact.name);
 originalFactBindings.push({name:fact.name,ordinal:fact.ordinal,...old.positions.get(fact.name),source:id});
}
for(const support of F.support){const parsed=support.name==="rng03"?rs:os;N(eq(parsed.exports,support.exports),"whole support exports");for(const fact of support.definitions){const r=parsed.definitions.get(fact.name);N(r&&eq(U.identity(r.body),fact.body)&&eq(r.ABI,fact.ABI)&&eq(r.calls,fact.calls),"complete original support definition "+fact.name);}}
function emit(names,core,prefix,i){
 const defs=new Set(names),called=new Set(names.flatMap(n=>core.get(n).calls.map(c=>c[0]))),declarations=[];
 for(const n of Array.from(called).filter(n=>!defs.has(n)).sort(lex)){
  const row=core.get(n)||rs.definitions.get(n);N(row,"complete provider before emission "+n);
  declarations.push(row.header.replace(/ entry\([A-Za-z_][A-Za-z_0-9]*\)\n$/," external()\n"));
 }
 return "hia-asm.v1 hepta.hia.program.v8 "+prefix+"_"+String(i).padStart(2,"0")+"\nexports("+names.join(",")+")\n"+declarations.join("")+names.map(n=>core.get(n).body).join("");
}
const parentUnitBindings=[];
for(let i=0;i<P.unit_roster.length;i++){
 const row=P.unit_roster[i],raw=i===0?rng:i===P.unit_roster.length-1?owners:emit(row.complete_defined_function_order,old.definitions,P.prefix,i-1);
 N(eq(U.identity(raw),row.source),"all63 original whole emitted units match fixed bytes "+i);
 parentUnitBindings.push({ordinal:i,name:row.name,source:row.source,storage:P.unit_storage_receipts[i],binding:"whole deterministic reconstruction matches frozen full identity"});
}
const rewriteMap=new Map(model.complete_call_name_edits.map(e=>[e.name,e])),newBodies=new Map(),bodyEdits=[],candidateOffsets=[],inversePieces=[];
let offset=old.header.length;
for(const fact of F.core){
 const before=old.definitions.get(fact.name).body,edit=rewriteMap.get(fact.name),coordinates=[];let after=before,coordinateRestored=before,shift=0;
 if(edit){
  N(eq(U.identity(before),edit.complete_original_body),"edit full before-image identity");
  after=before.replace(/\{"function"\s*:\s*"getw"\}/g,(whole,at)=>{
   const prefix=whole.indexOf('"getw"')+1,begin=at+prefix;
   coordinates.push({original_byte_offset:begin,candidate_byte_offset:begin+shift,before:"getw",after:edit.callee_after});
   shift+=edit.callee_after.length-4;
   return whole.slice(0,prefix)+edit.callee_after+whole.slice(prefix+4);
  });
  N(coordinates.length===edit.exact_call_sites,"entire exact callee edit population "+fact.name);
  const literalBack=after.replace(new RegExp('(\\{"function"\\s*:\\s*")'+edit.callee_after+'("\\})',"g"),"$1getw$2");
  N(literalBack===before,"full call-name inverse "+fact.name);
  let cursor=0;const restore=[];
  for(const c of coordinates){N(after.slice(c.candidate_byte_offset,c.candidate_byte_offset+c.after.length)===c.after,"coordinate inverse before-image");restore.push(after.slice(cursor,c.candidate_byte_offset),c.before);cursor=c.candidate_byte_offset+c.after.length;}
  restore.push(after.slice(cursor));coordinateRestored=restore.join("");N(coordinateRestored===before,"full independent coordinate inverse "+fact.name);
  bodyEdits.push({name:fact.name,ordinal:fact.ordinal,group:edit.group,ABI:fact.ABI,original:{...old.positions.get(fact.name),...U.identity(before)},candidate:{start:offset,end:offset+after.length,...U.identity(after)},complete_call_edits:coordinates});
 }
 newBodies.set(fact.name,after);candidateOffsets.push({name:fact.name,start:offset,end:offset+after.length});offset+=after.length;inversePieces.push(coordinateRestored);
}
N(bodyEdits.length===982&&bodyEdits.reduce((s,e)=>s+e.complete_call_edits.length,0)===7571,"complete982 bodies/7571 exact call-name edits");
const originalCandidateEnd=offset,helperOffsets=[];
for(const helper of model.complete_forwarders){
 N(eq(U.identity(helper.complete_source),helper.source)&&!newBodies.has(helper.name),"complete new forwarding body");
 newBodies.set(helper.name,helper.complete_source);helperOffsets.push({name:helper.name,start:offset,end:offset+helper.complete_source.length,source:helper.source,group:helper.group});offset+=helper.complete_source.length;
}
const candidate=old.header+Array.from(newBodies.values()).join(""),candidateId=U.identity(candidate);N(candidate.length===offset,"complete candidate byte range");
const c=parse(candidate,false),cm=new Map(model.complete_candidate_call_graph.map(r=>[r.name,r]));
N(c.definitions.size===3908&&c.summary.blocks===42392&&c.summary.instructions===178732,"whole candidate real source metrics");
for(const [name,row]of c.definitions){const m=cm.get(name);N(m&&row.header===m.header&&eq(row.ABI,m.ABI)&&row.blocks===m.blocks&&row.instructions===m.instructions&&eq(row.calls,m.calls)&&row.call_sites===m.call_sites,"real whole body matches derived complete call graph "+name);}
const helperSet=new Set(model.complete_forwarders.map(h=>h.name));
const globalInverse=candidate.slice(0,originalCandidateEnd).replace(/\{"function"\s*:\s*"(main3884calls_getw_[0-9]{2})"\}/g,(whole,name)=>{N(helperSet.has(name),"only fixed inverse aliases");return whole.replace('"'+name+'"','"getw"');});
N(globalInverse===parent&&eq(U.identity(globalInverse),model.parent_source),"complete whole global inverse");
const coordinateInverse=old.header+inversePieces.join("");N(coordinateInverse===parent&&eq(U.identity(coordinateInverse),model.parent_source),"complete whole coordinate inverse");
const actualFacts=[];
for(const[name,row]of c.definitions){actualFacts.push({name,ordinal:actualFacts.length,body:U.identity(row.body),header:row.header,ABI:row.ABI,instructions:row.instructions,blocks:row.blocks,calls:row.calls,call_sites:row.call_sites});}
const files=[];
async function save(path,raw,kind,extra){const id=U.identity(raw);const loc=await onFile({path,raw,identity:id,kind,...extra});N(loc&&loc.blob&&loc.bytes===id.bytes&&loc.sha256===id.sha256&&loc.whole_readback===true,"actual complete saved/readback output "+path);const row={path,kind,...loc,...extra};files.push(row);return row;}
const parts=[];for(let off=0,ordinal=0;off<candidate.length;off+=3000000,ordinal++)parts.push(await save("source/aggregate.part-"+ordinal+".hepta",candidate.slice(off,off+3000000),"aggregate-source",{ordinal,offset:off}));
const prefix="main_callforward_3908_v1",roster=[],unitCallMetrics=[],units=[],providers=new Map(),dependencyRows=[],physical=[];
let actualAll=0,actualExternal=0;
for(let i=0;i<64;i++){
 const name=i===0?"rng03":i===63?"owners":prefix+"_"+String(i-1).padStart(2,"0");
 const raw=i===0?rng:i===63?owners:emit(model.complete_groups[i-1],c.definitions,prefix,i-1),parsed=parse(raw,true);
 if(i>0&&i<63){
  N(eq(parsed.exports,Array.from(parsed.definitions.keys())),"all core definitions exported");
  const m=model.complete_group_metrics[i-1];N(eq(Array.from(parsed.definitions.keys()),m.complete_defined_function_order),"complete fixed candidate group order");
  for(const[k,v]of Object.entries(packing))N(parsed.summary[k]<=v,"unchanged packing bounds "+name+"/"+k);
  N(parsed.summary.signatures<=caps.functions,"unchanged signature cap");
  for(const[n,r]of parsed.definitions)N(c.definitions.get(n)?.body===r.body,"unit complete core body identical to aggregate "+n);
 }
 let total=0,external=0;for(const r of parsed.definitions.values())for(const[n,k]of r.calls){total+=k;if(!parsed.definitions.has(n))external+=k;}
 actualAll+=total;actualExternal+=external;
 for(const n of parsed.exports){N(!providers.has(n),"unique global export");providers.set(n,{unit:i,name,ABI:parsed.signatures.get(n)});}
 const path="units/"+name+".hepta",saved=await save(path,raw,"unit",{ordinal:i,name});
 const row={name,path,source:U.identity(raw),functions:parsed.summary.functions,signatures:parsed.summary.signatures,blocks:parsed.summary.blocks,instructions:parsed.summary.instructions,exports:parsed.exports,imports:Object.fromEntries(parsed.imports),complete_defined_function_order:Array.from(parsed.definitions.keys())};
 unitCallMetrics.push({name,all_call_sites:total,predicted_external_call_sites:external});
 roster.push(row);physical.push({ordinal:i,name,path,blob_sha:saved.blob,bytes:saved.bytes,sha256:saved.sha256,whole_readback:true});units.push({name,path,sha256:row.source.sha256});dependencyRows.push({name,ordinal:i,imports:Array.from(parsed.imports)});
}
const dependencies={};
for(const row of dependencyRows){const deps=new Set();for(const[n,abi]of row.imports){const provider=providers.get(n);N(provider&&provider.unit<row.ordinal&&eq(provider.ABI,abi),"complete forward provider and exact imported ABI "+row.name+"/"+n);deps.add(provider.name);}dependencies[row.name]=Array.from(deps).sort(lex);}
N(actualAll===43583&&actualExternal===32732&&actualExternal<32768,"strict original source call cap on all64 real unit bodies");
N(roster.reduce((s,u)=>s+u.functions,0)===3936&&providers.size===3919&&roster.length===64,"complete actual scoped definitions/exports/objects");
const stable=x=>Array.isArray(x)?x.map(stable):x&&typeof x==="object"?Object.fromEntries(Object.keys(x).sort(lex).map(k=>[k,stable(x[k])])):x;
const json=x=>JSON.stringify(stable(x),null,2)+"\n";
const manifest={schema:"heptatorch.complete-runtime-source.v1",name:"main3884-call-forwarders-3908-v1",runtime:{path:"runtime.hepta",sha256:candidateId.sha256,functions:3908,blocks:42392,instructions:178732},units};
const manifestRaw=json(manifest),manifestFile=await save("manifest.json",manifestRaw,"manifest");
const normalized={...F,source:candidateId,core:actualFacts,aggregate:{functions:3908,blocks:42392,instructions:178732},complete_body_bytes_preserved:false,source_transformation:{kind:"exact_callee_name_replacement_and24_explicit_ABI_forwarders",parent:model.parent_source,original_functions:3884,original_ABIs_preserved:true,unchanged_original_bodies:2902,changed_original_bodies:982},native_executed:false,actual_ELF_relocation_rows_received:false};
const factFile=await save("facts.json",json(normalized),"normalized-facts");
const report={schema:"heptatorch.main3884-call-forwarders.complete-composition.v1",status:"PASS_SOURCE_ONLY",parent_source:model.parent_source,candidate_source:candidateId,model_inputs:model.complete_input_identities,complete_original_fact_bindings:originalFactBindings,complete_original_unit_bindings:parentUnitBindings,complete_body_edits:bodyEdits,complete_new_forwarders:model.complete_forwarders,complete_forwarder_ranges:helperOffsets,whole_global_inverse:true,whole_coordinate_inverse:true,unchanged_original_bodies:2902,changed_original_bodies:982,original_ABIs_preserved:3884,body_call_name_edits:7571,source_call_assignments_added:24,real_call_prediction:{all_calls:actualAll,external_calls:actualExternal,strict_limit:32768,strict_accept:true,actual_ELF_rows_received:false},complete_moved_originals:model.complete_moved_originals,complete_candidate_topology:model.whole_candidate_topological_function_order,whole_unchanged_supports:F.support.map(s=>({name:s.name,source:s.source})),unchanged_hard_limits:caps,unchanged_packing_limits:packing,original_builder_changed:false,private_core_definitions:0,duplicate_core_definitions:0,local_clones_used:false,runtime_risks:model.runtime_obligations,dynamic_overhead:model.dynamic_overhead,Python_executed:false,HIA_executed:false,compiler_executed:false,linker_executed:false,native_executed:false,Torch_executed:false,qualification:"HOLD"};
const reportFile=await save("composition-report.json",json(report),"complete-composition");
const plan={schema:"heptatorch.main-ordinary.complete-grouping-emission.v1",status:"PASS_COMPLETE_SOURCE_EMISSION_ONLY",source:candidateId,parent_source:model.parent_source,manifest,manifest_raw:manifestRaw,manifest_identity:U.identity(manifestRaw),unit_roster:roster,unit_storage_receipts:physical,complete_unit_call_metrics:unitCallMetrics,total_native_defined_functions:3936,global_exports:3919,complete_import_declarations_checked:roster.reduce((s,u)=>s+Object.keys(u.imports).length,0),total_call_sites:actualAll,predicted_external_call_sites:actualExternal,module_dependencies:dependencies,complete_function_count:3908,units_planned:64,prefix,profile:manifest.name,complete_grouping:{complete_groups:model.complete_groups,whole_original_topological_function_order:model.whole_candidate_topological_function_order,complete_config:{...JSON.parse(input.config),core_functions:3908,source:candidateId,profile:manifest.name,prefix,allow_local_clones:false},local_clones_used:false},whole_original_topological_function_order:model.whole_candidate_topological_function_order,source_call_prediction:{all_calls:actualAll,external_calls:actualExternal,original_strict_threshold:32768,original_global_prediction_accepted:true,actual_ELF_relocation_rows_received:false},unchanged_original_builder_limits:caps,unchanged_original_packing_limits:packing,all_core_bodies_matched:true,complete_core_bodies_matched:3908,all_original_core_function_ABIs_preserved:true,whole_original_support_units_unchanged:true,native_linker_requirement:{qualification:"HOLD",actual_binary_identity:null,actual_full_native_receipt_required:true,reason:"The original strict source prediction passes; the new source still requires its own actual ELF, stack, behavior and performance qualification."},actual_units_emitted_and_reparsed:true,original_Python_builder_check_sources_executed:false,actual_object_size_check_required:true,actual_ELF_relocation_rows_received:false,compiler_executed:false,linker_executed:false,native_executed:false,Torch_executed:false,qualification:"HOLD"};
const planFile=await save("complete-plan.json",json(plan),"complete-plan");
const index={schema:"heptatorch.main3884-call-forwarders.source-index.v1",status:"PASS_SOURCE_ONLY",source:candidateId,parent_source:model.parent_source,functions:3908,source_parts:parts.map(p=>({path:p.path,blob_sha:p.blob,bytes:p.bytes,sha256:p.sha256,kind:p.kind,ordinal:p.ordinal,offset:p.offset})),complete_facts:factFile,complete_plan:planFile,complete_composition_report:reportFile,manifest:manifestFile,whole_original_support_units_unchanged:true,explicit_forwarders:24,call_name_edits:7571,moved_original_functions:22,units:64,source_call_prediction:plan.source_call_prediction,original_builder_changed:false,actual_native_image:null,qualification:"HOLD"};
const indexFile=await save("source-index.json",json(index),"source-index");
return{schema:"heptatorch.main3884-call-forwarders.emission-receipt.v1",status:"PASS_SOURCE_ONLY",source:candidateId,index:indexFile,files,summary:{functions:3908,units:64,scoped_definitions:3936,global_exports:3919,all_calls:actualAll,external_calls:actualExternal,unchanged_original_bodies:2902,changed_original_bodies:982,complete_body_inverses:982,whole_inverse_modes:2,original_reconstructed_units:63},Python_executed:false,HIA_executed:false,native_executed:false,qualification:"HOLD"};
}