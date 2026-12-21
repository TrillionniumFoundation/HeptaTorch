"use strict";
async function composeModuleStateImage(I, readWhole, capture, U, T, G, S, SHA) {
 const checks=[],reads=[], identity=s=>({blob_sha:G.gitBlob(T.encode(s)),...U.identity(s)});
 const canon=x=>x===null||typeof x!=="object"?JSON.stringify(x):Array.isArray(x)?"["+x.map(canon).join(",")+"]":"{"+Object.keys(x).sort().map(k=>JSON.stringify(k)+":"+canon(x[k])).join(",")+"}";
 const eq=(a,b)=>canon(a)===canon(b);
 function need(ok,label){if(!ok)throw Error(label);checks.push({label,pass:true});}
 function same(a,b){return a.bytes===b.bytes&&a.sha256===b.sha256;}
 async function read(p,label){const raw=await readWhole(p),got=identity(raw);need(eq(got,{blob_sha:p.blob_sha,bytes:p.bytes,sha256:p.sha256}),"whole immutable "+label);reads.push({label,...got});return raw;}
 const manifestRaw=await read(I.exp_plan_manifest,"exp-plan-manifest"),manifest=JSON.parse(manifestRaw);
 let planRaw="";for(const p of manifest.parts)planRaw+=await read(p,"exp-plan-part/"+p.index);
 need(same(U.identity(planRaw),manifest.whole),"complete Exp plan");const plan=JSON.parse(planRaw);planRaw=null;
 need(plan.complete_function_count===3908&&plan.units_planned===64&&plan.total_call_sites===43561&&plan.predicted_external_call_sites===32729,"exact existing Exp source population");
 const modelRaw=await read(I.exp_model,"exp-model"),model=JSON.parse(modelRaw),kernels=await read(I.kernels,"copy-kernels"),router=await read(I.router,"copy-router"),forwarders=await read(I.forwarders,"local-forwarders");
 const units=[],oldRaw={},definitions=new Map(),providers=new Map();
 function core(p){return p.name!=="rng03"&&p.name!=="owners";}
 function rowValue(p){return {name:p.name,path:"units/"+p.name+".hepta",source:p.identity,functions:p.rows.filter(r=>!r.external).length,signatures:p.rows.length,blocks:p.blocks,instructions:p.instructions,exports:p.exports,imports:Object.fromEntries(p.rows.filter(r=>r.external).map(r=>[r.name,[r.ABI.parameters,r.ABI.results,r.ABI.effects]])),complete_defined_function_order:p.rows.filter(r=>!r.external).map(r=>r.name)};}
 need(I.exp_units.length===64&&eq(I.exp_units,plan.unit_storage_receipts),"entire pinned64 unit roster");
 for(let i=0;i<64;i++){
  const pin=I.exp_units[i],raw=await read(pin,"unit/"+i+"/"+pin.name),p=S.parse(raw);
  const supportNames={rng03:"tensor_rng_frozen03",owners:"tensor_generator_owners01"};need(p.name===(supportNames[pin.name]??pin.name),"exact declared module name/"+pin.name);p.name=pin.name;
  need(eq(rowValue(p),plan.unit_roster[i]),"whole original unit fields/ABI/order/"+p.name);
  if(I.changed_units.includes(p.name))oldRaw[p.name]=raw;
  for(const r of p.rows.filter(r=>!r.external)){
   if(core(p)){need(!definitions.has(r.name),"unique original core/"+r.name);definitions.set(r.name,{...r,unit:p.name});}
   if(p.exports.includes(r.name)){need(!providers.has(r.name),"unique exported provider/"+r.name);providers.set(r.name,{...r,unit:p.name});}
  }
  units.push(p);
 }
 const oldGraph=S.graph(units);
 need(oldGraph.complete_core_definitions.length===3908&&oldGraph.all_calls===43561&&oldGraph.external_calls===32729,"complete original64 graph under unchanged strict bound");
 const position=new Map(units.map((p,i)=>[p.name,i])),target=I.destination_unit,dest=I.relocation_unit;
 need(target==="main_callforward_3908_v1_60"&&dest==="main_callforward_3908_v1_57"&&eq(I.order_only_units,["main_callforward_3908_v1_05","main_callforward_3908_v1_10","main_callforward_3908_v1_11","main_callforward_3908_v1_12","main_callforward_3908_v1_16"])&&eq(I.changed_units,[...I.order_only_units,dest,target]),"exact seven modules including five whole-body order-only units");
 const moves=I.move_exact_names,incoming=new Map([...definitions.keys()].map(n=>[n,[]]));
 for(const p of units)for(const r of p.rows.filter(r=>!r.external))for(const callee of r.calls)if(incoming.has(callee))incoming.get(callee).push({unit:p.name,function:r.name});
 need(moves.length===10&&new Set(moves).size===10,"exact ten moved definitions");
 for(const n of moves)need(definitions.get(n)?.unit===target&&incoming.get(n).length===0,"zero incoming original movable body in all64 including Owner/"+n);
 const candidateBodies=new Map(),bodyEdits=[],moveRows=[];
 for(const unit of I.changed_units){const p=units.find(x=>x.name===unit);for(const r of p.rows.filter(r=>!r.external))candidateBodies.set(r.name,S.body(oldRaw[unit],r));}
 for(const n of moves){const r=definitions.get(n);moveRows.push({name:n,from:target,to:dest,complete_body:candidateBodies.get(n),body:r.identity,all_original_incoming_callers:[],export_retained:true,ABI:r.ABI});definitions.set(n,{...r,unit:dest});}
 const cmd=candidateBodies.get("command"),alias="state_copy60200_previous_command",previous=cmd.replace("fn command(","fn "+alias+"(");
 need(previous.replace("fn "+alias+"(","fn command(")===cmd,"whole original command rename inverse");
 const newText="hia-asm.v1 hepta.hia.program.v8 module_state_new\n"+kernels+previous+forwarders,added=S.parse(newText,false).rows;
 need(added.length===11&&!added.some(r=>r.external||definitions.has(r.name)),"eleven new exact exported definitions");
 const routerRows=S.parse("hia-asm.v1 hepta.hia.program.v8 module_state_router\n"+router,false).rows;
 need(routerRows.length===1&&routerRows[0].name==="command"&&eq(routerRows[0].ABI,definitions.get("command").ABI),"router original typed ABI");
 candidateBodies.set("command",router);bodyEdits.push({name:"command",kind:"router",before:cmd,after:router});
 for(const r of added){candidateBodies.set(r.name,S.body(newText,r));definitions.set(r.name,{...r,unit:target});providers.set(r.name,{...r,unit:target});}
 const substitutions={getw:"state_copy60200_getw",getr:"state_copy60200_getr",putw:"state_copy60200_putw",reply_error:"state_copy60200_reply_error"},shimNames=new Set(Object.values(substitutions));
 for(const [from,to]of Object.entries(substitutions))need(eq(providers.get(from).ABI,providers.get(to).ABI),"exact local forwarder typed ABI/"+from);
 let replacements=0,changedOldBodies=0;
 for(const [name,before]of candidateBodies){
  if(definitions.get(name).unit!==target||shimNames.has(name))continue;
  const sites=[];const after=before.replace(/\{"function":"(getw|getr|putw|reply_error)"\}/g,(raw,n,at)=>{sites.push({offset:at,before:raw,after:'{"function":"'+substitutions[n]+'"}'});return '{"function":"'+substitutions[n]+'"}';});
  if(sites.length){let inverse=after;for(let k=sites.length-1;k>=0;k--){const e=sites[k];let shifted=e.offset;for(let j=0;j<k;j++)shifted+=sites[j].after.length-sites[j].before.length;if(inverse.slice(shifted,shifted+e.after.length)!==e.after)throw Error("exact inverse token/"+name+"/"+k);inverse=inverse.slice(0,shifted)+e.before+inverse.slice(shifted+e.after.length);}
   need(inverse===before,"complete forwarder body inverse/"+name);bodyEdits.push({name,kind:"typed_local_calls",before,after,sites});candidateBodies.set(name,after);replacements+=sites.length;if(!added.some(r=>r.name===name))changedOldBodies++;}
 }
 for(const [name,raw]of candidateBodies){const p=S.parse("hia-asm.v1 hepta.hia.program.v8 one\n"+raw,false);need(p.rows.length===1&&p.rows[0].name===name,"complete derived body/"+name);const old=definitions.get(name);need(eq(p.rows[0].ABI,old.ABI),"preserved full typed ABI/"+name);definitions.set(name,{...p.rows[0],unit:old.unit});providers.set(name,{...p.rows[0],unit:old.unit});}
 for(const n of moves)need(eq(U.identity(candidateBodies.get(n)),moveRows.find(x=>x.name===n).body),"moved complete bytes unchanged/"+n);
 const repair=model.complete_body_edits;
 need(repair.length===1&&repair[0].name==="expf","single original arithmetic repair retained");
 const originalHash=SHA.create(),expHash=SHA.create(),newHash=SHA.create(),aggregateOrder=[],aggregateRecords=[],newSet=new Set(added.map(r=>r.name));
 let pending="",headerDone=false,consumed=0;
 function consumeBody(raw){
  const parsed=S.parse("hia-asm.v1 hepta.hia.program.v8 one\n"+raw,false),r=parsed.rows[0];if(parsed.rows.length!==1||r.external)throw Error("whole aggregate definition");
  let expRaw=raw;if(r.name==="expf"){need(raw===repair[0].complete_before,"complete old expf beforeimage");expRaw=repair[0].complete_after;}
  const def=definitions.get(r.name);need(def&&!newSet.has(r.name),"original aggregate known unique body/"+r.name);
  const parent=oldGraph.complete_core_definitions.find(x=>x.name===r.name);need(parent&&eq(U.identity(expRaw),parent.identity),"entire original aggregate body matches Exp unit/"+r.name);
  const next=candidateBodies.get(r.name)??expRaw;expHash.update(T.encode(expRaw));newHash.update(T.encode(next));aggregateOrder.push(r.name);
  aggregateRecords.push({name:r.name,original:U.identity(raw),exp:U.identity(expRaw),candidate:U.identity(next)});
 }
 for(let i=0;i<I.original_parts.length;i++){
  const p=I.original_parts[i];need(p.ordinal===i&&p.offset===consumed,"contiguous original source part/"+i);
  const raw=await read(p,"original-aggregate/"+i);consumed+=p.bytes;originalHash.update(T.encode(raw));pending+=raw;
  if(!headerDone){const k=pending.indexOf("\n");need(k>=0&&/^hia-asm\.v1 hepta\.hia\.program\.v8 [A-Za-z_0-9]+\n$/.test(pending.slice(0,k+1)),"whole original aggregate header");const h=pending.slice(0,k+1);expHash.update(T.encode(h));newHash.update(T.encode(h));pending=pending.slice(k+1);headerDone=true;}
  for(;;){const end=pending.indexOf("\nend\n");if(end<0)break;consumeBody(pending.slice(0,end+5));pending=pending.slice(end+5);}
 }
 need(headerDone&&pending===""&&aggregateOrder.length===3908&&new Set(aggregateOrder).size===3908,"complete original aggregate EOF and definition order");
 need(same(originalHash.finish(),I.original_source)&&same(expHash.finish(),plan.source),"exact whole original and Exp aggregate SHA");
 for(const r of added){const raw=candidateBodies.get(r.name);newHash.update(T.encode(raw));aggregateOrder.push(r.name);}
 const candidateSource=newHash.finish(),externalRng=new Set(units[0].exports),ordered=[],done=new Set(),active=new Set();
 function visit(n){if(externalRng.has(n))return;if(!definitions.has(n)||active.has(n))throw Error("missing/cyclic function/"+n);if(done.has(n))return;active.add(n);for(const c of [...new Set(definitions.get(n).calls)].sort())visit(c);active.delete(n);done.add(n);ordered.push(n);}
 for(const n of aggregateOrder)visit(n);
 need(ordered.length===3919&&done.size===3919,"complete original deterministic DFS of all3919 definitions");
 const positions=new Map(ordered.map((n,i)=>[n,i])),orderDeltas=[];
 for(const p of units.filter(core)){const actual=[...definitions].filter(([,r])=>r.unit===p.name).map(([n])=>n).sort((a,b)=>positions.get(a)-positions.get(b));if(!eq(actual,p.exports))orderDeltas.push({unit:p.name,before:p.exports,after:actual});}
 await capture("complete-order-differences.json",JSON.stringify({schema:"heptatorch.module-state-image.order-observation.v1",complete_aggregate_definition_order:aggregateOrder,complete_original_deterministic_DFS:ordered,complete_order_changes:orderDeltas},null,2)+"\n");
 need(orderDeltas.every(x=>I.changed_units.includes(x.unit)),"all changed source unit orders explicitly allowed");
 const nextUnits=[],candidateRaws={},unitDeltas=[];
 for(const p of units){
  if(!I.changed_units.includes(p.name)){nextUnits.push(p);continue;}
  const names=[...definitions].filter(([,r])=>r.unit===p.name).map(([n])=>n).sort((a,b)=>positions.get(a)-positions.get(b)),local=new Set(names),calls=new Set(names.flatMap(n=>definitions.get(n).calls)),imports=[...calls].filter(n=>!local.has(n)).sort();
  const headers=imports.map(n=>{const r=providers.get(n);need(r&&position.get(r.unit)<position.get(p.name),"forward external provider/"+p.name+"/"+n);return r.header.replace(/entry\([^)]*\)\n$/,"external()\n");}).join("");
  const bodies=names.map(n=>{need(candidateBodies.has(n),"whole emitted body available/"+n);return candidateBodies.get(n);}).join("");
  const raw="hia-asm.v1 hepta.hia.program.v8 "+p.name+"\nexports("+names.join(",")+")\n"+headers+bodies,q=S.parse(raw);
  need(q.rows.filter(r=>!r.external).length<=65&&q.blocks<=1000&&q.instructions<=3600,"original full packing limits/"+p.name);
  candidateRaws[p.name]=raw;nextUnits.push(q);
  unitDeltas.push({name:p.name,complete_before:oldRaw[p.name],complete_after:raw,before:identity(oldRaw[p.name]),after:identity(raw),old_header_and_imports:oldRaw[p.name].slice(0,p.first_body_offset),new_header_and_imports:raw.slice(0,q.first_body_offset),old_body_order:p.rows.filter(r=>!r.external).map(r=>r.name),new_body_order:names});
 }
 const graph=S.graph(nextUnits),candidateExports=Object.fromEntries(nextUnits.flatMap(p=>p.exports.map(n=>{const r=p.rows.find(r=>r.name===n&&!r.external);return[n,r.ABI];})));
 need(graph.complete_core_definitions.length===3919&&graph.external_calls<32768,"complete composed3919 strict call bound");
 for(const p of units)for(const n of p.exports)need(eq(candidateExports[n],p.rows.find(r=>r.name===n&&!r.external).ABI),"all original public export roots preserve exact symbol/ABI/"+n);
 for(const p of nextUnits)for(const dep of graph.complete_module_dependencies[p.name])need(position.get(dep)<position.get(p.name),"complete module DAG remains forward/"+p.name+"/"+dep);
 const inverseBodies=new Map(candidateBodies);for(let i=bodyEdits.length-1;i>=0;i--){const e=bodyEdits[i];need(inverseBodies.get(e.name)===e.after,"whole body edit inverse anchor/"+i);inverseBodies.set(e.name,e.before);}
 for(const d of unitDeltas){const inverse=d.old_header_and_imports+d.old_body_order.map(n=>inverseBodies.get(n)).join("");need(inverse===d.complete_before,"complete original unit inverse/"+d.name);d.complete_inverse=inverse;}
 const changedCore=graph.complete_core_definitions.filter(r=>{const old=oldGraph.complete_core_definitions.find(x=>x.name===r.name);return old&&!eq(old.identity,r.identity);}).map(r=>r.name);
 need(nextUnits.filter(p=>!I.changed_units.includes(p.name)).length===57,"fifty-seven complete original unit byte identities retained");
 const costs=graph.complete_units.map(r=>({name:r.name,functions:r.functions,signatures:r.signatures,blocks:r.blocks,instructions:r.instructions,all_calls:r.calls,external_calls:r.external_calls,source:r.identity}));
 const inverse={schema:"heptatorch.module-state-image.complete-seven-unit-derivation.v1",status:"SOURCE_ONLY",parent_source:plan.source,candidate_source:candidateSource,complete_units:unitDeltas,complete_body_edits:bodyEdits,complete_body_relocations:moveRows,complete_new_kernels:kernels,complete_new_router:router,complete_new_forwarders:forwarders,complete_previous_command:previous,complete_original_aggregate_body_bindings:aggregateRecords,complete_old_to_new_export_root_ABI_preserved:true,entrypoint_roots:["entry","step","close"],complete_original_support_units_unchanged:true,actual_native_qualification:null};
 await capture("complete-unit-derivation.json",JSON.stringify(inverse,null,2)+"\n");
 await capture("complete-graph.json",JSON.stringify(graph,null,2)+"\n");
 for(const n of I.changed_units)await capture(n+".hepta",candidateRaws[n]);
 const report={schema:"heptatorch.module-state-image.source-composition.v1",status:"PASS_SOURCE_ONLY_NATIVE_HOLD",input_identity:identity(JSON.stringify(I,null,2)+"\n"),parent_source:plan.source,candidate_source:candidateSource,complete_original_core_function_count:3908,complete_candidate_core_function_count:3919,all_original_export_symbols_and_ABIs_preserved:true,moved_complete_unchanged_bodies:moveRows.map(({complete_body,...x})=>x),new_exported_functions:added.map(r=>r.name),complete_changed_original_bodies:changedCore,rewritten_local_call_tokens:replacements,old_body_rewrite_count:changedOldBodies,all_calls:graph.all_calls,external_calls:graph.external_calls,strict_external_threshold:32768,additional_external_calls_allowed:32767-graph.external_calls,objects:64,unchanged_whole_units:57,complete_unit_costs:costs,complete_unit_order:nextUnits.map(p=>p.name),complete_candidate_grouping:nextUnits.filter(core).map(p=>p.exports),complete_original_DFS:ordered,complete_aggregate_definition_order:aggregateOrder,source_and_object_bytes_limit:1048576,unchanged_packing:{functions:65,blocks:1000,instructions:3600},unchanged_builder_limits:plan.unchanged_original_builder_limits,original_arithmetic_repair:model.complete_body_edits.map(e=>({name:e.name,before:e.before,after:e.after})),SOURCE_only:true,CPython_source_checker_executed:false,compiler_executed:false,linker_executed:false,actual_ELF_stack_qualified:false,actual_native_image:null,Module_adapter_executed:false,Torch_executed:false,global_full_rewrite_qualification:false,complete_read_roster:reads,complete_checks:checks};
 await capture("source-composition.json",JSON.stringify(report,null,2)+"\n");
 return {report,derived_units:candidateRaws,unit_rows:nextUnits.map(rowValue),graph};
}
