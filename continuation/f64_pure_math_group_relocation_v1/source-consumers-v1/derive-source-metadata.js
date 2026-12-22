"use strict";
function createPureMathSourceMetadata(U) {
 const cp=x=>JSON.parse(JSON.stringify(x));
 const sort=x=>Array.isArray(x)?x.map(sort):x&&typeof x==="object"?Object.fromEntries(Object.keys(x).sort().map(k=>[k,sort(x[k])])):x;
 const eq=(a,b)=>JSON.stringify(sort(a))===JSON.stringify(sort(b));
 const enc=x=>JSON.stringify(x,null,2)+"\n";
 const pin=p=>({blob_sha:p.blob_sha,bytes:p.bytes,sha256:p.sha256});
 const withPath=(path,p)=>({path,...pin(p)});
 function run(B) {
  const checks=[];const need=(v,m)=>{if(!v)throw Error("pure-math SOURCE metadata: "+m);checks.push(m);};
  const take=k=>{const r=B[k];need(r&&typeof r.raw==="string"&&eq(U.identity(r.raw),pin(r.pin)),"whole "+k);return r.raw;};
  const S=JSON.parse(take("source")),I=JSON.parse(take("interface")),oldPlan=JSON.parse(take("old_plan")),
   formalPlan=JSON.parse(take("formal_plan")),K=JSON.parse(take("component")),A=JSON.parse(take("authored")),
   R=JSON.parse(take("ready")),unitInverse=JSON.parse(take("unit_inverse")),oldManifest=JSON.parse(take("manifest"));
  take("composer");take("composer_input");
  const prefix="tools/current_runtime/main3908_unified_f64_mse_scalar_view44_v1";
  need(eq(S.complete_source_identity,formalPlan.source)&&eq(S.complete_source_identity,R.complete_inverse.whole_current_aggregate_byte_identical),"whole aggregate remains exactly the same");
  need(eq(S.complete_plan_identity,U.identity(B.old_plan.raw))&&eq(oldPlan.source,S.complete_source_identity),"fixed prior complete plan");
  need(K.replacements.length===12&&K.replacements.reduce((n,r)=>n+r.edits.length,0)===26&&K.additions.length===0&&K.moves.length===7,"actual cumulative12/26/0/7");
  need(A.moves.length===6&&A.replacements.length===0&&A.additions.length===0,"six unchanged mathematical moves only");
  const oldK=cp(K);oldK.moves=oldK.moves.slice(0,1);delete oldK.pure_math_group_revision;
  need(eq(U.identity(enc(oldK)),pin(S.canonical_component)),"complete canonical placement inverse to R4");
  need(eq(K.moves.slice(1),A.moves),"all six complete authored move rows and ABIs");
  const names=A.moves.map(m=>m.name),changed=R.population.current_changed_units.map(r=>r.name);
  need(new Set(names).size===6&&eq(changed,K.pure_math_group_revision.expected_changed_current_units),"exact changed homes");
  const order=K.pure_math_group_revision.complete_module_order;
  need(order.length===64&&new Set(order).size===64&&eq(order,A.complete_module_order)&&eq(order,formalPlan.pure_math_group_revision.complete_module_order),"actual formal module order");
  need(eq([...order].sort(),S.complete_units.map(x=>x.name).sort()),"complete64 module inventory retained");
  const formalByName=Object.fromEntries(formalPlan.unit_roster.map(r=>[r.name,r]));
  const oldByName=Object.fromEntries(S.complete_units.map(r=>[r.name,r]));
  const units=order.map(name=>{
   if(!changed.includes(name)){need(eq(formalByName[name].source,oldByName[name]),"unchanged complete source pin "+name);return cp(oldByName[name]);}
   const raw=take("unit:"+name),want=formalByName[name].source;
   need(eq(U.identity(raw),pin(want))&&eq(U.identity(raw),pin(R.population.current_changed_units.find(r=>r.name===name).after)),"whole formal unit "+name);
   return {path:prefix+"/units/"+name+".hepta",name,...U.identity(raw)};
  });
  need(units.filter(p=>!eq(pin(p),pin(oldByName[p.name]))).length===4,"exactly four whole changed units relative to R4");
  need(unitInverse.length===64&&unitInverse.filter(x=>x.whole_unchanged).length===60,"whole formal R4 inverse population");
  for(const row of unitInverse)need(eq(row.before,pin(oldByName[row.name]))&&eq(row.after,pin(units.find(p=>p.name===row.name)))&&row.whole_current_reconstructed===true,"actual before/after inverse row "+row.name);
  const parentByName=Object.fromEntries(S.parent4005_scalar_binding.parent_units.map(r=>[r.name,r]));
  for(const name of changed)need(eq(parentByName[name],oldByName[name]),"each relocation before unit equals immutable scalar parent "+name);
  const changedFromScalar=units.filter(p=>!eq(pin(p),pin(parentByName[p.name]))).map(p=>p.name);
  const complete_counts={core_functions:4005,native_definitions:4033,global_exports:4016,
   all_calls:formalPlan.complete_counts.all_calls,external_calls:formalPlan.complete_counts.external_calls,
   objects:64,changed_units:changedFromScalar.length,whole_unchanged_units:64-changedFromScalar.length};
  need(eq(formalPlan.complete_counts,{core_functions:4005,native_definitions:4033,global_exports:4016,units:64,all_calls:45255,external_calls:31700}),"formal main full population");
  need(complete_counts.changed_units===11&&complete_counts.whole_unchanged_units===53,"derived cumulative scalar-parent whole population");
  const qualification={core_functions:4005,native_definitions:4034,global_exports:4017,all_calls:formalPlan.qualification_calls.all_calls,external_calls:formalPlan.qualification_calls.external_calls,objects:64};
  need(qualification.all_calls===45263&&qualification.external_calls===31707&&eq(formalPlan.qualification_calls.storage,S.owners_probe_storage),"separate real probe population");
  const moves=K.moves.map(r=>({name:r.name,from_unit:r.from_unit,to_unit:r.to_unit,identity:cp(r.identity),ABI:{parameters:cp(r.ABI.parameters),results:cp(r.ABI.results),effects:[...r.ABI.effects].sort()}}));
  const packing=cp(S.packing_strategy);packing.name="preserve4005-bodies-view44-seven-intact-moves-v1";
  packing.changed_units=changedFromScalar;packing.whole_unchanged_units=complete_counts.whole_unchanged_units;packing.old_function_moves=moves.length;packing.complete_function_moves=moves;
  packing.complete_module_order=cp(order);
  packing.unit_export_order="complete original export order, removing exact outgoing moves and appending exact incoming moves";
  need(eq(packing.hard_limits,S.packing_strategy.hard_limits)&&eq(packing.legacy_heuristic,S.packing_strategy.legacy_heuristic),"whole hard limits and independent legacy profiles unchanged");
  const revision={
   schema:"heptatorch.mse4005.pure-math-six-move-canonical-revision.v1",
   parent_source_contract:withPath(prefix+"/contract.json",B.source.pin),parent_source:cp(S.complete_source_identity),
   parent_plan:cp(S.complete_plan_identity),parent_plan_manifest:cp(S.complete_plan_manifest),
   parent_source_interface:cp(S.source_interface),parent_source_publication:"0f65949fafdec90976b30d1bce92a4d6ad5b9f9d",
   authored_component:withPath("tools/current_runtime/main3908_f64_pure_math_group_relocation_v1/component.json",B.authored.pin),
   formal_component:withPath("tools/current_runtime/main3908_f64_pure_math_group_relocation_v1/formal-component.json",B.component.pin),
   formal_composer:withPath("tools/current_runtime/main3908_f64_pure_math_group_relocation_v1/compose-formal-v2.js",B.composer.pin),
   formal_input:withPath("continuation/f64_pure_math_group_relocation_v1/formal-v2/complete-input.json",B.composer_input.pin),
   formal_plan:pin(B.formal_plan.pin),formal_plan_manifest:R.complete_inverse.formal_plan.manifest,
   complete_module_order:cp(order),changed_current_units:cp(changed),whole_unchanged_current_units:60,
   complete_current_functions_unchanged:4033,complete_current_call_targets_unchanged:45255,
   new_whole_body_moves:6,body_edits:0,new_functions:0,
   cumulative_inverse_census:{replacements:12,exact_edits:26,additions:0,moves:7},
   complete_current_parent_unit_and_aggregate_inverse:true,actual_CPython:false,actual_compiler:false,actual_native:false,actual_Torch:false,old_qualification_transferred:false
  };
  const nextI=cp(I);
  nextI.canonical_component=withPath(prefix+"/placement-component.json",B.component.pin);
  nextI.constructor=cp(revision.formal_composer);nextI.constructor_input=cp(revision.formal_input);
  nextI.complete_units=cp(units);nextI.complete_counts=cp(complete_counts);
  nextI.qualification_probe=cp(R.graph.probe);nextI.complete_graph_identities={main:cp(R.graph.main.complete_graph),probe:cp(R.graph.probe.complete_graph)};
  nextI.changed_units=cp(changedFromScalar);nextI.old_function_moves=7;nextI.complete_function_moves=cp(moves);
  need(R.complete_return.checks===61834&&R.complete_return.status==="PASS_COMPLETE_SUCCESSOR_SOURCE_IMAGE","exact already captured formal SOURCE result");
  nextI.source_checks=R.complete_return.checks;nextI.pure_math_group_revision=cp(revision);
  const interfaceRaw=enc(nextI),interfacePin=withPath(prefix+"/source-candidate-interface.json",U.identity(interfaceRaw));
  const plan=cp(oldPlan);
  plan.source_interface=cp(interfacePin);plan.canonical_component=cp(nextI.canonical_component);
  plan.complete_counts=cp(formalPlan.complete_counts);plan.qualification_calls=cp(formalPlan.qualification_calls);
  plan.placements=cp(formalPlan.placements);plan.old_function_moves=7;plan.complete_function_moves=cp(formalPlan.complete_function_moves);
  plan.original_physical_unit_order=cp(order);
  plan.unit_roster=units.map(p=>{const r=cp(formalByName[p.name]);r.source=cp(p);return r;});
  const providerByName=Object.fromEntries(formalPlan.complete_provider_ABIs.map(r=>[r.name,r]));
  plan.complete_provider_ABIs=plan.unit_roster.flatMap(r=>r.exports.map(name=>{
   const p=providerByName[name];need(p&&p.unit===r.name,"actual relocated exported ABI provider "+name);return cp(p);
  }));
  need(plan.complete_provider_ABIs.length===4016&&new Set(plan.complete_provider_ABIs.map(p=>p.name)).size===4016,"complete ordered exported ABI set");
  plan.pure_math_group_revision=cp(revision);
  need(eq(plan.whole_current_aggregate_definition_order,oldPlan.whole_current_aggregate_definition_order)&&eq(plan.whole_current_topological_function_order,oldPlan.whole_current_topological_function_order),"aggregate and complete function DFS unchanged");
  const total=(key)=>plan.unit_roster.reduce((n,r)=>n+r.metrics[key],0);
  need(total("all_calls")===45255&&total("external_calls")===31700&&total("definitions")===4033,"all64 exact metric sum");
  const positions=Object.fromEntries(order.map((n,i)=>[n,i]));
  for(const r of plan.unit_roster)for(const x of r.imports){
   const p=providerByName[x.name];need(p&&positions[p.unit]<positions[r.name]&&eq(p.ABI,x.ABI),"full earlier physical provider "+r.name+"/"+x.name);
  }
  const parentRestore={
   schema:"heptatorch.pure-math-current-plan-reconstruction.v1",
   parent_source:cp(S.complete_source_identity),parent_contract:pin(B.source.pin),parent_plan:pin(B.old_plan.pin),
   parent_component:pin(S.canonical_component),parent_units:cp(S.complete_units),
   current_module_order:cp(order),current_changed_units:cp(changed),
   complete_unit_inverses:cp(unitInverse),old_unit_order:oldPlan.unit_roster.map(r=>r.name),
   original_provider_order:oldPlan.complete_provider_ABIs.map(r=>r.name),
   old_changed_unit_rows:oldPlan.unit_roster.filter(r=>changed.includes(r.name)).map(cp),
   old_source_interface:cp(oldPlan.source_interface),old_complete_counts:cp(oldPlan.complete_counts),
   old_qualification_calls:cp(oldPlan.qualification_calls),old_component:cp(oldPlan.canonical_component),
   old_moves:oldPlan.old_function_moves,old_complete_moves:cp(oldPlan.complete_function_moves),
   moved_providers:A.moves.map(m=>({name:m.name,from_unit:m.from_unit,to_unit:m.to_unit}))
  };
  const back=restorePlan(plan,parentRestore);
  need(enc(back)===B.old_plan.raw,"complete prior R4 plan reconstructed byte-for-byte");
  const planRaw=enc(plan),planPin=U.identity(planRaw);
  const manifest=cp(oldManifest);manifest.units=units.map(p=>({name:p.name,path:"units/"+p.name+".hepta",sha256:p.sha256}));
  need(eq(manifest.runtime,oldManifest.runtime),"whole aggregate runtime geometry and identity unchanged");
  return {schema:"heptatorch.pure-math-canonical-source-metadata.v1",checks:checks.length,complete_checks:checks,
   metadata:{complete_counts,qualification,packing,revision,units,moves,parentRestore},
   interface:{raw:interfaceRaw,pin:interfacePin},plan:{raw:planRaw,pin:planPin},
   manifest:{raw:enc(sort(manifest)),pin:withPath(prefix+"/manifest.json",U.identity(enc(sort(manifest))))},
   prior_component:{raw:enc(oldK),pin:pin(S.canonical_component)},
   actual_CPython:false,actual_compiler:false,actual_native:false,complete_graph_rerun:false};
 }
 function restorePlan(plan,R) {
  const old=cp(plan),map=Object.fromEntries(old.unit_roster.map(r=>[r.name,r]));
  for(const row of R.old_changed_unit_rows)map[row.name]=cp(row);
  old.unit_roster=R.old_unit_order.map(n=>map[n]);old.original_physical_unit_order=cp(R.old_unit_order);
  const providers=Object.fromEntries(old.complete_provider_ABIs.map(r=>[r.name,r]));
  for(const m of R.moved_providers){old.placements[m.name]=m.from_unit;providers[m.name].unit=m.from_unit;}
  old.complete_provider_ABIs=R.original_provider_order.map(n=>providers[n]);
  old.source_interface=cp(R.old_source_interface);old.canonical_component=cp(R.old_component);
  old.complete_counts=cp(R.old_complete_counts);old.qualification_calls=cp(R.old_qualification_calls);
  old.old_function_moves=R.old_moves;old.complete_function_moves=cp(R.old_complete_moves);
  delete old.pure_math_group_revision;
  return old;
 }
 return Object.freeze({run,restorePlan});
}