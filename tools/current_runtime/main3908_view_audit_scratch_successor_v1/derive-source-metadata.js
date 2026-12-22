"use strict";
function createViewAuditScratchSourceMetadata(U,T) {
 const cp=x=>JSON.parse(JSON.stringify(x)),enc=x=>JSON.stringify(x,null,2)+"\n";
 const sort=x=>Array.isArray(x)?x.map(sort):x&&typeof x==="object"?Object.fromEntries(Object.keys(x).sort().map(k=>[k,sort(x[k])])):x;
 const eq=(a,b)=>JSON.stringify(sort(a))===JSON.stringify(sort(b)),canon=x=>enc(sort(x));
 const pin=p=>({blob_sha:p.blob_sha,bytes:p.bytes,sha256:p.sha256});
 const at=(path,p)=>({path,...pin(p)});
 function run(B) {
  const checks=[],need=(v,m)=>{if(!v)throw Error("view_audit_scratch SOURCE metadata: "+m);checks.push(m);};
  const take=k=>{const r=B[k];need(r&&typeof r.raw==="string"&&eq(U.identity(r.raw),pin(r.pin)),"whole "+k);return r.raw;};
  const S=JSON.parse(take("source")),I=JSON.parse(take("interface")),P=JSON.parse(take("old_plan")),
   K0=JSON.parse(take("component")),Author=JSON.parse(take("authored")),R=JSON.parse(take("composition")),
   V=JSON.parse(take("unit_inverse")),E=JSON.parse(take("normalized_edits")),M0=JSON.parse(take("manifest"));
  const A={...Author,complete_replacements:Author.complete_replacements.map(r=>({...r,placement:r.source,before:{...r.before_identity,...r.range},after:r.after_identity,unique_literal_edits:r.edits}))};
  take("composer");take("composer_input");
  const prefix="tools/current_runtime/main3908_unified_f64_mse_scalar_view44_v1";
  need(eq(S.source,R.parent_source)&&eq(S.complete_source_identity,{blob_sha:P.source.blob_sha,...R.parent_source})&&eq(pin(B.source.pin),R.parent_source_contract)
   &&eq(S.complete_plan_identity,R.parent_plan)&&eq(pin(S.canonical_component),R.parent_placement),"complete verified R7 parent identities");
  need(eq(U.identity(B.old_plan.raw),S.complete_plan_identity)&&eq(P.source,S.complete_source_identity),"complete R7 plan source");
  need(R.status==="PASS_COMPLETE_SUCCESSOR_SOURCE_IMAGE"&&R.checks===23535&&R.one_function_SSA_checks===2244
   &&R.complete_parent_unit_and_aggregate_inverse===true&&R.all_hard_limits_preserved===true,"already captured exact composition and one-function SSA");
  need(eq(R.cumulative_inverse,{replacements:14,exact_edits:29,additions:0,moves:7})
   &&R.replacements===1&&R.exact_body_edits===2&&R.additions===0&&R.new_moves===0,"real one replacement increment, no new function or move");
  need(A.complete_replacements.length===1&&K0.replacements.length===13
   &&K0.replacements.reduce((n,r)=>n+r.edits.length,0)===27&&K0.moves.length===7&&K0.additions.length===0,"entire parent and authored populations");
  const names=A.complete_replacements.map(r=>r.name),changed=R.changed_units,order=R.complete_module_order;
  need(eq(changed,["main_callforward_3908_v1_53"])
   &&new Set(names).size===1&&names.every(n=>!K0.replacements.some(r=>r.name===n)),"one disjoint body in exactly one unit");
  need(eq(order,P.original_physical_unit_order)&&order.length===64&&new Set(order).size===64,"same complete R7 physical module order");
  const oldByName=Object.fromEntries(S.complete_units.map(r=>[r.name,r])),scalarByName=Object.fromEntries(S.parent4005_scalar_binding.parent_units.map(r=>[r.name,r]));
  const oldRows=Object.fromEntries(P.unit_roster.map(r=>[r.name,r])),newRows={},units=[],expectedNew=[];
  for(const name of order){
   const result=R.complete_units.find(r=>r.name===name);need(!!result,"captured actual unit "+name);
   if(!changed.includes(name)){
    need(eq(result.pin,pin(oldByName[name]))&&result.whole_unchanged===true,"whole unchanged R7 unit "+name);
    units.push(cp(oldByName[name]));newRows[name]=cp(oldRows[name]);continue;
   }
   const raw=take("unit:"+name),oldRaw=take("parent_unit:"+name),p=T.parse(raw,true),before=T.parse(oldRaw,true);
   need(eq(U.identity(raw),result.pin)&&eq(U.identity(oldRaw),pin(oldByName[name])),"actual new and old physical unit "+name);
   need(eq(pin(oldByName[name]),pin(scalarByName[name])),"new replacement whole source also exact immutable scalar parent "+name);
   const unit={path:prefix+"/units/"+name+".hepta",name,...U.identity(raw)};
   const metrics={name,pin:pin(unit),definitions:p.rows.filter(r=>!r.external).length,signatures:p.rows.length,
    blocks:p.blocks,instructions:p.instructions,all_calls:p.calls,external_calls:p.external_calls};
   for(const key of ["definitions","signatures","blocks","instructions","all_calls","external_calls"])need(metrics[key]===result[key],"actual parsed metric "+name+"/"+key);
   need(eq(p.exports,before.exports)&&metrics.signatures<=256&&metrics.definitions<=256&&p.blocks<=2560&&p.instructions<=8192&&unit.bytes<=1048576,"all original unit limits and export order "+name);
   newRows[name]={name,source:cp(unit),definition_order:p.rows.filter(r=>!r.external).map(r=>r.name),exports:cp(p.exports),
    imports:p.rows.filter(r=>r.external).map(r=>({name:r.name,ABI:cp(r.ABI)})),metrics};
   need(eq(Object.keys(newRows[name]),Object.keys(oldRows[name])),"complete unchanged plan row shape "+name);
   units.push(unit);
  }
  const K=cp(K0),allEdits=[];
  for(const a of A.complete_replacements){
   const unit=changed.find(n=>pin(oldByName[n]).blob_sha===a.placement.blob_sha);
   need(!!unit,"exact authored physical provider "+a.name);
   const oldRaw=B["parent_unit:"+unit].raw,parsed=T.parse(oldRaw,true),h=parsed.rows.find(r=>r.name===a.name&&!r.external);
   need(h&&oldRaw.slice(h.offset,h.end)===a.complete_before&&h.offset===a.before.start&&h.end===a.before.end
    &&eq(U.identity(a.complete_before),pin(a.before))&&eq(U.identity(a.complete_after),a.after),"whole body and original source range "+a.name);
   const afterParsed=T.parse("hia-asm.v1 hepta.hia.program.v8 heptatorch_runtime\n"+a.complete_after,false);
   need(eq(h.ABI,afterParsed.rows.find(r=>r.name===a.name).ABI),"unchanged complete typed ABI "+a.name);
   let value=a.complete_before;const edits=[],proof=[];
   for(let i=0;i<a.unique_literal_edits.length;i++){
    const e=a.unique_literal_edits[i],offset=value.indexOf(e.before);
    need(offset>=0&&value.indexOf(e.before,offset+e.before.length)===-1,"one complete literal "+a.name+"/"+i);
    const beforeWhole=U.identity(value),row={offset,before:e.before,after:e.after,before_identity:U.identity(e.before),after_identity:U.identity(e.after)};
    need(eq({...row,name:a.name},E[allEdits.length]),"exact captured normalized edit "+a.name+"/"+i);
    value=value.slice(0,offset)+e.after+value.slice(offset+e.before.length);edits.push(row);allEdits.push({...row,name:a.name});
    proof.push({ordinal:i,offset,before:row.before_identity,after:row.after_identity,complete_before:beforeWhole,complete_after:U.identity(value)});
   }
   need(value===a.complete_after,"complete authored forward "+a.name);
   for(const e of edits.slice().reverse()){need(value.slice(e.offset,e.offset+e.after.length)===e.after,"complete authored reverse coordinate "+a.name);value=value.slice(0,e.offset)+e.before+value.slice(e.offset+e.after.length);}
   need(value===a.complete_before,"whole authored inverse "+a.name);
   K.replacements.push({name:a.name,unit,source_unit:cp(scalarByName[unit]),source_range:[h.offset,h.end],
    before:a.complete_before,after:a.complete_after,before_identity:U.identity(a.complete_before),after_identity:U.identity(a.complete_after),edits,ABI:cp(h.ABI)});
   K.body_map[a.name]=a.complete_after;
   expectedNew.push({name:a.name,before:U.identity(a.complete_before),after:U.identity(a.complete_after),before_ABI:cp(h.ABI),
    ABI:cp(h.ABI),normalized_ABI:cp(h.ABI),complete_edits:proof,exact_edits:proof.length,whole_forward:true,whole_inverse:true});
  }
  need(allEdits.length===2&&eq(allEdits,E),"the two actual complete edit records");
  const componentRevision={schema:"heptatorch.view44.view-audit-scratch-one-body-revision.v1",
   parent_source_publication:"e590952e139abec7f0665c1de0a725b7e412bd52",
   authored_publication:"5db88c2d76ae668dad9d7999ff5268e6b433301f",
   parent_source_contract:at(prefix+"/contract.json",B.source.pin),parent_source:cp(S.complete_source_identity),
   parent_plan:cp(S.complete_plan_identity),parent_component:pin(S.canonical_component),
   authored_component:at("tools/current_runtime/main3908_view_audit_scratch_v1/component.json",B.authored.pin),
   replacement_names:cp(names),appended_replacements:1,appended_exact_edits:2,prior_replacements:13,
   prior_exact_edits:27,unchanged_moves:7,new_functions:0,new_moves:0,
   required_external_declarations:cp(Author.new_imports),already_declared_audit:"to_view_audit",
   actual_CPython:false,actual_native:false,actual_Torch:false,old_qualification_transferred:false};
  K.view_audit_scratch_revision=componentRevision;
  const backK=cp(K);backK.replacements=backK.replacements.slice(0,13);for(const n of names)delete backK.body_map[n];delete backK.view_audit_scratch_revision;
  need(enc(backK)===B.component.raw,"complete original R7 placement byte-for-byte inverse");
  const componentRaw=enc(K),componentPin=at(prefix+"/placement-component.json",U.identity(componentRaw));
  const changedFromScalar=units.filter(p=>!eq(pin(p),pin(scalarByName[p.name]))).map(p=>p.name);
  const counts={core_functions:4005,native_definitions:4033,global_exports:4016,all_calls:R.main.all_calls,external_calls:R.main.external_calls,objects:64,changed_units:changedFromScalar.length,whole_unchanged_units:64-changedFromScalar.length};
  const qualification={core_functions:4005,native_definitions:4034,global_exports:4017,all_calls:R.probe.all_calls,external_calls:R.probe.external_calls,objects:64};
  need(eq(counts,{core_functions:4005,native_definitions:4033,global_exports:4016,all_calls:45256,external_calls:31701,objects:64,changed_units:13,whole_unchanged_units:51})
   &&qualification.all_calls===45264&&qualification.external_calls===31708,"actual derived separate whole-image populations");
  need(V.length===64&&V.filter(r=>r.whole_unchanged).length===63,"complete actual R7 unit inverse population");
  for(const v of V)need(eq(v.before,pin(oldByName[v.name]))&&eq(v.after,pin(units.find(p=>p.name===v.name)))&&v.complete_inverse_equal===true,"entire R7 unit inverse identity "+v.name);
  const revision={...cp(componentRevision),canonical_component:cp(componentPin),
   constructor:at("tools/current_runtime/main3908_view_audit_scratch_successor_v1/compose.js",B.composer.pin),
   constructor_input:at("continuation/view_audit_scratch_v1/source-consumers-v1/composition-input.json",B.composer_input.pin),
   complete_original_result:pin(B.composition.pin),complete_original_result_manifest:cp(B.result_manifest.pin),
   parent_source_interface:cp(S.source_interface),parent_plan_manifest:cp(S.complete_plan_manifest),
   source:cp(R.source),changed_current_units:cp(changed),whole_unchanged_current_units:63,
   cumulative_inverse_census:cp(R.cumulative_inverse),complete_current_parent_unit_and_aggregate_inverse:true};
  const nextI=cp(I);
  nextI.source=cp(R.source);nextI.canonical_component=cp(componentPin);nextI.constructor=cp(revision.constructor);nextI.constructor_input=cp(revision.constructor_input);
  nextI.complete_units=cp(units);nextI.complete_counts=cp(counts);nextI.qualification_probe=cp(R.probe);
  nextI.complete_graph_identities={main:cp(R.main.complete_graph),probe:cp(R.probe.complete_graph)};
  nextI.complete_aggregate_definition_order=cp(R.complete_aggregate_definition_order);nextI.complete_topological_function_order=cp(R.complete_topological_function_order);
  nextI.function_classes={WHOLE_UNCHANGED:4019,EXACT_REVERSIBLE_REPLACEMENT:14,ADDED:0};
  nextI.changed_units=cp(changedFromScalar);nextI.source_checks=R.checks;nextI.view_audit_scratch_revision=cp(revision);
  const interfaceRaw=enc(nextI),interfacePin=at(prefix+"/source-candidate-interface.json",U.identity(interfaceRaw));
  const plan=cp(P);plan.source=cp(R.source);plan.source_interface=cp(interfacePin);plan.canonical_component=cp(componentPin);
  plan.complete_counts={core_functions:4005,native_definitions:4033,global_exports:4016,units:64,all_calls:R.main.all_calls,external_calls:R.main.external_calls};
  plan.qualification_calls={storage:cp(S.owners_probe_storage),all_calls:R.probe.all_calls,external_calls:R.probe.external_calls};
  plan.whole_current_topological_function_order=cp(R.complete_topological_function_order);
  plan.unit_roster=order.map(n=>newRows[n]);plan.view_audit_scratch_revision=cp(revision);
  need(eq(plan.placements,P.placements)&&eq(plan.complete_provider_ABIs,P.complete_provider_ABIs)
   &&eq(plan.whole_current_aggregate_definition_order,R.complete_aggregate_definition_order),"all existing provider homes ABIs and aggregate order unchanged");
  const provider=Object.fromEntries(plan.complete_provider_ABIs.map(r=>[r.name,r])),positions=Object.fromEntries(order.map((n,i)=>[n,i]));
  for(const row of plan.unit_roster)for(const x of row.imports)need(provider[x.name]&&positions[provider[x.name].unit]<positions[row.name]&&eq(provider[x.name].ABI,x.ABI),"actual earlier provider and ABI "+row.name+"/"+x.name);
  const total=k=>plan.unit_roster.reduce((n,r)=>n+r.metrics[k],0);
  need(total("all_calls")===45256&&total("external_calls")===31701&&total("definitions")===4033,"complete plan sums agree with captured main graph");
  const restore={schema:"heptatorch.view_audit_scratch-current-plan-reconstruction.v1",parent_contract:pin(B.source.pin),
   parent_source:cp(S.complete_source_identity),parent_plan:pin(B.old_plan.pin),parent_component:pin(S.canonical_component),
   parent_binding:cp(S.parent4005_scalar_binding),parent_units:cp(S.complete_units),
   current_changed_units:cp(changed),old_changed_unit_rows:P.unit_roster.filter(r=>changed.includes(r.name)).map(cp),
   old_source_interface:cp(P.source_interface),old_component:cp(P.canonical_component),old_complete_counts:cp(P.complete_counts),
   old_qualification_calls:cp(P.qualification_calls),old_topological_order:cp(P.whole_current_topological_function_order),
   old_unit_envelopes:V.filter(r=>changed.includes(r.name)).map(r=>({name:r.name,prefix:r.old_complete_envelope,definition_order:r.original_definition_order}))};
  need(enc(restorePlan(plan,restore))===B.old_plan.raw,"entire original R7 plan exact bytes restored");
  const packing=cp(S.packing_strategy);packing.changed_units=cp(changedFromScalar);packing.whole_unchanged_units=51;
  need(eq(packing.hard_limits,S.packing_strategy.hard_limits)&&eq(packing.complete_function_moves,S.packing_strategy.complete_function_moves),"original hard caps and all seven whole moves preserved");
  const manifest=cp(M0);manifest.units=units.map(p=>({name:p.name,path:"units/"+p.name+".hepta",sha256:p.sha256}));
  const coreRows=plan.unit_roster.filter(r=>!["rng03","owners"].includes(r.name));
  const oldCoreRows=P.unit_roster.filter(r=>!["rng03","owners"].includes(r.name));
  for(const k of ["blocks","instructions"])need(oldCoreRows.reduce((n,r)=>n+r.metrics[k],0)===M0.runtime[k],"exact parent aggregate "+k);
  manifest.runtime.sha256=R.source.sha256;manifest.runtime.blocks=coreRows.reduce((n,r)=>n+r.metrics.blocks,0);manifest.runtime.instructions=coreRows.reduce((n,r)=>n+r.metrics.instructions,0);
  need(manifest.runtime.instructions-M0.runtime.instructions===R.instruction_delta,"complete instruction delta matches original composition");
  return {schema:"heptatorch.view_audit_scratch-canonical-source-metadata.v1",checks:checks.length,complete_checks:checks,
   metadata:{complete_counts:counts,qualification,packing,revision,componentRevision,units,names,parentRestore:restore,expectedNew},
   component:{raw:componentRaw,pin:componentPin},interface:{raw:interfaceRaw,pin:interfacePin},
   plan:{raw:enc(plan),pin:U.identity(enc(plan))},
   manifest:{raw:canon(manifest),pin:at(prefix+"/manifest.json",U.identity(canon(manifest)))},
   actual_CPython:false,actual_native:false,actual_Torch:false,complete_graph_rerun:false};
 }
 function restorePlan(plan,R) {
  const old=cp(plan),rows=Object.fromEntries(old.unit_roster.map(r=>[r.name,r]));
  for(const r of R.old_changed_unit_rows)rows[r.name]=cp(r);
  old.unit_roster=old.original_physical_unit_order.map(n=>rows[n]);old.source=cp(R.parent_source);
  old.source_interface=cp(R.old_source_interface);old.canonical_component=cp(R.old_component);
  old.complete_counts=cp(R.old_complete_counts);old.qualification_calls=cp(R.old_qualification_calls);
  old.whole_current_topological_function_order=cp(R.old_topological_order);delete old.view_audit_scratch_revision;return old;
 }
 return Object.freeze({run,restorePlan});
}