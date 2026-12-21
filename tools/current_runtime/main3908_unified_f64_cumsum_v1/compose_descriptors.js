"use strict";
function createTrackedF64CumsumDescriptors99(U,T){
 const encode=x=>JSON.stringify(x,null,2)+"\n",id2=x=>({bytes:x.bytes,sha256:x.sha256});
 const clone=x=>JSON.parse(JSON.stringify(x));
 function derive(input,readUnit){
  const {parent_contract:C,parent_plan:P,component:K,composition:R,parent_manifest:oldManifest,parent_commit}=input;
  const checks=[],need=(v,m)=>{if(!v)throw Error(m);checks.push(m);};
  need(R.status==="PASS_COMPLETE_3963_SOURCE_IMAGE"&&R.complete_units.length===64,"complete verified3963 source");
  const changed=new Set(R.changed_units),unit_roster=clone(P.unit_roster),providers=clone(P.complete_provider_ABIs),calls={},headers={};
  for(let i=0;i<R.complete_units.length;i++){
   const row=R.complete_units[i],raw=readUnit(row.name),old=P.unit_roster[i];
   need(old.name===row.name&&typeof raw==="string","whole fixed unit order "+row.name);
   if(changed.has(row.name)){
    const p=T.parse(raw),definitions=p.rows.filter(r=>!r.external),imports=p.rows.filter(r=>r.external);
    need(p.name===row.name&&p.identity.blob_sha===row.pin.blob_sha&&p.identity.sha256===row.pin.sha256&&p.identity.bytes===row.pin.bytes,"complete changed unit descriptor "+row.name);
    unit_roster[i]={name:row.name,path:"units/"+row.name+".hepta",source:id2(p.identity),functions:definitions.length,signatures:p.rows.length,blocks:p.blocks,instructions:p.instructions,all_calls:p.calls,external_calls:p.external_calls,exports:p.exports,imports:Object.fromEntries(imports.map(r=>[r.name,[r.ABI.parameters,r.ABI.results,r.ABI.effects]])),complete_import_order:imports.map(r=>r.name),complete_defined_function_order:definitions.map(r=>r.name),maximum_function_blocks:Math.max(...definitions.map(r=>r.blocks))};
    for(const name of p.exports){const r=definitions.find(r=>r.name===name);const v=providers[name];if(v)need(v.unit===row.name&&v.ordinal===i&&encode(v.ABI)===encode(r.ABI),"original exact provider unchanged "+name);providers[name]={unit:row.name,ordinal:i,ABI:r.ABI};}
   }else need(encode(id2(row.pin))===encode(old.source),"whole unchanged descriptor identity "+row.name);
   if(row.name==="rng03"||row.name==="owners")continue;
   const entries=[...raw.matchAll(/^fn ([A-Za-z_][A-Za-z_0-9]*)\([^\n]* entry\([^\n]*\)\n/gm)];
   need(entries.length===row.definitions,"complete body-call index population "+row.name);
   for(const m of entries){const end=raw.indexOf("\nend\n",m.index);need(end>=m.index&&!calls[m[1]],"unique complete core body index "+m[1]);const body=raw.slice(m.index,end+5),list=[...body.matchAll(/\{"function":"([^"]+)"\}/g)].map(x=>x[1]);need(list.length===(body.match(/ = call\(/g)||[]).length,"every indexed actual call "+m[1]);calls[m[1]]=list;headers[m[1]]=m[0];}
  }
  need(Object.keys(calls).length===3963&&Object.keys(providers).length===3974,"all actual core bodies and exported providers");
  for(let i=0;i<unit_roster.length;i++)for(const[name,abi]of Object.entries(unit_roster[i].imports)){const p=providers[name];need(p&&p.ordinal<i&&encode([p.ABI.parameters,p.ABI.results,p.ABI.effects])===encode(abi),"all earlier complete typed providers "+unit_roster[i].name+"/"+name);}
  const done=new Set(),active=new Set(),topological=[];
  function visit(name){if(done.has(name))return;if(!calls[name]){need(!!providers[name],"complete support callee "+name);return;}need(!active.has(name),"acyclic complete core call graph "+name);active.add(name);for(const c of [...new Set(calls[name])].sort())visit(c);active.delete(name);done.add(name);topological.push(name);}
  R.complete_aggregate_definition_order.forEach(visit);need(topological.length===3963,"complete deterministic function topology");
  function literal(before,after){let a=0;while(a<before.length&&a<after.length&&before[a]===after[a])a++;let z=0;while(z<before.length-a&&z<after.length-a&&before[before.length-1-z]===after[after.length-1-z])z++;return{offset:a,prefix:before.slice(0,a),before:before.slice(a,before.length-z),after:after.slice(a,after.length-z),suffix:before.slice(before.length-z)};}
  const functions={};for(const r of K.replacements){const e=literal(r.complete_before,r.complete_after);need(e.prefix+e.before+e.suffix===r.complete_before&&e.prefix+e.after+e.suffix===r.complete_after,"complete descriptor whole edit "+r.name);functions[r.name]={body:r.complete_after,identity:id2(r.after_identity),complete_before:r.complete_before,before_identity:id2(r.before_identity),complete_literal_edit:e,ABI:r.ABI};}
  for(const r of K.additions)functions[r.name]={body:r.complete_body,identity:id2(r.identity),complete_before:null,before_identity:null,ABI:r.ABI};
  const model={schema:"heptatorch.unified-f64-cumsum.complete-semantic-model.v1",source:id2(R.source),parent_source:C.source,parent_publication:parent_commit,changed_original:K.replacements.map(r=>r.name),new_functions:K.additions.map(r=>r.name),functions,original3960_functions_preserved_except_declared6:true,placement_changes_function_bytes:false,ancestor3940_source:C.parent_source,ancestor3940_model:C.complete_changed_function_model,parent3960_plan_manifest:C.complete_plan_manifest,actual_native:false};
  const plan={schema:"heptatorch.unified-f64-cumsum.complete-plan.v1",source:id2(R.source),parent_source:C.source,parent_publication:parent_commit,complete_function_count:3963,total_native_defined_functions:3991,total_call_sites:R.main.all_calls,predicted_external_call_sites:R.main.external_calls,global_exports:3974,module_dependencies:input.complete_main_graph.complete_module_dependencies,whole_original_aggregate_definition_order:P.whole_current_aggregate_definition_order,whole_current_aggregate_definition_order:R.complete_aggregate_definition_order,whole_current_topological_function_order:topological,fixed_core_unit_order:P.fixed_core_unit_order,unit_roster,complete_provider_ABIs:providers,placements:{...P.placements,...R.new_placements},qualification_graph:{all_calls:R.probe.all_calls,external_calls:R.probe.external_calls,strict_limit:32768},strategy:{...clone(P.strategy),name:"preserve3960-whole-function-placement-add-three-local-cumsum-helpers-v1",unit_definition_order:"complete original unit definition order followed by explicitly assigned new helpers in component order",unit_export_order:"complete original export order followed by the same new helper order",old_function_moves:0,new_helper_placements:R.new_placements,body_bytes_changed_by_placement:0,all_original_exported_symbols_preserved:true},ancestor3940_source:C.parent_source,ancestor3940_model:C.complete_changed_function_model,parent3960_plan_manifest:C.complete_plan_manifest,actual_native:false,actual_objects_ELF_stack_pending:true};
  const core=R.complete_units.filter(r=>r.name!=="rng03"&&r.name!=="owners");
  const manifest={...clone(oldManifest),name:"main3908-unified-f64-cumsum-v1",runtime:{...clone(oldManifest.runtime),sha256:R.source.sha256,functions:3963,blocks:core.reduce((n,r)=>n+r.blocks,0),instructions:core.reduce((n,r)=>n+r.instructions,0)},units:oldManifest.units.map((r,i)=>({...r,sha256:R.complete_units[i].pin.sha256}))};
  need(core.length===62&&plan.total_call_sites===44529&&plan.predicted_external_call_sites===31933&&plan.qualification_graph.external_calls===31940,"exact actual new source graph joined");
  need(model.changed_original.length===6&&model.new_functions.length===3&&Object.keys(functions).length===9,"complete nine-body model");
  return{schema:"heptatorch.root99.complete-descriptor-generation.v1",status:"PASS_COMPLETE_3963_DESCRIPTORS",checks:checks.length,complete_checks:checks,plan,model,manifest,old_function_moves:0,actual_CPython:false,actual_native:false,actual_Torch:false};
 }
 return Object.freeze({derive});
}
