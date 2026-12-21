"use strict";
function createLinearF64Image(U,S){
 const same=(a,b)=>JSON.stringify(a)===JSON.stringify(b);
 function emit(P,originalSources,candidates,placement,originalDefinitionOrder){
  const need=(v,m)=>{if(!v)throw Error(m);},definitions={},provider={},originalUnits={},beforeBodies={},changes=[],moves=[];
  for(const pin of P.unit_storage_receipts){
   const raw=originalSources[pin.name];need(typeof raw==="string"&&same(U.identity(raw),{bytes:pin.bytes,sha256:pin.sha256}),"whole original source "+pin.name);
   const p=S.parse(raw);p.name=pin.name;originalUnits[pin.name]=p;
   for(const r of p.rows.filter(x=>!x.external)){
    if(pin.name==="rng03"||pin.name==="owners"){if(p.exports.includes(r.name)){need(!provider[r.name],"unique support export");provider[r.name]={unit:pin.name,ABI:r.ABI,header:r.header};}continue;}
    need(!definitions[r.name],"unique original core");const body=S.body(raw,r);definitions[r.name]={unit:pin.name,body,row:r};beforeBodies[r.name]=body;
   }
  }
  need(Object.keys(definitions).length===3924,"complete parent3924");
  for(const [name,raw] of Object.entries(candidates)){
   const p=S.parse("hia-asm.v1 hepta.hia.program.v8 candidate\n"+raw,false),r=p.rows[0];
   need(p.rows.length===1&&r.name===name&&!r.external,"complete candidate entry "+name);
   if(definitions[name])need(same(r.ABI,definitions[name].row.ABI),"old complete ABI "+name);
   definitions[name]={unit:placement.placements[name]||definitions[name]?.unit,body:raw,row:r};
  }
  for(const [name,unit] of Object.entries(placement.placements)){need(definitions[name],"placement symbol "+name);const old=P.unit_roster.find(r=>r.complete_defined_function_order.includes(name));if(old&&old.name!==unit)moves.push({name,from:old.name,to:unit,original_export:old.exports.includes(name),whole_body_before:beforeBodies[name],identity:U.identity(beforeBodies[name])});definitions[name].unit=unit;}
  for(const [name,rewrites] of Object.entries(placement.rewrites)){
   const d=definitions[name];need(d,"rewrite source");let raw=d.body;const ledger=[];
   for(const [from,to] of rewrites){
    const a='{"function":"'+from+'"}',b='{"function":"'+to+'"}';
    const positions=[];for(let at=raw.indexOf(a);at>=0;at=raw.indexOf(a,at+a.length))positions.push(at);
    need(positions.length>0,"complete call rewrite present");
    for(let i=positions.length-1;i>=0;i--){const at=positions[i];raw=raw.slice(0,at)+b+raw.slice(at+a.length);ledger.push({at,before:a,after:b});}
   }
   let back=raw;for(const e of [...ledger].reverse()){need(back.slice(e.at,e.at+e.after.length)===e.after,"token inverse boundary");back=back.slice(0,e.at)+e.before+back.slice(e.at+e.after.length);}need(back===d.body,"complete token inverse "+name);
   changes.push({name,kind:"exact typed local forwarder call substitution",complete_before:d.body,complete_after:raw,edits:ledger,whole_inverse:true});
   d.body=raw;d.row=S.parse("hia-asm.v1 hepta.hia.program.v8 rewrite\n"+raw,false).rows[0];
  }
  for(const [name,d] of Object.entries(definitions)){need(d.unit&&originalUnits[d.unit],"actual existing unit");need(!provider[name],"unique complete provider");provider[name]={unit:d.unit,ABI:d.row.ABI,header:d.row.header};}
  for(const [name,d] of Object.entries(definitions))for(const c of d.row.calls)need(provider[c],"defined exported callee "+name+"/"+c);
  for(const pairs of Object.values(placement.rewrites))for(const [from,to] of pairs)need(same(provider[from].ABI,provider[to].ABI),"full original and local ABI "+from+"/"+to);
  const state={},order=[];
  function visit(name,stack){if(state[name]===2)return;need(state[name]!==1,"complete function DAG "+stack.concat(name).join(" -> "));state[name]=1;for(const c of [...new Set(definitions[name].row.calls)].sort())if(definitions[c])visit(c,stack.concat(name));state[name]=2;order.push(name);}
  need(Array.isArray(originalDefinitionOrder)&&originalDefinitionOrder.length===3924&&new Set(originalDefinitionOrder).size===3924&&originalDefinitionOrder.every(n=>beforeBodies[n]),"complete original aggregate definition order");
  for(const name of [...originalDefinitionOrder,...Object.keys(candidates).filter(n=>!beforeBodies[n])])visit(name,[]);
  need(order.length===Object.keys(definitions).length&&new Set(order).size===order.length,"full deterministic DFS census");
  const sources={},parsed=[],unitLedgers=[],unitRows=[];
  for(const pin of P.unit_storage_receipts){
   const oldRaw=originalSources[pin.name],old=originalUnits[pin.name];
   if(pin.name==="rng03"||pin.name==="owners"){sources[pin.name]=oldRaw;parsed.push(old);continue;}
   const names=order.filter(n=>definitions[n].unit===pin.name),local=new Set(names),imports=[...new Set(names.flatMap(n=>definitions[n].row.calls))].filter(n=>!local.has(n)).sort();
   const untouched=same(names,old.rows.filter(r=>!r.external).map(r=>r.name))&&names.every(n=>definitions[n].body===beforeBodies[n]);
   let raw=oldRaw;
   if(!untouched)raw="hia-asm.v1 hepta.hia.program.v8 "+pin.name+"\nexports("+names.join(",")+")\n"+imports.map(n=>provider[n].header.replace(/entry\([^)]*\)\n$/,"external()\n")).join("")+names.map(n=>definitions[n].body).join("");
   const p=S.parse(raw);need(p.name===pin.name,"preserved module symbol");need(p.exports.length===names.length&&same(p.exports,names),"whole exported definition order");
   need(p.rows.filter(r=>!r.external).length<=65&&p.blocks<=1000&&p.instructions<=3600,"unchanged original packing caps "+pin.name);
   for(const r of p.rows.filter(r=>r.external))need(same(r.ABI,provider[r.name].ABI),"complete import ABI "+pin.name+"/"+r.name);
   if(raw!==oldRaw){const beforeOrder=old.rows.filter(r=>!r.external).map(r=>r.name);const originalPrefix=oldRaw.slice(0,old.first_body_offset);const restored=originalPrefix+beforeOrder.map(n=>beforeBodies[n]).join("");need(restored===oldRaw,"complete original unit reconstruction");unitLedgers.push({name:pin.name,before_pin:pin,complete_before:oldRaw,complete_after:raw,before_identity:U.identity(oldRaw),after_identity:U.identity(raw),original_prefix:originalPrefix,original_definition_order:beforeOrder,derived_definition_order:names,whole_inverse_equal:true});}
   sources[pin.name]=raw;parsed.push(p);unitRows.push({name:pin.name,identity:U.identity(raw),functions:names.length,signatures:p.rows.length,blocks:p.blocks,instructions:p.instructions,calls:p.calls,external_calls:p.external_calls,imports,defined_order:names,unchanged:raw===oldRaw});
  }
  const graph=S.graph(parsed);need(graph.complete_core_definitions.length===Object.keys(definitions).length,"whole graph definition count");
  for(const [name,before] of Object.entries(beforeBodies)){const next=definitions[name];const original=Object.values(originalUnits).flatMap(p=>p.rows.filter(r=>!r.external&&r.name===name)).find(r=>r.name===name);need(next&&original&&same(next.row.ABI,original.ABI),"original ABI and export still present "+name);if(next.body!==before&&!Object.hasOwn(candidates,name)&&!Object.hasOwn(placement.rewrites,name))throw Error("unrecorded original body change "+name);}
  return{schema:"heptatorch.linear-f64.complete-image-source.v1",status:"PASS_FULL_SOURCE_GRAPH_ORIGINAL_LIMITS_NATIVE_PENDING",parent_publication:"297d0433dd21be05cdb374dd7c802938ab8bd50b",core_functions:Object.keys(definitions).length,complete_sources:sources,complete_unit_derivations:unitLedgers,complete_typed_call_rewrites:changes,complete_body_relocations:moves,complete_DFS_order:order,complete_unit_rows:unitRows,complete_graph:graph,all_original_symbols_and_ABIs_preserved:true,all_original_export_entrypoints_preserved:true,unchanged_support_units:["rng03","owners"],actual_native:false,actual_CPython:false,actual_Torch:false,current_native_identity:null};
 }
 return{emit};
}