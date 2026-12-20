async function buildExpNativeSourceProfile(input, readRaw, U, G, capture) {
"use strict";
const checks=[],readRoster=[],cache=new Map();
function need(ok,label){checks.push({label,passed:!!ok});if(!ok)throw Error("Exp source profile: "+label);}
function sorted(v){if(Array.isArray(v))return v.map(sorted);if(v&&typeof v==="object")return Object.fromEntries(Object.keys(v).sort().map(k=>[k,sorted(v[k])]));return v;}
const canonical=v=>JSON.stringify(sorted(v)),encode=v=>JSON.stringify(sorted(v),null,2)+"\n",id=raw=>U.identity(raw),git=raw=>G(raw,U),equal=(a,b)=>canonical(a)===canonical(b);
async function get(pin,label){
 need(pin&&/^[0-9a-f]{40}$/.test(pin.blob_sha)&&Number.isSafeInteger(pin.bytes)&&pin.bytes>=0&&/^[0-9a-f]{64}$/.test(pin.sha256),"complete input locator "+label);
 let raw=cache.get(pin.blob_sha);
 if(raw===undefined){raw=await readRaw(pin.blob_sha);need(typeof raw==="string","complete UTF8 SOURCE "+label);cache.set(pin.blob_sha,raw);}
 need(equal(id(raw),{bytes:pin.bytes,sha256:pin.sha256})&&git(raw)===pin.blob_sha,"whole input identity "+label);
 readRoster.push({role:label,...pin});return raw;
}
function parseWholeExpModule(raw,label){
 const fail=m=>{throw Error(label+": "+m);}, header=/^hia-asm\.v1 hepta\.hia\.program\.v8 ([A-Za-z_][A-Za-z_0-9]*)\n/.exec(raw);
 if(!header)fail("whole HIA envelope");
 let cursor=header[0].length,exports=[];
 if(raw.startsWith("exports(",cursor)){const end=raw.indexOf(")\n",cursor);if(end<0)fail("exports EOF");exports=raw.slice(cursor+8,end).split(",");cursor=end+2;}
 const definitions={},imports={},signatures={},records=[];
 while(cursor<raw.length){
  const h=/^fn ([A-Za-z_][A-Za-z_0-9]*)\(([^)]*)\) -> \(([^)]*)\) effects\(([^)]*)\) (external\(\)|entry\([A-Za-z_][A-Za-z_0-9]*\))\n/.exec(raw.slice(cursor));
  if(!h)fail("unparsed byte "+cursor);
  const name=h[1],ABI=[h[2]?h[2].split(",").map(x=>x.slice(x.lastIndexOf(":")+1)):[],h[3]?h[3].split(","):[],h[4]?h[4].split(",").sort():[]];
  if(signatures[name])fail("duplicate function "+name);signatures[name]=ABI;
  if(h[5]==="external()"){imports[name]=ABI;cursor+=h[0].length;continue;}
  const end=raw.indexOf("\nend\n",cursor+h[0].length);if(end<0)fail("body EOF "+name);
  const body=raw.slice(cursor,end+5),calls=[...body.matchAll(/\{"function"\s*:\s*"([A-Za-z_][A-Za-z_0-9]*)"\}/g)].map(x=>x[1]);
  if(calls.length!==(body.match(/ = call\(/g)||[]).length)fail("unparsed call "+name);
  const blocks=(body.match(/^block /gm)||[]).length,instructions=(body.match(/ = /g)||[]).length;
  definitions[name]=body;records.push({name,offset:cursor,body,header:h[0],ABI,calls,blocks,instructions});
  cursor=end+5;
 }
 if(!records.length||new Set(exports).size!==exports.length||exports.some(x=>!(x in definitions)))fail("complete exports");
 return {module:header[1],header:header[0],exports,imports,signatures,definitions,records,functions:records.length,
  blocks:records.reduce((s,x)=>s+x.blocks,0),instructions:records.reduce((s,x)=>s+x.instructions,0)};
}
need(input.schema==="heptatorch.main3908-exp.native-source-profile-input.v1","fixed input schema");
const parentPlanRaw=await get(input.parent_plan,"original complete plan"),parentPlan=JSON.parse(parentPlanRaw);
const modelRaw=await get(input.parent_model,"original full source model"),model=JSON.parse(modelRaw);
await get(input.original_builder,"unchanged original builder");await get(input.original_partition,"original exact partition");await get(input.original_prepare,"unchanged original3908 preparation");
const repairRaw=await get(input.repaired_unit19,"exact arithmetic repaired unit19");
await get(input.placement_manifest,"independent five-module proposal manifest");
let placementRaw="";for(let i=0;i<input.placement_parts.length;i++)placementRaw+=await get(input.placement_parts[i],"independent complete placement part "+i);
need(equal(id(placementRaw),input.placement_whole),"entire independent proposal identity");
const placement=JSON.parse(placementRaw);
need(parentPlan.complete_function_count===3908&&parentPlan.units_planned===64&&parentPlan.total_call_sites===43583&&parentPlan.predicted_external_call_sites===32732,"exact original population and prediction");
need(input.units.length===64&&equal(input.units.map(x=>x.name),parentPlan.unit_roster.map(x=>x.name)),"all64 original source inputs");
const originalUnits={},originalParsed={},core={},originalABI={},originalProvider={};
for(let i=0;i<input.units.length;i++){
 const row=input.units[i],raw=await get(row,"original unit "+row.name),p=parseWholeExpModule(raw,row.name),wanted=parentPlan.unit_roster[i];
 need(p.module===(row.name==="rng03"?"tensor_rng_frozen03":row.name==="owners"?"tensor_generator_owners01":row.name)&&equal(id(raw),wanted.source)&&equal(Object.keys(p.definitions),wanted.complete_defined_function_order)&&equal(p.exports,wanted.exports)&&equal(p.imports,wanted.imports),"whole original parsed unit "+row.name);
 originalUnits[row.name]=raw;originalParsed[row.name]=p;
 if(i>0&&i<63)for(const r of p.records){need(!Object.hasOwn(core,r.name),"unique original core "+r.name);core[r.name]=r.body;originalABI[r.name]=r.ABI;originalProvider[r.name]=row.name;}
}
need(Object.keys(core).length===3908,"exact original3908 distinct definitions");
const sourceOrder=model.complete_candidate_call_graph.map(x=>x.name);
need(sourceOrder.length===3908&&new Set(sourceOrder).size===3908&&sourceOrder.every(n=>Object.hasOwn(core,n)),"complete original aggregate definition order");
const aggregateBefore="hia-asm.v1 hepta.hia.program.v8 heptatorch_runtime\n"+sourceOrder.map(n=>core[n]).join("");
need(equal(id(aggregateBefore),parentPlan.source),"entire original aggregate reconstructed from original64 whole units");
for(const row of model.complete_candidate_call_graph){
 const r=originalParsed[originalProvider[row.name]].records.find(x=>x.name===row.name),counts={};for(const n of r.calls)counts[n]=(counts[n]||0)+1;
 need(equal(r.ABI,row.ABI)&&r.blocks===row.blocks&&r.instructions===row.instructions&&equal(Object.keys(counts).sort().map(n=>[n,counts[n]]),row.calls),"complete original body facts "+row.name);
}

const repaired=parseWholeExpModule(repairRaw,"arithmetic repaired unit19"),old19=originalParsed.main_callforward_3908_v1_19;
need(equal(Object.keys(repaired.definitions),Object.keys(old19.definitions)),"repair retains all65 names and body order");
for(const r of repaired.records)need(equal(r.ABI,old19.signatures[r.name])&&(r.name==="expf"||r.body===old19.definitions[r.name]),"repair exact existing ABI and non-exp body "+r.name);
need(repaired.definitions.expf!==core.expf&&repaired.definitions.expf.startsWith(core.expf.slice(0,870)),"only finite-exp block changes and870B guard retained");
const candidateCore={...core,expf:repaired.definitions.expf};
const aggregateAfter="hia-asm.v1 hepta.hia.program.v8 heptatorch_runtime\n"+sourceOrder.map(n=>candidateCore[n]).join("");
need(aggregateAfter.replace(candidateCore.expf,core.expf)===aggregateBefore,"complete aggregate single-body reverse");
const support=originalParsed.rng03,external=new Set(support.exports),ordered=[],done=new Set(),active=new Set(),calls={};
for(const name of sourceOrder)calls[name]=[...candidateCore[name].matchAll(/\{"function"\s*:\s*"([A-Za-z_][A-Za-z_0-9]*)"\}/g)].map(x=>x[1]);
function visit(name){
 if(external.has(name))return;need(Object.hasOwn(candidateCore,name)&&!active.has(name),"complete original DFS defined/noncyclic "+name);
 if(done.has(name))return;active.add(name);for(const callee of [...new Set(calls[name])].sort())visit(callee);
 active.delete(name);done.add(name);ordered.push(name);
}
for(const name of sourceOrder)visit(name);
need(ordered.length===3908&&new Set(ordered).size===3908,"whole newly recomputed original DFS");
const positions=Object.fromEntries(ordered.map((n,i)=>[n,i])),proposedUnits={...originalUnits};
for(const [suffix,raw] of Object.entries(placement.complete_candidate_module_sources)){
 need(/^(19|34|35|60|61)$/.test(suffix),"only five independent proposal modules");proposedUnits["main_callforward_3908_v1_"+suffix]=raw;
}
need(proposedUnits.main_callforward_3908_v1_19===repairRaw,"independent proposal preserves exact numerical repair");
const unitOrder=["rng03",...Array.from({length:19},(_,i)=>"main_callforward_3908_v1_"+String(i).padStart(2,"0")),"main_callforward_3908_v1_61",...Array.from({length:42},(_,i)=>"main_callforward_3908_v1_"+String(i+19).padStart(2,"0")),"owners"];
need(unitOrder.length===64&&new Set(unitOrder).size===64&&equal([...unitOrder].sort(),Object.keys(originalUnits).sort()),"same64 module names in explicit new dependency order");
const groups={},assigned={},units={},parsed={},orderCorrections=[];
for(const name of unitOrder){
 if(name==="rng03"||name==="owners"){units[name]=originalUnits[name];parsed[name]=originalParsed[name];continue;}
 const proposal=parseWholeExpModule(proposedUnits[name],"proposal "+name),oldNames=Object.keys(proposal.definitions),names=[...oldNames].sort((a,b)=>positions[a]-positions[b]);
 need(names.length>0&&names.length<=65&&new Set(names).size===names.length,"all original function packing limits "+name);
 if(!equal(oldNames,names))orderCorrections.push({module:name,proposed_order:oldNames,canonical_new_DFS_order:names});
 for(const n of names){need(Object.hasOwn(candidateCore,n)&&proposal.definitions[n]===candidateCore[n]&&!Object.hasOwn(assigned,n),"whole candidate assigned exactly once "+n);assigned[n]=name;}
 groups[name]=names;
 const called=[...new Set(names.flatMap(n=>calls[n]))],declarations=called.filter(n=>!names.includes(n)).sort().map(n=>{
 const body=external.has(n)?support.definitions[n]:candidateCore[n];need(typeof body==="string","declared complete callee "+n);
 return body.split("\n")[0].replace(/ entry\([A-Za-z_][A-Za-z_0-9]*\)$/," external()")+"\n";});
 const raw="hia-asm.v1 hepta.hia.program.v8 "+name+"\nexports("+names.join(",")+")\n"+declarations.join("")+names.map(n=>candidateCore[n]).join("");
 units[name]=raw;parsed[name]=parseWholeExpModule(raw,"actual candidate "+name);
}
need(Object.keys(assigned).length===3908,"all3908 candidate bodies assigned once");

const ranks=Object.fromEntries(unitOrder.map((n,i)=>[n,i])),providers={},globalABI={},deps={},unitRoster=[],metrics=[],relocations=[];
let totalCalls=0,totalExternal=0,totalDefs=0,totalImports=0,globalExports=0;
for(const name of unitOrder)for(const exported of parsed[name].exports){
 need(!Object.hasOwn(providers,exported),"unique complete export "+exported);providers[exported]=name;globalABI[exported]=parsed[name].signatures[exported];globalExports++;
}
for(const name of unitOrder){
 const p=parsed[name],names=Object.keys(p.definitions),source=id(units[name]);let all=0,ext=0;
 need(source.bytes<=parentPlan.unchanged_original_builder_limits.source_bytes&&Object.keys(p.signatures).length<=256&&p.blocks<=2560&&p.instructions<=8192,"unchanged original unit source/signature/instruction caps "+name);
 if(name!=="rng03"&&name!=="owners")need(p.functions<=65&&p.blocks<=1000&&p.instructions<=3600&&equal(p.exports,names)&&equal(names,[...names].sort((a,b)=>positions[a]-positions[b])),"unchanged original packing and DFS group order "+name);
 for(const r of p.records){
  need(r.blocks>0&&r.blocks<=256&&r.ABI[0].length<=16&&r.ABI[1].length<=3,"original function/block ABI limits "+r.name);
  need(equal(r.ABI,(name==="rng03"||name==="owners")?originalParsed[name].signatures[r.name]:originalABI[r.name]),"complete original function signature "+r.name);
  for(const callee of r.calls){need(Object.hasOwn(p.signatures,callee),"complete source callee declaration "+r.name+"->"+callee);all++;if(!Object.hasOwn(p.definitions,callee))ext++;}
 }
 for(const [callee,signature] of Object.entries(p.imports))need(Object.hasOwn(providers,callee)&&equal(signature,globalABI[callee]),"exact original typed import ABI "+name+"->"+callee);
 deps[name]=[...new Set(Object.keys(p.imports).map(n=>providers[n]))].sort();
 for(const dep of deps[name])need(ranks[dep]<ranks[name],"complete dependency points to prior module "+name+"->"+dep);
 for(const n of names)if(name!=="rng03"&&name!=="owners"){
  for(const callee of [...new Set(calls[n])].sort())need(external.has(callee)||ranks[assigned[callee]]<=ranks[name],"original assigned-callee order gate "+n+"->"+callee);
  if(originalProvider[n]!==name)relocations.push({name:n,before_module:originalProvider[n],after_module:name,complete_body_identity:id(candidateCore[n]),ABI:originalABI[n],body_changed:false});
 }
 totalCalls+=all;totalExternal+=ext;totalDefs+=p.functions;totalImports+=Object.keys(p.imports).length;
 metrics.push({name,all_call_sites:all,predicted_external_call_sites:ext});
 unitRoster.push({name,path:"units/"+name+".hepta",source,functions:p.functions,signatures:Object.keys(p.signatures).length,blocks:p.blocks,instructions:p.instructions,exports:p.exports,imports:p.imports,complete_defined_function_order:names});
}
need(totalDefs===3936&&globalExports===3919&&totalCalls===43561&&totalExternal===32729&&totalExternal<32768,"entire new64 source/ABI/call population and original strict32768 threshold");
need(relocations.length===19,"exact19 complete body relocations");
for(const r of relocations)need(candidateCore[r.name]===core[r.name],"every moved definition keeps original complete bytes "+r.name);
const changed=unitOrder.filter(n=>units[n]!==originalUnits[n]);
need(equal([...changed].sort(),["02","19","34","35","60","61"].map(n=>"main_callforward_3908_v1_"+n).sort()),"exact six changed units including original DFS scale2f reorder");
need(equal(orderCorrections.map(x=>x.module).sort(),["02","60","61"].map(n=>"main_callforward_3908_v1_"+n).sort()),"three canonical DFS order corrections");
const callerRows=[];
for(const name of sourceOrder){const multiplicity=calls[name].filter(x=>x==="expf").length;if(multiplicity)callerRows.push({name,original_module:originalProvider[name],current_module:assigned[name],multiplicity,body:id(core[name]),complete_body_unchanged:core[name]===candidateCore[name]});}
need(callerRows.length===16&&callerRows.reduce((s,x)=>s+x.multiplicity,0)===17&&callerRows.every(x=>x.complete_body_unchanged),"all17 original expf call sites across16 callers preserved");
const source=id(aggregateAfter),aggregateParsed=parseWholeExpModule(aggregateAfter,"complete new aggregate"),profile="main3908-exp-native-source-v1";
const manifest={schema:"heptatorch.complete-runtime-source.v1",name:profile,runtime:{path:"runtime.hepta",sha256:source.sha256,functions:3908,blocks:aggregateParsed.blocks,instructions:aggregateParsed.instructions},units:unitRoster.map(x=>({name:x.name,path:x.path,sha256:x.source.sha256}))},manifestRaw=encode(manifest);
const plan=JSON.parse(parentPlanRaw);
Object.assign(plan,{profile,source,parent_source:{identity:parentPlan.source,complete_plan:input.parent_plan,complete_model:input.parent_model,source_namespace:input.parent_namespace},manifest,manifest_raw:manifestRaw,manifest_identity:id(manifestRaw),unit_roster:unitRoster,complete_unit_call_metrics:metrics,module_dependencies:deps,complete_import_declarations_checked:totalImports,total_call_sites:totalCalls,predicted_external_call_sites:totalExternal,whole_original_topological_function_order:ordered,fixed_core_unit_order:unitOrder.slice(1,-1),unit_storage_receipts:unitRoster.map((x,i)=>({name:x.name,path:x.path,ordinal:i,blob_sha:git(units[x.name]),...x.source,whole_readback:false,identity_kind:"planned_source_content_identity_not_remote_receipt"}))});
plan.complete_grouping.complete_groups=unitOrder.slice(1,-1).map(n=>groups[n]);
plan.complete_grouping.whole_original_topological_function_order=ordered;
Object.assign(plan.complete_grouping.complete_config,{profile,source,source_identity_pending:false});
plan.source_call_prediction={actual_ELF_relocation_rows_received:false,all_calls:totalCalls,external_calls:totalExternal,original_global_prediction_accepted:true,original_strict_threshold:32768};
plan.native_linker_requirement={actual_binary_identity:null,actual_full_native_receipt_required:true,qualification:"HOLD",reason:"New expf arithmetic and six emitted module texts require their own complete source, ELF, machine-stack, caller regression and application qualification."};
plan.exp_arithmetic_repair={schema:"heptatorch.main3908-exp.complete-source-repair.v1",original_unit19:parentPlan.unit_roster.find(x=>x.name==="main_callforward_3908_v1_19").source,repair_source:input.repaired_unit19,complete_original_function_order_unchanged:true,only_changed_body:"expf",complete_body_relocations:relocations,canonical_DFS_order_corrections:orderCorrections,complete_original_callers:callerRows,old_single_module_cycle_preserved:input.historical_cycle,old_bounded_mathematical_evidence:input.bounded_mathematical_repair,old_image_qualification_transferred:false,actual_native_source_receipt:null};

const planRaw=encode(plan),sourceParts=[];
for(let start=0,index=0;start<aggregateAfter.length;start+=800000,index++){
 const raw=aggregateAfter.slice(start,start+800000),path="source/aggregate.part-"+String(index).padStart(3,"0")+".hepta";
 sourceParts.push({path,start,end:start+raw.length,...id(raw),blob_sha:git(raw)});if(capture)await capture(path,raw);
}
if(capture){await capture("complete-plan.json",planRaw);await capture("manifest.json",manifestRaw);for(const name of unitOrder)await capture("units/"+name+".hepta",units[name]);}
const beforeAfter=changed.map(name=>({name,before_identity:id(originalUnits[name]),after_identity:id(units[name]),before_git_blob:git(originalUnits[name]),after_git_blob:git(units[name]),complete_before:originalUnits[name],complete_after:units[name]}));
const result={schema:"heptatorch.main3908-exp.complete-native-source-composition.v1",status:"PASS_SOURCE_COMPOSITION_ONLY_NATIVE_HOLD",checks:checks.length,complete_checks:checks,complete_read_roster:readRoster,source_before:parentPlan.source,source_after:source,original_aggregate_definition_order:sourceOrder,complete_new_function_DFS_order:ordered,complete_module_order:unitOrder,complete_source_parts:sourceParts,complete_plan:{...id(planRaw),blob_sha:git(planRaw)},manifest:{...id(manifestRaw),blob_sha:git(manifestRaw)},complete_source_unit_roster:unitRoster,complete_unit_storage_identities:plan.unit_storage_receipts,complete_dependency_graph:deps,complete_six_before_after:beforeAfter,complete_19_body_relocations:relocations,complete_order_corrections:orderCorrections,unchanged_whole_units:unitOrder.filter(n=>!changed.includes(n)),complete_original_exp_caller_rows:callerRows,all_calls:totalCalls,external_calls:totalExternal,global_exports:globalExports,total_defined_functions:totalDefs,original_strict_threshold:32768,source_prediction_accepted:true,complete_imports:totalImports,original_builder:input.original_builder,original_partition:input.original_partition,original_preparer:input.original_prepare,Python_or_HIA_or_native_executed:false,original_builder_actually_executed:false,actual_ELF_stack_regression_or_native_identity:null,qualification:"HOLD"};
return {result,plan,plan_raw:planRaw,manifest_raw:manifestRaw,aggregate_before:aggregateBefore,aggregate_after:aggregateAfter,units};
}
