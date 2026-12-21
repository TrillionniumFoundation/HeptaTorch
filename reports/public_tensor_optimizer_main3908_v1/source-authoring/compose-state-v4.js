async function composeOptimizerState(I,readWhole,capture,U,G,S,SHA) {
 "use strict";
 const checks=[],reads=[],identity=s=>({blob_sha:G(s,U),...U.identity(s)});
 const canonical=x=>x===null||typeof x!=="object"?JSON.stringify(x):Array.isArray(x)?"["+x.map(canonical).join(",")+"]":"{"+Object.keys(x).sort().map(k=>JSON.stringify(k)+":"+canonical(x[k])).join(",")+"}";
 const equal=(a,b)=>canonical(a)===canonical(b);
 function need(ok,label){if(!ok)throw Error(label);checks.push({label,pass:true});}
 async function read(p,label){const s=await readWhole(p);need(equal(identity(s),{blob_sha:p.blob_sha,bytes:p.bytes,sha256:p.sha256}),"whole "+label);reads.push({label,...identity(s)});return s;}
 let planRaw="";for(const p of I.parent_plan.parts)planRaw+=await read(p,"parent plan/"+p.index);
 need(equal(identity(planRaw),I.parent_plan.whole),"entire parent plan");const plan=JSON.parse(planRaw);planRaw=null;
 need(plan.complete_function_count===3919&&plan.units_planned===64&&plan.predicted_external_call_sites===32540&&plan.total_call_sites===43627,"exact composed parent graph");
 const order=JSON.parse(await read(I.parent_order,"parent aggregate order"));
 const first=await read(I.original_first_part,"original aggregate header carrier"),header=first.slice(0,first.indexOf("\n")+1);
 need(header==="hia-asm.v1 hepta.hia.program.v8 heptatorch_runtime\n","exact aggregate header");
 const K=JSON.parse(await read(I.authored_kernels,"authored config kernels")),newBodies=K.complete_sources;
 const units=[],unitRaw={},definitions=new Map(),providers=new Map();
 for(const pin of plan.unit_storage_receipts){
  const raw=await read(pin,"unit/"+pin.name),p=S.parse(raw),support={rng03:"tensor_rng_frozen03",owners:"tensor_generator_owners01"};
  need(p.name===(support[pin.name]??pin.name),"module name/"+pin.name);p.name=pin.name;unitRaw[p.name]=raw;units.push(p);
  need(equal(p.identity,plan.unit_roster.find(r=>r.name===p.name).source),"complete parent unit/"+p.name);
  for(const r of p.rows.filter(r=>!r.external&&p.exports.includes(r.name))){
   const full={...r,unit:p.name,body:S.body(raw,r)};
   need(!providers.has(r.name),"unique source definition/"+r.name);providers.set(r.name,full);
   if(p.name!=="rng03"&&p.name!=="owners")definitions.set(r.name,full);
  }
 }
 const oldCommand=definitions.get("command").body;
 need(oldCommand===K.complete_router_derivation.before,"complete actual parent command");
 const movedName="exha_amd_f64_sqrt_word",moved=definitions.get(movedName),incoming=[];
 const stateMoveName="f64tanh3136_previous_avx512_word",stateMove=definitions.get(stateMoveName),stateIncoming=[];
 for(const p of units)for(const r of p.rows.filter(r=>!r.external))for(const callee of r.calls)if(callee===movedName)incoming.push({unit:p.name,name:r.name});
 need(moved.unit==="main_callforward_3908_v1_60"&&incoming.length===0,"complete no-incoming relocation source");
 for(const p of units)for(const r of p.rows.filter(r=>!r.external))for(const callee of r.calls)if(callee===stateMoveName)stateIncoming.push({unit:p.name,name:r.name});
 need(stateMove.unit==="main_callforward_3908_v1_59"&&stateIncoming.length===0,"state placement whole no-incoming source");
 const originalDefinitionOrder=order.complete_aggregate_definition_order,oldHash=SHA.create();
 oldHash.update(U.utf8(header));
 for(const name of originalDefinitionOrder){const d=definitions.get(name);need(!!d,"original aggregate body/"+name);oldHash.update(U.utf8(d.body));}
 need(originalDefinitionOrder.length===3919&&new Set(originalDefinitionOrder).size===3919&&equal(oldHash.finish(),plan.source),"complete original aggregate from every whole body");
 const bodySources={...newBodies};
 const added=["validate","apply","command","alias","state_import"].map(key=>{
  const raw=bodySources[key],p=S.parse("hia-asm.v1 hepta.hia.program.v8 single\n"+raw,false);
  need(p.rows.length===1&&!p.rows[0].external,"complete new function/"+key);
  return {...p.rows[0],unit:key==="alias"?"main_callforward_3908_v1_60":key==="validate"?"main_callforward_3908_v1_34":key==="state_import"?"main_callforward_3908_v1_59":"main_callforward_3908_v1_35",body:raw};
 });
 for(const r of added){need(!definitions.has(r.name),"new function name/"+r.name);definitions.set(r.name,r);providers.set(r.name,r);}
 const router=S.parse("hia-asm.v1 hepta.hia.program.v8 single\n"+bodySources.router,false).rows[0];
 need(router.name==="command"&&equal(router.ABI,definitions.get("command").ABI),"router exact typed ABI");
 definitions.set("command",{...router,unit:"main_callforward_3908_v1_60",body:bodySources.router});providers.set("command",definitions.get("command"));
 definitions.set(movedName,{...moved,unit:"main_callforward_3908_v1_57"});providers.set(movedName,definitions.get(movedName));
 definitions.set(stateMoveName,{...stateMove,unit:"main_callforward_3908_v1_61"});providers.set(stateMoveName,definitions.get(stateMoveName));
 const aggregateOrder=[...originalDefinitionOrder,...added.map(r=>r.name)],positions=new Map(),active=new Set(),done=new Set(),ordered=[],rngNames=new Set(units[0].exports);
 function visit(n){if(rngNames.has(n))return;need(definitions.has(n),"defined callee/"+n);if(done.has(n))return;need(!active.has(n),"acyclic function/"+n);active.add(n);for(const c of [...new Set(definitions.get(n).calls)].sort())visit(c);active.delete(n);done.add(n);ordered.push(n);}
 for(const n of aggregateOrder)visit(n);
 need(ordered.length===3924&&done.size===3924,"complete deterministic DFS3924");
 ordered.forEach((n,i)=>positions.set(n,i));
 const unitPositions=new Map(units.map((p,i)=>[p.name,i])),nextUnits=[],deltas=[],nextRaw={};
 for(const p of units){
  if(p.name==="rng03"||p.name==="owners"){nextUnits.push(p);nextRaw[p.name]=unitRaw[p.name];continue;}
  const names=[...definitions].filter(([,r])=>r.unit===p.name).map(([n])=>n).sort((a,b)=>positions.get(a)-positions.get(b)),local=new Set(names);
  const imports=[...new Set(names.flatMap(n=>definitions.get(n).calls))].filter(n=>!local.has(n)).sort();
  const declarations=imports.map(n=>{const r=providers.get(n);need(r&&unitPositions.get(r.unit)<unitPositions.get(p.name),"forward typed provider/"+p.name+"/"+n);return r.header.replace(/entry\([^)]*\)\n$/,"external()\n");}).join("");
  const raw="hia-asm.v1 hepta.hia.program.v8 "+p.name+"\nexports("+names.join(",")+")\n"+declarations+names.map(n=>definitions.get(n).body).join("");
  const parsed=S.parse(raw);need(parsed.rows.filter(r=>!r.external).length<=65&&parsed.blocks<=1000&&parsed.instructions<=3600,"unchanged packing/"+p.name);
  nextUnits.push(parsed);nextRaw[p.name]=raw;
  if(raw!==unitRaw[p.name])deltas.push({name:p.name,complete_before:unitRaw[p.name],complete_after:raw,before:identity(unitRaw[p.name]),after:identity(raw),old_header:unitRaw[p.name].slice(0,p.first_body_offset),new_header:raw.slice(0,parsed.first_body_offset),old_order:p.rows.filter(r=>!r.external).map(r=>r.name),new_order:names});
 }
 const graph=S.graph(nextUnits);
 need(graph.complete_core_definitions.length===3924&&graph.external_calls<32768,"complete native graph and original strict external cap");
 need(nextRaw.rng03===unitRaw.rng03&&nextRaw.owners===unitRaw.owners,"entire support units unchanged including module-local private definitions");
 for(const p of units.filter(p=>p.name!=="rng03"&&p.name!=="owners"))for(const r of p.rows.filter(r=>!r.external)){
  const next=providers.get(r.name);need(equal(next.ABI,r.ABI),"all original typed ABI/"+r.name);
  if(r.name!=="command")need(next.body===S.body(unitRaw[p.name],r),"all old complete bodies/"+r.name);
 }
 for(const d of deltas){
  const reverse=d.old_header+d.old_order.map(n=>n==="command"?oldCommand:definitions.get(n).body).join("");
  need(reverse===d.complete_before,"whole changed-unit inverse/"+d.name);
  d.complete_inverse=reverse;
 }
 const newHash=SHA.create(),parts=[];let pending="",offset=0;
 async function emit(text){newHash.update(U.utf8(text));pending+=text;while(pending.length>=750000){const raw=pending.slice(0,750000);pending=pending.slice(750000);const p={index:parts.length,offset,...identity(raw),path:"source/runtime.part-"+String(parts.length).padStart(3,"0")+".hepta"};await capture(p.path,raw);parts.push(p);offset+=raw.length;}}
 await emit(header);for(const n of aggregateOrder)await emit(definitions.get(n).body);
 if(pending){const p={index:parts.length,offset,...identity(pending),path:"source/runtime.part-"+String(parts.length).padStart(3,"0")+".hepta"};await capture(p.path,pending);parts.push(p);offset+=pending.length;}
 const source=newHash.finish();need(offset===source.bytes,"complete new runtime part EOF");
 const oldByName=new Map(units.map(p=>[p.name,p])),unitRows=nextUnits.map(p=>({name:p.name,path:"units/"+p.name+".hepta",source:p.identity,functions:p.rows.filter(r=>!r.external).length,signatures:p.rows.length,blocks:p.blocks,instructions:p.instructions,exports:p.exports,imports:Object.fromEntries(p.rows.filter(r=>r.external).map(r=>[r.name,[r.ABI.parameters,r.ABI.results,r.ABI.effects]])),complete_defined_function_order:p.rows.filter(r=>!r.external).map(r=>r.name)}));
 const storage=nextUnits.map((p,i)=>({ordinal:i,name:p.name,path:"units/"+p.name+".hepta",...identity(nextRaw[p.name]),identity_kind:"complete_derived_SOURCE_identity_not_native_receipt",whole_readback:false}));
 const coreRows=nextUnits.filter(p=>p.name!=="rng03"&&p.name!=="owners");
 const manifest={name:I.profile,runtime:{blocks:coreRows.reduce((n,p)=>n+p.blocks,0),functions:3924,instructions:coreRows.reduce((n,p)=>n+p.instructions,0),path:"runtime.hepta",sha256:source.sha256},schema:"heptatorch.complete-runtime-source.v1",units:storage.map(p=>({name:p.name,path:p.path,sha256:p.sha256}))};
 const manifestRaw=JSON.stringify(manifest,null,2)+"\n";
 const nextPlan={...plan,profile:I.profile,status:"PASS_OPTIMIZER_CONFIG_AND_IMPORT_SOURCE_ONLY",parent_source:{source_namespace:"tools/current_runtime/main3908_module_state_v1",complete_plan:I.parent_plan.whole,identity:plan.source},source,complete_function_count:3924,complete_core_bodies_matched:3924,total_call_sites:graph.all_calls,predicted_external_call_sites:graph.external_calls,global_exports:nextUnits.reduce((n,p)=>n+p.exports.length,0),total_native_defined_functions:nextUnits.reduce((n,p)=>n+p.rows.filter(r=>!r.external).length,0),complete_import_declarations_checked:nextUnits.reduce((n,p)=>n+p.rows.filter(r=>r.external).length,0),complete_grouping:coreRows.map(p=>p.exports),whole_original_topological_function_order:ordered,unit_roster:unitRows,unit_storage_receipts:storage,manifest,manifest_raw:manifestRaw,manifest_identity:U.identity(manifestRaw),module_dependencies:graph.complete_module_dependencies,complete_unit_call_metrics:graph.complete_units,source_call_prediction:{all_calls:graph.all_calls,external_calls:graph.external_calls,original_strict_threshold:32768,original_global_prediction_accepted:true,actual_ELF_relocation_rows_received:false},native_linker_requirement:{actual_binary_identity:null,actual_full_native_receipt_required:true,qualification:"HOLD",reason:"New optimizer config source requires independent compiler/linker/ELF/stack/numerical/Owner qualification; no prior image is inherited."},optimizer_config:{schema:"heptatorch.optimizer-config60201.source.v1",parent_composition:I.parent_checkpoint,opcode:60201,groups_maximum:1024,complete_runtime_parts:parts,new_functions:added.map(r=>r.name),moved_unchanged_function:{name:movedName,from:moved.unit,to:definitions.get(movedName).unit,body:moved.identity,ABI:moved.ABI,incoming},state_import_complete:true,state_import_source_only:true,state_import_opcode:60202,additional_whole_relocation:{name:stateMoveName,from:stateMove.unit,to:definitions.get(stateMoveName).unit,body:stateMove.identity,ABI:stateMove.ABI,incoming:stateIncoming},native_qualification:null}};
 for(const d of deltas)await capture("units/"+d.name+".hepta",d.complete_after);
 await capture("manifest.json",manifestRaw);await capture("plan.json",JSON.stringify(nextPlan,null,2)+"\n");
 await capture("complete-unit-derivation.json",JSON.stringify({schema:"heptatorch.optimizer-config60201.complete-derivation.v1",units:deltas,router:K.complete_router_derivation,new_bodies:bodySources,moved:{name:movedName,complete_body:moved.body,old_unit:moved.unit,new_unit:definitions.get(movedName).unit,complete_incoming:incoming},state_import_derivation:K.state_import_derivation,additional_whole_relocation:{name:stateMoveName,complete_body:stateMove.body,old_unit:stateMove.unit,new_unit:definitions.get(stateMoveName).unit,complete_incoming:stateIncoming},all_original_ABIs_preserved:true,all_original_noncommand_bodies_preserved:true,whole_support_units_unchanged:true},null,2)+"\n");
 await capture("complete-graph.json",JSON.stringify(graph,null,2)+"\n");
 const report={schema:"heptatorch.optimizer-config60201.complete-source-result.v1",status:"PASS_SOURCE_ONLY_NATIVE_DISABLED",parent_source:plan.source,source,core_functions:3924,all_calls:graph.all_calls,external_calls:graph.external_calls,objects:64,changed_units:deltas.map(d=>({name:d.name,before:d.before,after:d.after})),unchanged_whole_units:64-deltas.length,complete_original_DFS:ordered,complete_aggregate_definition_order:aggregateOrder,complete_read_roster:reads,complete_checks:checks,actual_Python:false,actual_compiler:false,actual_native:false,native_image:null};
 await capture("source-result.json",JSON.stringify(report,null,2)+"\n");
 return {report,plan:nextPlan};
}