async function composeTypedOptimizerState(I,readWhole,capture,U,G,S,SHA) {
 "use strict";
 const identity=raw=>({blob_sha:G(raw,U),...U.identity(raw)});
 const canonical=x=>x===null||typeof x!=="object"?JSON.stringify(x):Array.isArray(x)?"["+x.map(canonical).join(",")+"]":"{"+Object.keys(x).sort().map(k=>JSON.stringify(k)+":"+canonical(x[k])).join(",")+"}";
 const equal=(a,b)=>canonical(a)===canonical(b),checks=[],reads=[];
 function need(ok,label){if(!ok)throw Error(label);checks.push({label,pass:true});}
 async function read(p,label){const raw=await readWhole(p);need(equal(identity(raw),{blob_sha:p.blob_sha,bytes:p.bytes,sha256:p.sha256}),"whole "+label);reads.push({label,...identity(raw)});return raw;}
 const C=JSON.parse(await read(I.parent_contract,"complete3924 source contract"));
 const pm=JSON.parse(await read(I.parent_plan_manifest,"complete plan manifest"));
 let planRaw="";for(const pin of pm.ordered_parts)planRaw+=await read(pin,"plan/"+pin.ordinal);
 need(equal(identity(planRaw),{blob_sha:pm.logical_output.blob_sha,bytes:pm.logical_output.bytes,sha256:pm.logical_output.sha256}),"complete plan reassembly");
 const P=JSON.parse(planRaw);planRaw=null;
 need(P.complete_function_count===3924&&P.total_call_sites===43728&&P.predicted_external_call_sites===32638&&P.units_planned===64&&equal(P.source,C.source),"entire fixed parent graph");
 const inherited=JSON.parse(await read(I.parent_aggregate_order,"original3919 aggregate definition order"));
 const aggregateOrder=[...inherited.complete_aggregate_definition_order,...P.optimizer_config.new_functions];
 need(aggregateOrder.length===3924&&new Set(aggregateOrder).size===3924,"entire original definition order reconstructed from exact original composer");
 const afterBody=await read(I.after_body,"typed60202 complete successor");
 const patch=JSON.parse(await read(I.body_derivation,"complete60202 two-edit inverse"));
 need(patch.after===afterBody&&patch.edits.length===2,"exact declared typed delta");
 let forward=patch.before;for(const e of patch.edits){need(forward.split(e.before).length===2,"unique whole edit/"+e.label);forward=forward.replace(e.before,e.after);}
 let inverse=afterBody;for(const e of patch.edits.slice().reverse()){need(inverse.split(e.after).length===2,"unique reverse edit/"+e.label);inverse=inverse.replace(e.after,e.before);}
 need(forward===afterBody&&inverse===patch.before,"whole function forward/inverse");
 const units=[],raws={},defs=new Map(),providers=new Map();
 for(const pin of C.complete_units){
  const raw=await read(pin,"unit/"+pin.name),p=S.parse(raw);
  need(p.name===({rng03:"tensor_rng_frozen03",owners:"tensor_generator_owners01"}[pin.name]??pin.name),"physical module name/"+pin.name);
  p.name=pin.name;units.push(p);raws[p.name]=raw;
  const old=P.unit_roster.find(r=>r.name===p.name);need(old&&equal(old.source,p.identity)&&equal(old.complete_defined_function_order,p.rows.filter(r=>!r.external).map(r=>r.name)),"complete parent unit/plan/"+p.name);
  for(const r of p.rows.filter(r=>!r.external&&p.exports.includes(r.name))){
   need(!providers.has(r.name),"unique provider/"+r.name);
   const row={...r,body:S.body(raw,r),unit:p.name};providers.set(r.name,row);
   if(!["rng03","owners"].includes(p.name))defs.set(r.name,row);
  }
 }
 const oldHash=SHA.create(),header="hia-asm.v1 hepta.hia.program.v8 heptatorch_runtime\n";
 oldHash.update(U.utf8(header));for(const n of aggregateOrder){need(defs.has(n),"whole aggregate body/"+n);oldHash.update(U.utf8(defs.get(n).body));}
 need(equal(oldHash.finish(),C.source),"entire parent aggregate bytes, not only graph equality");
 const name="optimizer_state60202_command",before=defs.get(name);
 need(before.body===patch.before&&before.unit==="main_callforward_3908_v1_59","fixed original60202 body and placement");
 const parsed=S.parse("hia-asm.v1 hepta.hia.program.v8 single\n"+afterBody,false).rows;
 need(parsed.length===1&&parsed[0].name===name&&equal(parsed[0].ABI,before.ABI),"same complete typed ABI");
 const replacement={...parsed[0],unit:before.unit,body:afterBody};defs.set(name,replacement);providers.set(name,replacement);
 const rng=new Set(units[0].exports),done=new Set(),active=new Set(),order=[];
 function visit(n){if(rng.has(n))return;need(defs.has(n),"defined callee/"+n);if(done.has(n))return;need(!active.has(n),"acyclic function/"+n);active.add(n);for(const c of [...new Set(defs.get(n).calls)].sort())visit(c);active.delete(n);done.add(n);order.push(n);}
 for(const n of aggregateOrder)visit(n);
 need(order.length===3924&&equal(order,P.whole_original_topological_function_order),"original deterministic DFS recomputed, exact order retained");
 const positions=new Map(order.map((n,i)=>[n,i])),unitPositions=new Map(units.map((p,i)=>[p.name,i])),next=[],nextRaw={},deltas=[];
 for(const p of units){
  if(["rng03","owners"].includes(p.name)){next.push(p);nextRaw[p.name]=raws[p.name];continue;}
  const names=[...defs].filter(([,r])=>r.unit===p.name).map(([n])=>n).sort((a,b)=>positions.get(a)-positions.get(b)),local=new Set(names);
  const imports=[...new Set(names.flatMap(n=>defs.get(n).calls))].filter(n=>!local.has(n)).sort();
  const declarations=imports.map(n=>{const r=providers.get(n);need(r&&unitPositions.get(r.unit)<unitPositions.get(p.name),"full forward provider/ABI "+p.name+"/"+n);return r.header.replace(/entry\([^)]*\)\n$/,"external()\n");}).join("");
  const raw="hia-asm.v1 hepta.hia.program.v8 "+p.name+"\nexports("+names.join(",")+")\n"+declarations+names.map(n=>defs.get(n).body).join("");
  const q=S.parse(raw);need(q.rows.filter(r=>!r.external).length<=65&&q.blocks<=1000&&q.instructions<=3600,"unchanged packing "+p.name);
  next.push(q);nextRaw[p.name]=raw;
  if(raw!==raws[p.name])deltas.push({name:p.name,before:identity(raws[p.name]),after:identity(raw),complete_before:raws[p.name],complete_after:raw});
 }
 const graph=S.graph(next);
 need(graph.complete_core_definitions.length===3924&&graph.all_calls===43729&&graph.external_calls===32639&&graph.external_calls<32768,"entire64 graph and strict cap");
 need(deltas.length===1&&deltas[0].name==="main_callforward_3908_v1_59","one changed unit,63 exact whole beforeimages");
 for(const p of units)for(const row of p.rows.filter(r=>!r.external)){
  const q=next.find(v=>v.name===p.name),nextRow=q.rows.find(r=>r.name===row.name&&!r.external);
  need(nextRow&&equal(row.ABI,nextRow.ABI),"every complete typed ABI/"+p.name+"/"+row.name);
  if(row.name!==name)need(S.body(nextRaw[p.name],nextRow)===S.body(raws[p.name],row),"every unchanged whole body/"+p.name+"/"+row.name);
 }
 const d=deltas[0];need(d.complete_after.replace(afterBody,patch.before)===d.complete_before,"entire changed-unit inverse");
 const oldAdam=JSON.parse(await read(I.reconciliation_result,"complete27 lower Adam reconciliation"));
 need(oldAdam.complete_adam_comparisons.length===27,"original27 selected kernels");
 const reused=[];
 for(const r of oldAdam.complete_adam_comparisons){const own=defs.get(r.name);need(own&&own.body===r.own_body&&equal(identity(own.body),r.own_identity),"whole preserved lower Adam/"+r.name);reused.push({name:r.name,unit:own.unit,identity:own.identity,ABI:own.ABI,complete_body:own.body});}
 const newHash=SHA.create(),parts=[];let pending="",offset=0;
 async function emit(s){newHash.update(U.utf8(s));pending+=s;while(pending.length>=750000){const raw=pending.slice(0,750000);pending=pending.slice(750000);const pin={ordinal:parts.length,offset,path:"source/runtime.part-"+String(parts.length).padStart(3,"0")+".hepta",...identity(raw)};await capture(pin.path,raw);parts.push(pin);offset+=raw.length;}}
 await emit(header);for(const n of aggregateOrder)await emit(defs.get(n).body);
 if(pending){const pin={ordinal:parts.length,offset,path:"source/runtime.part-"+String(parts.length).padStart(3,"0")+".hepta",...identity(pending)};await capture(pin.path,pending);parts.push(pin);offset+=pending.length;}
 const source=newHash.finish();need(offset===source.bytes&&source.bytes===C.source.bytes+afterBody.length-patch.before.length&&parts.length===18,"complete new aggregate EOF");
 const storage=next.map((p,i)=>({ordinal:i,name:p.name,path:"units/"+p.name+".hepta",...identity(nextRaw[p.name]),identity_kind:"complete_SOURCE_only_not_native_receipt",whole_readback:false}));
 const core=next.filter(p=>!["rng03","owners"].includes(p.name));
 const manifest={schema:"heptatorch.complete-runtime-source.v1",name:I.profile,runtime:{path:"runtime.hepta",sha256:source.sha256,functions:3924,blocks:core.reduce((n,p)=>n+p.blocks,0),instructions:core.reduce((n,p)=>n+p.instructions,0)},units:storage.map(p=>({name:p.name,path:p.path,sha256:p.sha256}))};
 const manifestRaw=JSON.stringify(manifest,null,2)+"\n";
 const unitRows=next.map(p=>({name:p.name,path:"units/"+p.name+".hepta",source:p.identity,functions:p.rows.filter(r=>!r.external).length,signatures:p.rows.length,blocks:p.blocks,instructions:p.instructions,exports:p.exports,imports:Object.fromEntries(p.rows.filter(r=>r.external).map(r=>[r.name,[r.ABI.parameters,r.ABI.results,r.ABI.effects]])),complete_defined_function_order:p.rows.filter(r=>!r.external).map(r=>r.name)}));
 const plan={...P,prefix:I.prefix,profile:I.profile,status:"PASS_TYPED_OPTIMIZER_SOURCE_ONLY",parent_source:{contract:I.parent_contract,complete_plan:pm.logical_output,source:C.source},source,total_call_sites:graph.all_calls,predicted_external_call_sites:graph.external_calls,complete_import_declarations_checked:next.reduce((n,p)=>n+p.rows.filter(r=>r.external).length,0),complete_grouping:core.map(p=>p.exports),whole_original_topological_function_order:order,unit_roster:unitRows,unit_storage_receipts:storage,manifest,manifest_raw:manifestRaw,manifest_identity:U.identity(manifestRaw),module_dependencies:graph.complete_module_dependencies,complete_unit_call_metrics:graph.complete_units,source_call_prediction:{all_calls:graph.all_calls,external_calls:graph.external_calls,original_strict_threshold:32768,original_global_prediction_accepted:true,actual_ELF_relocation_rows_received:false},native_linker_requirement:{actual_binary_identity:null,actual_full_native_receipt_required:true,qualification:"HOLD",reason:"New typed60202 source needs its own compiler/linker/ELF/stack and all original F32 plus typed Adam actual comparisons."},optimizer_config:{...P.optimizer_config,complete_runtime_parts:parts,native_qualification:null},typed_state:{opcode:60202,algorithm0_parameter_dtype:[0],algorithm2_parameter_dtype:[0,4],moment_dtype:"exact parameter dtype",adam_step_dtype:[0,4],step_policy:"independent pinned Torch2.15 scalar dtype policy",complete_body:identity(afterBody),all27_lower_Adam_bodies_unchanged:true,one_changed_unit:true,actual_native:false}};
 await capture("units/"+d.name+".hepta",d.complete_after);
 await capture("manifest.json",manifestRaw);
 await capture("plan.json",JSON.stringify(plan,null,2)+"\n");
 await capture("complete-unit-derivation.json",JSON.stringify({schema:"heptatorch.typed-optimizer.complete-unit-derivation.v1",units:deltas,body_derivation:patch,whole_inverse:true,all_original_ABIs_preserved:true,all_other3951_native_bodies_preserved:true,whole_Owner_and_rng_unchanged:true},null,2)+"\n");
 await capture("complete-graph.json",JSON.stringify(graph,null,2)+"\n");
 await capture("complete-reused-adam27.json",JSON.stringify({schema:"heptatorch.typed-optimizer.complete-reused-adam27.v1",functions:reused,actual_native:false},null,2)+"\n");
 const report={schema:"heptatorch.typed-optimizer.complete-source-result.v1",status:"PASS_SOURCE_ONLY_NATIVE_HOLD",parent_source:C.source,source,core_functions:3924,all_calls:graph.all_calls,external_calls:graph.external_calls,objects:64,changed_units:deltas.map(x=>({name:x.name,before:x.before,after:x.after})),whole_unchanged_units:63,complete_original_DFS_recomputed:true,whole_topology_unchanged:true,complete_read_roster:reads,complete_checks:checks,actual_Python:false,actual_compiler:false,actual_native:false,actual_Torch:false,native_image:null};
 await capture("source-result.json",JSON.stringify(report,null,2)+"\n");
 return{report,plan};
}